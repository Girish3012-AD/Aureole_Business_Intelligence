"""Automated Independent Demo Collection Verifier (Step 6 & Execution Report Generator).

Reuses scripts.ingestion.gatekeeper_cli, scripts.ingestion.normalizer, and
scripts.ingestion.profiler to verify:
1. Manifest SHA-256 checksums for all generated files.
2. Zero-PII Gatekeeper clearance in INDEPENDENT_DEMO mode across all clean bundles.
3. Strict authorization-mode isolation (SYNTHETIC_FIXTURE_ONLY / STAGE3B_AUTHORIZED / INDEPENDENT_DEMO).
4. Record counts, referential integrity, date chronology, cost bounds, and AMC overlap checks.
5. Exact expected outcomes across all adversarial defect files.
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.ingestion import contracts  # noqa: E402
from scripts.ingestion.gatekeeper_cli import run_gatekeeper  # noqa: E402
from scripts.ingestion.normalizer import (  # noqa: E402
    ENGINEER_POLICY_OPT_C3_EXCLUDE,
    normalize_and_validate_rows,
    normalize_identifier,
)
from scripts.ingestion.profiler import load_tabular_rows_from_file  # noqa: E402

DEMO_ROOT = REPO_ROOT / "04_Independent_Demo_Platform"

VALID_CLIENT_SEGMENTS = {"UNCLASSIFIED", "Pharma", "Biotech", "Hospital", "Research", "Chemical", "Other"}
VALID_AMC_TYPES = {"UNCLASSIFIED", "Comprehensive", "Non-Comprehensive", "Calibration_Only", "Other"}
VALID_TICKET_TYPES = {"UNCLASSIFIED", "Breakdown", "Preventive_Maintenance", "Installation", "Calibration", "Warranty", "Other"}
VALID_FAILURE_MODES = {"UNCLASSIFIED", "Gasket", "Valve", "Vacuum_Pump", "Sensor", "PLC", "Heater", "Mechanical", "Other"}
VALID_PART_CATEGORIES = {"UNCLASSIFIED", "Gasket", "Valve", "Sensor", "Pump", "Heater", "Electronics", "Consumable", "Other"}


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().lower()


def _parse_date(val: Any) -> Optional[dt.date]:
    s = "" if val is None else str(val).strip()
    if not s:
        return None
    return dt.date.fromisoformat(s)


def _parse_datetime(val: Any) -> Optional[dt.datetime]:
    s = "" if val is None else str(val).strip()
    if not s:
        return None
    parsed = dt.datetime.fromisoformat(s)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt.timezone.utc)
    return parsed


def _parse_float(val: Any) -> Optional[float]:
    s = "" if val is None else str(val).strip()
    if not s:
        return None
    return float(s)


def _parse_int(val: Any) -> Optional[int]:
    s = "" if val is None else str(val).strip()
    if not s:
        return None
    return int(s)


def validate_collection_rows(
    dataset_id: str,
    rows: Sequence[Dict[str, Any]],
    *,
    existing_keys: Optional[Set[str]] = None,
    known_customers: Optional[Set[str]] = None,
    known_warranties: Optional[Set[str]] = None,
    known_units: Optional[Set[str]] = None,
    known_amcs: Optional[Set[str]] = None,
    known_tickets: Optional[Set[str]] = None,
    known_engineers: Optional[Set[str]] = None,
    known_skus: Optional[Set[str]] = None,
    reference_date: dt.date = dt.date(2026, 12, 9),
) -> Dict[str, Any]:
    """Validates collection rows for PKs, FKs, mandatory fields, dates, numerics, categories, and overlaps."""
    quarantined: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []
    accepted: List[Dict[str, Any]] = []

    if dataset_id in ("PM01", "PM04", "PM05", "PM06"):
        norm = normalize_and_validate_rows(
            dataset_id,
            rows,
            existing_canonical_keys=existing_keys,
            known_unit_ids=known_units if dataset_id in ("PM05", "PM06") else None,
            engineer_policy=ENGINEER_POLICY_OPT_C3_EXCLUDE,
        )
        for q in norm.quarantined_rows:
            code = "FK_ORPHAN" if q.violation_code == "ORPHAN_UNIT_ID_FK" else q.violation_code
            if code == "MISSING_PRIMARY_KEY":
                code = "MISSING_MANDATORY_FIELD"
            quarantined.append({"row_number": q.row_number, "key": q.record_key, "code": code, "detail": q.violation_details})
        candidate_rows = [(idx + 1, r) for idx, r in enumerate(norm.accepted_rows)]
    else:
        pk_col = "assignment_id" if dataset_id == "PM11" else "usage_id"
        seen_pks: Set[str] = {k.strip().upper() for k in (existing_keys or set()) if k}
        candidate_rows = []
        for idx, raw in enumerate(rows, start=1):
            norm_row = {str(k).strip(): ("" if v is None else str(v).strip()) for k, v in raw.items()}
            pk = norm_row.get(pk_col, "").upper()
            if not pk:
                quarantined.append({"row_number": idx, "key": None, "code": "MISSING_MANDATORY_FIELD", "detail": f"Missing {pk_col}"})
                continue
            if pk in seen_pks:
                quarantined.append({"row_number": idx, "key": pk, "code": "CF08_CASE_FOLDED_PK_COLLISION", "detail": f"Duplicate {pk_col} {pk}"})
                continue
            seen_pks.add(pk)
            candidate_rows.append((idx, norm_row))

    for row_num, row in candidate_rows:
        err: Optional[Tuple[str, str]] = None

        if dataset_id == "PM01":
            uid = row.get("unit_id", "")
            cid = normalize_identifier(row.get("customer_id", ""))
            wpol = normalize_identifier(row.get("warranty_policy_id", ""))
            if not row.get("model_type") or not row.get("product_family") or not cid:
                err = ("MISSING_MANDATORY_FIELD", "PM01 requires unit_id, model_type, product_family, customer_id")
            elif known_customers is not None and cid not in known_customers:
                err = ("FK_ORPHAN", f"Orphan customer_id {cid}")
            elif known_warranties is not None and wpol and wpol not in known_warranties:
                err = ("FK_ORPHAN", f"Orphan warranty_policy_id {wpol}")
            else:
                try:
                    cap_v = _parse_int(row.get("chamber_capacity_liters"))
                    yr_v = _parse_int(row.get("manufacturing_year"))
                    if cap_v is not None and cap_v <= 0:
                        err = ("INVALID_NUMERIC_OR_CATEGORY", "chamber_capacity_liters must be > 0")
                    elif yr_v is not None and not (1995 <= yr_v <= 2035):
                        err = ("INVALID_NUMERIC_OR_CATEGORY", "manufacturing_year must be in 1995..2035")
                except ValueError:
                    err = ("INVALID_NUMERIC_OR_CATEGORY", "Non-numeric capacity or manufacturing_year")

                if err is None:
                    try:
                        d_disp = _parse_date(row.get("dispatch_date"))
                        d_inst = _parse_date(row.get("install_date"))
                        d_sat = _parse_date(row.get("sat_date"))
                        d_ws = _parse_date(row.get("warranty_start_date"))
                        d_we = _parse_date(row.get("warranty_end_date"))
                        if d_disp and d_inst and d_inst < d_disp:
                            err = ("DATE_CHRONOLOGY_ERROR", "install_date < dispatch_date")
                        elif d_inst and d_sat and d_sat < d_inst:
                            err = ("DATE_CHRONOLOGY_ERROR", "sat_date < install_date")
                        elif d_ws and d_we and d_we < d_ws:
                            err = ("DATE_CHRONOLOGY_ERROR", "warranty_end_date < warranty_start_date")
                    except ValueError:
                        err = ("DATE_CHRONOLOGY_ERROR", "Unparseable ISO date in PM01")

                if err is None:
                    seg = row.get("client_segment", "UNCLASSIFIED")
                    if seg and seg not in VALID_CLIENT_SEGMENTS:
                        warnings.append({"row_number": row_num, "key": uid, "code": "UNMAPPED_CATEGORY", "detail": f"client_segment '{seg}' -> UNCLASSIFIED"})

        elif dataset_id == "PM05":
            amc_id = row.get("amc_contract_id", "")
            uid = normalize_identifier(row.get("unit_id", ""))
            cid = normalize_identifier(row.get("customer_id", ""))
            if not uid or not cid or not row.get("start_date") or not row.get("end_date"):
                err = ("MISSING_MANDATORY_FIELD", "PM05 requires amc_contract_id, unit_id, customer_id, start_date, end_date")
            elif known_units is not None and uid not in known_units:
                err = ("FK_ORPHAN", f"Orphan unit_id {uid}")
            elif known_customers is not None and cid not in known_customers:
                err = ("FK_ORPHAN", f"Orphan customer_id {cid}")
            else:
                try:
                    sd = _parse_date(row.get("start_date"))
                    ed = _parse_date(row.get("end_date"))
                    if sd is None or ed is None or ed < sd:
                        err = ("DATE_CHRONOLOGY_ERROR", "end_date < start_date")
                except ValueError:
                    err = ("DATE_CHRONOLOGY_ERROR", "Invalid AMC date format")
                if err is None:
                    try:
                        fee = _parse_float(row.get("annual_fee_inr"))
                        visits = _parse_int(row.get("entitled_pm_visits"))
                        if (fee is not None and fee < 0) or (visits is not None and visits < 0):
                            err = ("INVALID_NUMERIC_OR_CATEGORY", "Negative annual_fee_inr or entitled_pm_visits")
                    except ValueError:
                        err = ("INVALID_NUMERIC_OR_CATEGORY", "Non-numeric AMC fee or visits")
                if err is None:
                    ct = row.get("contract_type", "UNCLASSIFIED")
                    if ct and ct not in VALID_AMC_TYPES:
                        warnings.append({"row_number": row_num, "key": amc_id, "code": "UNMAPPED_CATEGORY", "detail": f"contract_type '{ct}' -> UNCLASSIFIED"})

        elif dataset_id == "PM06":
            tid = row.get("ticket_id", "")
            uid = normalize_identifier(row.get("unit_id", ""))
            amc_ref = normalize_identifier(row.get("amc_contract_id", ""))
            parent_tid = normalize_identifier(row.get("parent_ticket_id", ""))
            if not uid or not row.get("reported_at"):
                err = ("MISSING_MANDATORY_FIELD", "PM06 requires ticket_id, unit_id, reported_at")
            elif known_units is not None and uid not in known_units:
                err = ("FK_ORPHAN", f"Orphan unit_id {uid}")
            elif known_amcs is not None and amc_ref and amc_ref not in known_amcs:
                err = ("FK_ORPHAN", f"Orphan amc_contract_id {amc_ref}")
            elif parent_tid and parent_tid == tid:
                err = ("FK_ORPHAN", "Self-referencing parent_ticket_id")
            elif known_tickets is not None and parent_tid and parent_tid not in known_tickets:
                err = ("FK_ORPHAN", f"Orphan parent_ticket_id {parent_tid}")
            else:
                try:
                    rep = _parse_datetime(row.get("reported_at"))
                    resp = _parse_datetime(row.get("first_response_at"))
                    res = _parse_datetime(row.get("resolved_at"))
                    if rep is None:
                        err = ("MISSING_MANDATORY_FIELD", "reported_at required")
                    elif resp and resp < rep:
                        err = ("DATE_CHRONOLOGY_ERROR", "first_response_at < reported_at")
                    elif res and res < rep:
                        err = ("DATE_CHRONOLOGY_ERROR", "resolved_at < reported_at")
                    elif resp and res and res < resp:
                        err = ("DATE_CHRONOLOGY_ERROR", "resolved_at < first_response_at")
                except ValueError:
                    err = ("DATE_CHRONOLOGY_ERROR", "Invalid ticket timestamp")
                if err is None:
                    try:
                        dtime = _parse_float(row.get("downtime_hours"))
                        tr_c = _parse_float(row.get("travel_cost_inr"))
                        lb_c = _parse_float(row.get("labour_cost_inr"))
                        pt_c = _parse_float(row.get("parts_cost_inr"))
                        if any(v is not None and v < 0 for v in (dtime, tr_c, lb_c, pt_c)):
                            err = ("INVALID_NUMERIC_OR_CATEGORY", "Negative downtime or ticket cost")
                    except ValueError:
                        err = ("INVALID_NUMERIC_OR_CATEGORY", "Non-numeric downtime or ticket cost")
                if err is None:
                    tt = row.get("ticket_type", "UNCLASSIFIED")
                    fm = row.get("failure_mode", "UNCLASSIFIED")
                    if tt and tt not in VALID_TICKET_TYPES:
                        warnings.append({"row_number": row_num, "key": tid, "code": "UNMAPPED_CATEGORY", "detail": f"ticket_type '{tt}' -> UNCLASSIFIED"})
                    if fm and fm not in VALID_FAILURE_MODES:
                        warnings.append({"row_number": row_num, "key": tid, "code": "UNMAPPED_CATEGORY", "detail": f"failure_mode '{fm}' -> UNCLASSIFIED"})

        elif dataset_id == "PM11":
            aid = row.get("assignment_id", "")
            tid = normalize_identifier(row.get("ticket_id", ""))
            eid = normalize_identifier(row.get("engineer_id", ""))
            if not tid or not eid or not row.get("assigned_at"):
                err = ("MISSING_MANDATORY_FIELD", "PM11 requires assignment_id, ticket_id, engineer_id, assigned_at")
            elif known_tickets is not None and tid not in known_tickets:
                err = ("FK_ORPHAN", f"Orphan ticket_id {tid}")
            elif known_engineers is not None and eid not in known_engineers:
                err = ("FK_ORPHAN", f"Orphan engineer_id {eid}")
            else:
                try:
                    asg = _parse_datetime(row.get("assigned_at"))
                    arr = _parse_datetime(row.get("site_arrival_at"))
                    dep = _parse_datetime(row.get("site_departure_at"))
                    if asg and arr and arr < asg:
                        err = ("DATE_CHRONOLOGY_ERROR", "site_arrival_at < assigned_at")
                    elif arr and dep and dep < arr:
                        err = ("DATE_CHRONOLOGY_ERROR", "site_departure_at < site_arrival_at")
                except ValueError:
                    err = ("DATE_CHRONOLOGY_ERROR", "Invalid PM11 timestamp")
                if err is None:
                    try:
                        dist = _parse_float(row.get("travel_distance_km"))
                        tc = _parse_float(row.get("travel_cost_inr"))
                        al = _parse_float(row.get("allowance_inr"))
                        if any(v is not None and v < 0 for v in (dist, tc, al)):
                            err = ("INVALID_NUMERIC_OR_CATEGORY", "Negative travel distance, cost, or allowance")
                    except ValueError:
                        err = ("INVALID_NUMERIC_OR_CATEGORY", "Non-numeric travel distance, cost, or allowance")

        elif dataset_id == "PM12":
            uid_s = row.get("usage_id", "")
            tid = normalize_identifier(row.get("ticket_id", ""))
            sku = normalize_identifier(row.get("part_sku", ""))
            if not tid or not sku or not row.get("quantity") or not row.get("unit_cost_inr"):
                err = ("MISSING_MANDATORY_FIELD", "PM12 requires usage_id, ticket_id, part_sku, quantity, unit_cost_inr")
            elif known_tickets is not None and tid not in known_tickets:
                err = ("FK_ORPHAN", f"Orphan ticket_id {tid}")
            elif known_skus is not None and sku not in known_skus:
                err = ("FK_ORPHAN", f"Orphan part_sku {sku}")
            else:
                try:
                    qty = _parse_float(row.get("quantity"))
                    uc = _parse_float(row.get("unit_cost_inr"))
                    if qty is None or qty <= 0 or uc is None or uc < 0:
                        err = ("INVALID_NUMERIC_OR_CATEGORY", "quantity must be > 0 and unit_cost_inr >= 0")
                except ValueError:
                    err = ("INVALID_NUMERIC_OR_CATEGORY", "Non-numeric quantity or unit_cost_inr")

        if err is not None:
            quarantined.append({"row_number": row_num, "key": next(iter(row.values()), None), "code": err[0], "detail": err[1]})
        else:
            accepted.append(row)

    # Check overlapping active AMC contracts (VR-AMC-04) for PM05
    overlap_units: List[str] = []
    if dataset_id == "PM05":
        active_by_unit: Dict[str, int] = {}
        for row in accepted:
            if str(row.get("renewal_status", "")).strip().upper() == "CANCELLED":
                continue
            sd = _parse_date(row.get("start_date"))
            ed = _parse_date(row.get("end_date"))
            if sd and ed and sd <= reference_date <= ed:
                u = normalize_identifier(row.get("unit_id", ""))
                active_by_unit[u] = active_by_unit.get(u, 0) + 1
        overlap_units = sorted(u for u, cnt in active_by_unit.items() if cnt > 1)
        for u in overlap_units:
            warnings.append({"row_number": 0, "key": u, "code": "VR-AMC-04", "detail": f"Overlapping active AMC contracts on {u}"})

    return {
        "dataset_id": dataset_id,
        "total_rows": len(rows),
        "accepted_count": len(accepted),
        "quarantined_count": len(quarantined),
        "accepted_rows": accepted,
        "quarantined": quarantined,
        "warnings": warnings,
        "overlap_units": overlap_units,
    }


def verify_demo_collection(demo_root: Path = DEMO_ROOT, *, write_reports: bool = True) -> Dict[str, Any]:
    """Executes comprehensive verification over manifests, Gatekeeper modes, integrity, and adversarial cases."""
    manifest_dir = demo_root / "03_Manifests"
    registry_path = demo_root / "04_Demo_Registry" / "independent_demo_registry.json"
    adv_dir = demo_root / "02_Adversarial_Datasets"
    docs_dir = demo_root / "05_Documentation_and_Reports"

    sha_manifest = json.loads((manifest_dir / "SHA256_Manifest.json").read_text(encoding="utf-8"))
    summary = json.loads((manifest_dir / "Collection_Summary.json").read_text(encoding="utf-8"))
    adv_reg = json.loads((adv_dir / "Adversarial_Defect_Register.json").read_text(encoding="utf-8"))

    # 1. Verify SHA-256 manifest checksums
    checksum_failures: List[str] = []
    for entry in sha_manifest["files"]:
        fpath = demo_root / entry["relative_path"]
        if not fpath.is_file():
            checksum_failures.append(f"Missing file: {entry['relative_path']}")
            continue
        actual_sha = _sha256_file(fpath)
        if actual_sha != entry["sha256"] or fpath.stat().st_size != entry["size_bytes"]:
            checksum_failures.append(f"Checksum/size mismatch: {entry['relative_path']}")

    # 2. Verify every clean bundle passes Gatekeeper in INDEPENDENT_DEMO mode
    clean_gate_results: List[Dict[str, Any]] = []
    for bundle in summary["dataset_bundles"]:
        m_path = demo_root / bundle["manifest_relpath"]
        rc, res = run_gatekeeper(
            m_path,
            demo_root,
            mode=contracts.MODE_INDEPENDENT_DEMO,
            demo_root=demo_root,
            demo_registry_path=registry_path,
        )
        clean_gate_results.append({
            "dataset_id": bundle["dataset_id"],
            "batch_id": bundle["batch_id"],
            "file_format": bundle["file_format"],
            "exit_code": rc,
            "outcome": res["outcome"],
            "governance_mode": res["governance_mode"],
            "passed": rc == contracts.EXIT_PASS_ZERO_PII and res["outcome"] == contracts.OUTCOME_PASS_ZERO_PII,
        })

    # 3. Verify Authorization-Mode Isolation
    pm01_manifest = demo_root / next(b["manifest_relpath"] for b in summary["dataset_bundles"] if b["dataset_id"] == "PM01" and b["file_format"] == "CSV")
    pm11_manifest = demo_root / next(b["manifest_relpath"] for b in summary["dataset_bundles"] if b["dataset_id"] == "PM11" and b["file_format"] == "CSV")
    pm12_manifest = demo_root / next(b["manifest_relpath"] for b in summary["dataset_bundles"] if b["dataset_id"] == "PM12" and b["file_format"] == "CSV")

    iso_checks: List[Dict[str, Any]] = []
    rc_s3b_pm01, _ = run_gatekeeper(
        pm01_manifest, demo_root, mode=contracts.MODE_STAGE3B_AUTHORIZED, landing_root=demo_root, mc06_registry_path=registry_path
    )
    iso_checks.append({
        "check": "STAGE3B_AUTHORIZED_rejects_demo_root_and_demo_PM01",
        "exit_code": rc_s3b_pm01,
        "passed": rc_s3b_pm01 == contracts.EXIT_RECEIPT_OR_SCOPE_REJECTED,
    })

    rc_syn_pm01, _ = run_gatekeeper(pm01_manifest, demo_root, mode=contracts.MODE_SYNTHETIC_FIXTURE)
    iso_checks.append({
        "check": "SYNTHETIC_FIXTURE_ONLY_rejects_demo_PM01",
        "exit_code": rc_syn_pm01,
        "passed": rc_syn_pm01 == contracts.EXIT_RECEIPT_OR_SCOPE_REJECTED,
    })

    for ds_lbl, m_p in (("PM11", pm11_manifest), ("PM12", pm12_manifest)):
        rc_s3b_opt, _ = run_gatekeeper(
            m_p, demo_root, mode=contracts.MODE_STAGE3B_AUTHORIZED, landing_root=demo_root, mc06_registry_path=registry_path
        )
        iso_checks.append({
            "check": f"STAGE3B_AUTHORIZED_rejects_demo_{ds_lbl}",
            "exit_code": rc_s3b_opt,
            "passed": rc_s3b_opt == contracts.EXIT_RECEIPT_OR_SCOPE_REJECTED,
        })

    iso_checks.append({
        "check": "SCR_AUTHORIZATION_ENABLED_remains_False",
        "value": contracts.SCR_AUTHORIZATION_ENABLED,
        "passed": contracts.SCR_AUTHORIZATION_ENABLED is False,
    })

    # 4. Validate Record Counts & Referential Integrity on clean source datasets
    src = demo_root / "01_Synthetic_Source_Datasets"
    cust_rows = load_tabular_rows_from_file(src / "PM01" / "PM01_SYNTHETIC_Customers_Reference.csv")
    eq_rows = load_tabular_rows_from_file(src / "PM01" / "PM01_SYNTHETIC_Equipment_Master.csv")
    war_rows = load_tabular_rows_from_file(src / "PM04" / "PM04_SYNTHETIC_Warranty_Policies_Extracted.csv")
    amc_rows = load_tabular_rows_from_file(src / "PM05" / "PM05_SYNTHETIC_AMC_Contracts.csv")
    tkt_rows = load_tabular_rows_from_file(src / "PM06" / "PM06_SYNTHETIC_Service_Tickets.csv")
    eng_rows = load_tabular_rows_from_file(src / "PM11" / "PM11_SYNTHETIC_Engineer_Reference.csv")
    asg_rows = load_tabular_rows_from_file(src / "PM11" / "PM11_SYNTHETIC_Engineer_Assignments.csv")
    sku_rows = load_tabular_rows_from_file(src / "PM12" / "PM12_SYNTHETIC_Spare_Parts_Master.csv")
    usg_rows = load_tabular_rows_from_file(src / "PM12" / "PM12_SYNTHETIC_Spare_Parts_Usage.csv")

    known_customers = {normalize_identifier(r["customer_id"]) for r in cust_rows}
    known_warranties = {normalize_identifier(r["warranty_policy_id"]) for r in war_rows}
    known_engineers = {normalize_identifier(r["engineer_id"]) for r in eng_rows}
    known_skus = {normalize_identifier(r["part_sku"]) for r in sku_rows}

    v_pm01 = validate_collection_rows("PM01", eq_rows, known_customers=known_customers, known_warranties=known_warranties)
    known_units = {normalize_identifier(r["unit_id"]) for r in v_pm01["accepted_rows"]}

    v_pm05 = validate_collection_rows("PM05", amc_rows, known_customers=known_customers, known_units=known_units)
    known_amcs = {normalize_identifier(r["amc_contract_id"]) for r in v_pm05["accepted_rows"]}

    # Validate PM06 parent tickets sequentially
    v_pm06 = validate_collection_rows(
        "PM06", tkt_rows, known_units=known_units, known_amcs=known_amcs,
        known_tickets={normalize_identifier(r["ticket_id"]) for r in tkt_rows},
    )
    known_tickets = {normalize_identifier(r["ticket_id"]) for r in v_pm06["accepted_rows"]}

    v_pm11 = validate_collection_rows("PM11", asg_rows, known_tickets=known_tickets, known_engineers=known_engineers)
    v_pm12 = validate_collection_rows("PM12", usg_rows, known_tickets=known_tickets, known_skus=known_skus)

    integrity_checks = [
        ("PM01_40_customers", len(known_customers) == 40),
        ("PM01_120_equipment_accepted_0_quarantined", v_pm01["accepted_count"] == 120 and v_pm01["quarantined_count"] == 0),
        ("PM01_4_equipment_families", len({r["product_family"] for r in eq_rows}) == 4),
        ("PM04_6_policies_12_18_24m", len(war_rows) == 6 and {int(r["standard_warranty_months"]) for r in war_rows} == {12, 18, 24}),
        ("PM05_64_amc_accepted_0_quarantined", v_pm05["accepted_count"] == 64 and v_pm05["quarantined_count"] == 0),
        ("PM05_all_4_statuses_and_2_overlaps", {r["renewal_status"] for r in amc_rows} >= {"Active", "Pending", "Expired", "Cancelled"} and len(v_pm05["overlap_units"]) == 2),
        ("PM06_180_tickets_accepted_0_quarantined", v_pm06["accepted_count"] == 180 and v_pm06["quarantined_count"] == 0),
        ("PM06_all_4_ticket_types", {r["ticket_type"] for r in tkt_rows} == {"Breakdown", "Preventive_Maintenance", "Warranty", "Installation"}),
        ("PM11_210_assignments_15_engineers", v_pm11["accepted_count"] == 210 and v_pm11["quarantined_count"] == 0 and len(known_engineers) == 15),
        ("PM12_95_usage_18_skus", v_pm12["accepted_count"] == 95 and v_pm12["quarantined_count"] == 0 and len(known_skus) == 18),
    ]

    # 5. Execute and verify all adversarial cases
    adv_results: List[Dict[str, Any]] = []
    for d in adv_reg["defects"]:
        layer = d["expected_layer"]
        exp_rule = d["expected_rule_code"]
        ds_id = d["dataset_id"]
        fpath = demo_root / d["file_relpath"]

        if layer in ("GATEKEEPER_PII", "GATEKEEPER_RECEIPT"):
            mpath = demo_root / d["manifest_relpath"]
            rc, res = run_gatekeeper(
                mpath,
                demo_root,
                mode=contracts.MODE_INDEPENDENT_DEMO,
                demo_root=demo_root,
                demo_registry_path=registry_path,
            )
            actual_outcome = res["outcome"]
            if layer == "GATEKEEPER_PII":
                violations = (res.get("scan") or {}).get("violations") or []
                matched = actual_outcome == d["expected_outcome"] and any(v["rule_id"] == exp_rule for v in violations)
            else:
                errs = " | ".join((res.get("receipt") or {}).get("errors") or [])
                matched = actual_outcome == d["expected_outcome"] and rc == contracts.EXIT_RECEIPT_OR_SCOPE_REJECTED and bool(errs)
            adv_results.append({
                "defect_id": d["defect_id"],
                "dataset_id": ds_id,
                "expected_layer": layer,
                "expected_outcome": d["expected_outcome"],
                "actual_outcome": actual_outcome,
                "passed": matched,
            })
        else:
            adv_rows = load_tabular_rows_from_file(fpath)
            val_res = validate_collection_rows(
                ds_id,
                adv_rows,
                existing_keys=(
                    known_units if ds_id == "PM01" else
                    known_amcs if ds_id == "PM05" else
                    known_tickets if ds_id == "PM06" else set()
                ),
                known_customers=known_customers,
                known_warranties=known_warranties,
                known_units=known_units,
                known_amcs=known_amcs,
                known_tickets=known_tickets,
                known_engineers=known_engineers,
                known_skus=known_skus,
            )
            q_codes = {q["code"] for q in val_res["quarantined"]}
            w_codes = {w["code"] for w in val_res["warnings"]}
            if exp_rule == "VR-AMC-04":
                matched = len(val_res["overlap_units"]) == 1 and "VR-AMC-04" in w_codes
                actual_str = f"OVERLAP_UNITS={len(val_res['overlap_units'])}"
            elif exp_rule == "INVALID_NUMERIC_OR_CATEGORY":
                matched = "INVALID_NUMERIC_OR_CATEGORY" in q_codes
                actual_str = f"quarantined={val_res['quarantined_count']}, warnings={len(val_res['warnings'])}"
            else:
                matched = exp_rule in q_codes
                actual_str = f"quarantined={val_res['quarantined_count']}, codes={sorted(q_codes)}"
            adv_results.append({
                "defect_id": d["defect_id"],
                "dataset_id": ds_id,
                "expected_layer": layer,
                "expected_outcome": d["expected_outcome"],
                "actual_outcome": actual_str,
                "passed": matched,
            })

    report = {
        "verified_at_utc": summary["generated_at_utc"],
        "checksum_total": len(sha_manifest["files"]),
        "checksum_failures": checksum_failures,
        "clean_bundles_total": len(clean_gate_results),
        "clean_bundles_passed": sum(1 for r in clean_gate_results if r["passed"]),
        "isolation_checks_total": len(iso_checks),
        "isolation_checks_passed": sum(1 for c in iso_checks if c["passed"]),
        "integrity_checks_total": len(integrity_checks),
        "integrity_checks_passed": sum(1 for _n, ok in integrity_checks if ok),
        "adversarial_total": len(adv_results),
        "adversarial_passed": sum(1 for a in adv_results if a["passed"]),
        "clean_gate_results": clean_gate_results,
        "isolation_checks": iso_checks,
        "integrity_checks": [{"check": n, "passed": ok} for n, ok in integrity_checks],
        "adversarial_results": adv_results,
        "all_passed": (
            not checksum_failures
            and all(r["passed"] for r in clean_gate_results)
            and all(c["passed"] for c in iso_checks)
            and all(ok for _n, ok in integrity_checks)
            and all(a["passed"] for a in adv_results)
        ),
    }

    if write_reports:
        (manifest_dir / "Verification_Results.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8"
        )
        _write_execution_and_test_reports(docs_dir=docs_dir, summary=summary, report=report)

    return report


def _write_execution_and_test_reports(*, docs_dir: Path, summary: Dict[str, Any], report: Dict[str, Any]) -> None:
    """Writes Deliverable 6 (Data Collection Execution Report) and Deliverable 7 (Automated Test Evidence) from observed results."""
    docs_dir.mkdir(parents=True, exist_ok=True)
    exec_lines = [
        "# AureoleBI Independent Demo Data Collection Execution Report",
        "",
        f"- **Classification:** `{summary['classification']}` (`synthetic_label = SYNTHETIC`)",
        f"- **Governance Mode:** `{summary['governance_mode']}`",
        f"- **Real Company Data Used:** `{summary['real_company_data_used']}` (`MC-01`–`MC-06`: `{summary['real_mc01_to_mc06_status']}`)",
        f"- **Optional Dataset Isolation (`PM11` / `PM12`):** `{summary['real_scr_status']}`",
        f"- **Seed / Schema Version / Timestamp:** `{summary['random_seed']}` / `{summary['schema_version']}` / `{summary['generated_at_utc']}`",
        "",
        "## 1. Generated Synthetic Source Datasets",
        "",
        "| Dataset | Name | Tier | Record Counts | Formats | Status |",
        "|---|---|---|---|---|---|",
    ]
    for ds in summary["datasets"]:
        counts_str = ", ".join(f"{k}={v}" for k, v in ds["record_counts"].items())
        exec_lines.append(
            f"| `{ds['dataset_id']}` | {ds['name']} | {ds['tier']} | {counts_str} | {', '.join(ds['formats'])} | `{ds['status']}` |"
        )
    exec_lines += [
        "",
        "## 2. Gatekeeper & Integrity Execution Summary",
        "",
        f"- **SHA-256 Manifest Checksums Verified:** `{report['checksum_total'] - len(report['checksum_failures'])} / {report['checksum_total']}`",
        f"- **Clean Bundles Cleared (`INDEPENDENT_DEMO`):** `{report['clean_bundles_passed']} / {report['clean_bundles_total']} PASS_ZERO_PII`",
        f"- **Authorization-Mode Isolation Checks:** `{report['isolation_checks_passed']} / {report['isolation_checks_total']} PASS`",
        f"- **Dataset Volume & Referential Integrity Checks:** `{report['integrity_checks_passed']} / {report['integrity_checks_total']} PASS`",
        f"- **Adversarial Defect Accuracy Checks:** `{report['adversarial_passed']} / {report['adversarial_total']} PASS`",
        "",
        "## 3. Clean Bundle Gatekeeper Matrix",
        "",
        "| Dataset | Batch ID | Format | Mode | Exit Code | Outcome |",
        "|---|---|---|---|---|---|",
    ]
    for r in report["clean_gate_results"]:
        exec_lines.append(
            f"| `{r['dataset_id']}` | `{r['batch_id']}` | `{r['file_format']}` | `{r['governance_mode']}` | `{r['exit_code']}` | `{r['outcome']}` |"
        )
    (docs_dir / "03_Data_Collection_Execution_Report.md").write_text("\n".join(exec_lines) + "\n", encoding="utf-8")

    ev_lines = [
        "# AureoleBI Independent Demo Collection — Automated Test Evidence",
        "",
        f"- **Execution Timestamp (Deterministic Baseline):** `{summary['generated_at_utc']}`",
        f"- **Overall Collection Verifier Result:** `{'PASS' if report['all_passed'] else 'FAIL'}`",
        "",
        "## 1. Integrity & Volume Assertions",
        "",
        "| Assertion | Result |",
        "|---|---|",
    ]
    for ic in report["integrity_checks"]:
        ev_lines.append(f"| `{ic['check']}` | `{'PASS' if ic['passed'] else 'FAIL'}` |")
    ev_lines += [
        "",
        "## 2. Authorization-Mode Isolation Assertions",
        "",
        "| Check | Outcome |",
        "|---|---|",
    ]
    for iso in report["isolation_checks"]:
        ev_lines.append(f"| `{iso['check']}` | `{'PASS' if iso['passed'] else 'FAIL'}` |")
    ev_lines += [
        "",
        "## 3. Adversarial Defect Verification Matrix",
        "",
        "| Defect ID | Dataset | Layer | Expected Outcome | Observed Outcome | Result |",
        "|---|---|---|---|---|---|",
    ]
    for adv in report["adversarial_results"]:
        ev_lines.append(
            f"| `{adv['defect_id']}` | `{adv['dataset_id']}` | `{adv['expected_layer']}` | {adv['expected_outcome']} | {adv['actual_outcome']} | `{'PASS' if adv['passed'] else 'FAIL'}` |"
        )
    (docs_dir / "04_Automated_Test_Evidence.md").write_text("\n".join(ev_lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    result = verify_demo_collection()
    print(
        f"DEMO VERIFY: checksums={result['checksum_total'] - len(result['checksum_failures'])}/{result['checksum_total']}, "
        f"clean={result['clean_bundles_passed']}/{result['clean_bundles_total']}, "
        f"isolation={result['isolation_checks_passed']}/{result['isolation_checks_total']}, "
        f"integrity={result['integrity_checks_passed']}/{result['integrity_checks_total']}, "
        f"adversarial={result['adversarial_passed']}/{result['adversarial_total']}"
    )
    if not result["all_passed"]:
        raise SystemExit(1)
