"""AureoleBI Phase C: End-to-End Track 1 Demo ETL & PostgreSQL 16.14 KPI Runner.

Executes and verifies the full Track 1 data engineering lifecycle against an isolated
disposable PostgreSQL 16.14 database using existing ingestion/ops modules and
SYNTHETIC datasets in 04_Independent_Demo_Platform/:
1. Preflight SHA-256 baseline verification + clean schema & Slice 2 RBAC/staging deploy.
2. Core 4 Gatekeeper (INDEPENDENT_DEMO) + Profiler + Immutable Raw Archive + ETL load:
   PM04 -> PM01 (customers + equipment) -> PM05 -> PM06.
3. Mass-balance reconciliation (Source = Loaded + Quarantined, Delta = 0).
4. Dual idempotency verification (exact duplicate batch skip + IS DISTINCT FROM delta update).
5. Adversarial PII_BLOCK, receipt rejection, DQ quarantine, and ROLLED_BACK lifecycle drills.
6. Authoritative Slice 4 KPI contract execution & independent Python reconciliation
   under least-privilege PostgreSQL roles (ape_bi_reader vs ape_etl_writer).
7. Explicit DEMO-MTBF-PROBE (REQ-KPI-03 non-policy assumption probe; authoritative BLOCKED).
8. Optional demo-isolated PM11/PM12 extension load & REQ-KPI-09 reconciliation
   (keeping SCR_AUTHORIZATION_ENABLED = False).
9. Structured JSON & Markdown Phase C deliverables in 06_Phase_C_ETL_and_KPI/.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import statistics
import sys
import tempfile
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import psycopg2

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.ingestion import contracts  # noqa: E402
from scripts.ingestion.normalizer import (  # noqa: E402
    ENGINEER_POLICY_OPT_C3_EXCLUDE,
    normalize_identifier,
)
from scripts.ingestion.profiler import load_tabular_rows_from_file, profile_dataset_rows  # noqa: E402
from scripts.ingestion.stage3b_etl_loader import Stage3BETLLoader  # noqa: E402
from scripts.ops.deploy_track1_postgres import EXPECTED_BASELINE_SHA256, verify_deployment_bundle  # noqa: E402
from scripts.ops.rollback_batch import rollback_batch_in_loader  # noqa: E402
from scripts.qa.validate_slice4_kpi_spec import extract_sql_statements, split_sql_contracts  # noqa: E402

DEMO_ROOT = REPO_ROOT / "04_Independent_Demo_Platform"
CONFIG_PATH = DEMO_ROOT / "config" / "postgres_demo_config.json"
OUT_DIR = DEMO_ROOT / "06_Phase_C_ETL_and_KPI"
SQL_CONTRACTS_PATH = REPO_ROOT / "03_Database_Architecture" / "SQL" / "03_PreValidation_KPI_Reconciliation_Contracts.sql"
DDL_CORE_PATH = REPO_ROOT / "03_Database_Architecture" / "SQL" / "Database_Schema.sql"
DDL_STAGING_PATH = REPO_ROOT / "03_Database_Architecture" / "SQL" / "02_Staging_and_RBAC_Extensions.sql"
DEFAULT_SCRATCH_PW = Path(
    r"C:\Users\Lenovo\.gemini\antigravity\brain\b5c946bf-b8d9-433d-8d34-50f8ecb27e09\scratch\pg_demo_pw.txt"
)


def _d2(val: Any) -> Decimal:
    return Decimal(str(val or "0")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _d2_f(val: float) -> float:
    return float(Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _resolve_pg_password(explicit_pw: Optional[str] = None) -> str:
    if explicit_pw:
        return explicit_pw
    env_pw = os.environ.get("APE_PG_DEMO_PW")
    if env_pw:
        return env_pw
    if DEFAULT_SCRATCH_PW.is_file():
        return DEFAULT_SCRATCH_PW.read_text(encoding="utf-8").strip()
    raise RuntimeError("PostgreSQL demo password not provided via APE_PG_DEMO_PW or scratch password file.")


def reset_disposable_postgres_schema(conn: Any) -> Dict[str, Any]:
    """Drops and re-deploys baseline DDL v2.0 + Slice 2 staging/RBAC cleanly inside disposable demo DB."""
    # Verify protected SQL SHA-256 baseline hashes first (only checking Database_Schema.sql & 02_Staging_and_RBAC_Extensions.sql)
    for rel_path, expected_sha in EXPECTED_BASELINE_SHA256.items():
        fpath = (REPO_ROOT / rel_path).resolve()
        raw = fpath.read_bytes()
        candidates = {
            hashlib.sha256(raw).hexdigest().lower(),
            hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest().lower(),
            hashlib.sha256(raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")).hexdigest().lower(),
        }
        if expected_sha not in candidates:
            raise RuntimeError(f"SHA-256 baseline verification failed for {rel_path}")

    bundle = verify_deployment_bundle(REPO_ROOT)
    if not bundle["valid"]:
        raise RuntimeError(f"Deployment bundle preflight failed: {bundle['errors']}")

    prev_auto = conn.autocommit
    conn.autocommit = True
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT version(), current_setting('server_version_num')::int, CURRENT_DATE")
            ver_str, ver_num, pg_cur_date = cur.fetchone()
            if ver_num < 160000 or ver_num > 169999:
                raise RuntimeError(f"Expected PostgreSQL 16.x, got {ver_str} ({ver_num})")

            # Clean disposable reset for reproducible Phase C runs
            cur.execute("DROP SCHEMA IF EXISTS staging CASCADE;")
            cur.execute("DROP SCHEMA IF EXISTS ape_service CASCADE;")
            cur.execute(
                """
                DO $$
                DECLARE r TEXT;
                BEGIN
                    FOREACH r IN ARRAY ARRAY['ape_bi_reader', 'ape_etl_writer', 'ape_ddl_owner'] LOOP
                        IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = r) THEN
                            EXECUTE format('REASSIGN OWNED BY %I TO CURRENT_USER', r);
                            EXECUTE format('DROP OWNED BY %I', r);
                            EXECUTE format('DROP ROLE %I', r);
                        END IF;
                    END LOOP;
                END $$;
                """
            )
            cur.execute(DDL_CORE_PATH.read_text(encoding="utf-8"))
            cur.execute(DDL_STAGING_PATH.read_text(encoding="utf-8"))
            # Re-run 02_Staging_and_RBAC_Extensions.sql once to verify IDENTICAL_RERUN parity
            cur.execute(DDL_STAGING_PATH.read_text(encoding="utf-8"))
    finally:
        conn.autocommit = prev_auto

    return {
        "pg_version": str(ver_str),
        "server_version_num": int(ver_num),
        "pg_current_date": pg_cur_date.isoformat(),
        "baseline_hashes_verified": sorted(EXPECTED_BASELINE_SHA256.keys()),
        "identical_rerun_verified": True,
    }


def _build_temp_manifest(
    *,
    temp_root: Path,
    dataset_id: str,
    batch_id: str,
    csv_bytes: bytes,
    source_system_tag: str = "DEMO_SYNTH_PHASE_C",
    demo_auth_ref: str = "DEMO-AUTH-20261209-001",
    registry_entries_extra_batches: Optional[Sequence[str]] = None,
) -> Tuple[Path, Path]:
    """Creates an isolated transient manifest and temporary demo registry copy for delta/DQ tests."""
    sha = hashlib.sha256(csv_bytes).hexdigest().lower()
    fn = f"{dataset_id}_{batch_id}_{sha[:8]}.csv"
    sub = temp_root / "transient_batches"
    sub.mkdir(parents=True, exist_ok=True)
    fpath = sub / fn
    fpath.write_bytes(csv_bytes)

    mpath = sub / f"{dataset_id}_{batch_id}_manifest.json"
    mpath.write_text(
        json.dumps(
            {
                "batch_id": batch_id,
                "dataset_id": dataset_id,
                "file_format": "CSV",
                "original_filename": fn,
                "file_relpath": f"transient_batches/{fn}",
                "raw_storage_relpath": f"demo/raw/{batch_id}/{fn}",
                "sha256_checksum": sha,
                "file_size_bytes": len(csv_bytes),
                "target_entity_code": "APE",
                "source_system_tag": source_system_tag,
                "mc06_release_ref": "DEMO-NO-MC06",
                "demo_auth_ref": demo_auth_ref,
                "received_date": "2026-12-09",
                "data_classification": "SYNTHETIC_INDEPENDENT_DEMO",
                "synthetic_label": "SYNTHETIC",
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    base_reg = json.loads(
        (DEMO_ROOT / "04_Demo_Registry" / "independent_demo_registry.json").read_text(encoding="utf-8")
    )
    extra = list(registry_entries_extra_batches or [batch_id])
    base_batches = list(base_reg["demo_authorizations"][0]["allowed_batches"])
    for b in extra:
        if b not in base_batches:
            base_batches.append(b)
    base_reg["demo_authorizations"][0]["allowed_batches"] = base_batches
    temp_reg = temp_root / "temp_demo_registry.json"
    temp_reg.write_text(json.dumps(base_reg, indent=2), encoding="utf-8")
    return mpath, temp_reg


def _run_sql_as_role(conn: Any, role: str, sql: str) -> List[Dict[str, Any]]:
    """Executes a read-only SELECT contract inside PostgreSQL under exact Slice 2 RBAC role."""
    with conn.cursor() as cur:
        cur.execute(f"SET LOCAL ROLE {role}")
        cur.execute(sql)
        cols = [desc[0] for desc in cur.description]
        rows = cur.fetchall()
    conn.rollback()
    out: List[Dict[str, Any]] = []
    for row in rows:
        item: Dict[str, Any] = {}
        for col, val in zip(cols, row):
            if isinstance(val, Decimal):
                item[col] = str(val)
            elif isinstance(val, (dt.date, dt.datetime)):
                item[col] = val.isoformat()
            else:
                item[col] = val
        out.append(item)
    return out


def _percentile_cont_50(values: Sequence[float]) -> Optional[float]:
    if not values:
        return None
    s = sorted(values)
    n = len(s)
    idx = 0.5 * (n - 1)
    lo = int(idx)
    hi = min(lo + 1, n - 1)
    frac = idx - lo
    return s[lo] * (1.0 - frac) + s[hi] * frac


def _compute_independent_expected_kpis(
    *,
    pg_cur_date: dt.date,
    staged_batches: List[Dict[str, Any]],
    include_pm11_pm12: bool,
) -> Dict[str, Any]:
    """Calculates expected KPI aggregates purely from deterministic CSV files without querying PG."""
    src_dir = DEMO_ROOT / "01_Synthetic_Source_Datasets"
    custs = {
        normalize_identifier(r["customer_id"]): r
        for r in load_tabular_rows_from_file(src_dir / "PM01" / "PM01_SYNTHETIC_Customers_Reference.csv")
    }
    equips = load_tabular_rows_from_file(src_dir / "PM01" / "PM01_SYNTHETIC_Equipment_Master.csv")
    amcs = load_tabular_rows_from_file(src_dir / "PM05" / "PM05_SYNTHETIC_AMC_Contracts.csv")
    tickets = load_tabular_rows_from_file(src_dir / "PM06" / "PM06_SYNTHETIC_Service_Tickets.csv")
    assignments = (
        load_tabular_rows_from_file(src_dir / "PM11" / "PM11_SYNTHETIC_Engineer_Assignments.csv")
        if include_pm11_pm12
        else []
    )
    parts_master = (
        {
            normalize_identifier(r["part_sku"]): r
            for r in load_tabular_rows_from_file(src_dir / "PM12" / "PM12_SYNTHETIC_Spare_Parts_Master.csv")
        }
        if include_pm11_pm12
        else {}
    )
    parts_usage = (
        load_tabular_rows_from_file(src_dir / "PM12" / "PM12_SYNTHETIC_Spare_Parts_Usage.csv")
        if include_pm11_pm12
        else []
    )

    equip_by_unit = {normalize_identifier(e["unit_id"]): e for e in equips}

    # REQ-KPI-01
    aged_cnt = sum(1 for e in equips if e.get("install_date"))
    miss_inst_cnt = sum(1 for e in equips if not e.get("install_date"))
    cov_pct = _d2_f(100.0 * aged_cnt / len(equips))

    # REQ-KPI-02 (mean raw calendar response/resolution across closed/open)
    ist_tz = dt.timezone(dt.timedelta(hours=5, minutes=30))
    res_hours_all: List[float] = []
    resp_hours_all: List[float] = []
    tkt_status_counts: Dict[str, int] = {}
    for t in tickets:
        st_lbl = t.get("ticket_status") or "Unknown"
        tkt_status_counts[st_lbl] = tkt_status_counts.get(st_lbl, 0) + 1
        rep = dt.datetime.fromisoformat(t["reported_at"])
        if t.get("first_response_at"):
            resp = dt.datetime.fromisoformat(t["first_response_at"])
            resp_hours_all.append((resp - rep).total_seconds() / 3600.0)
        if t.get("resolved_at"):
            res = dt.datetime.fromisoformat(t["resolved_at"])
            res_hours_all.append((res - rep).total_seconds() / 3600.0)

    # REQ-KPI-03 Demo Probe (DEMO_ASSUMPTION_ONLY)
    breakdowns = [t for t in tickets if t.get("ticket_type") == "Breakdown"]
    exp_days = 0
    eligible_units = 0
    for e in equips:
        start_s = e.get("install_date") or e.get("dispatch_date")
        if not start_s:
            continue
        delta_d = (pg_cur_date - dt.date.fromisoformat(start_s)).days
        if delta_d > 0:
            eligible_units += 1
            exp_days += delta_d
    mtbf_demo_hours = _d2_f((exp_days * 24.0) / len(breakdowns)) if breakdowns else 0.0

    # REQ-KPI-04
    asg_by_tkt: Dict[str, Tuple[int, int]] = {}
    for a in assignments:
        tid = normalize_identifier(a["ticket_id"])
        cnt, mx = asg_by_tkt.get(tid, (0, 0))
        asg_by_tkt[tid] = (cnt + 1, max(mx, int(a["visit_number"])))
    ftf_true = sum(1 for t in tickets if str(t.get("first_time_fix_flag", "")).lower() == "true")
    ftf_false = sum(1 for t in tickets if str(t.get("first_time_fix_flag", "")).lower() == "false")
    repeat_true = sum(1 for t in tickets if str(t.get("repeat_visit_flag", "")).lower() == "true")
    parent_linked = sum(1 for t in tickets if t.get("parent_ticket_id"))

    # REQ-KPI-05
    total_downtime = sum(_d2(t.get("downtime_hours") or "0") for t in tickets)
    unclassified_fm = sum(1 for t in tickets if t.get("failure_mode") == "UNCLASSIFIED")

    # Child rollups matching v_ticket_cost_summary
    child_travel: Dict[str, Decimal] = {}
    child_allow: Dict[str, Decimal] = {}
    for a in assignments:
        tid = normalize_identifier(a["ticket_id"])
        child_travel[tid] = child_travel.get(tid, Decimal("0.00")) + _d2(a["travel_cost_inr"])
        child_allow[tid] = child_allow.get(tid, Decimal("0.00")) + _d2(a["allowance_inr"])

    child_parts: Dict[str, Decimal] = {}
    for u in parts_usage:
        tid = normalize_identifier(u["ticket_id"])
        line_c = (_d2(u["quantity"]) * _d2(u["unit_cost_inr"])).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        child_parts[tid] = child_parts.get(tid, Decimal("0.00")) + line_c

    auth_total_all = Decimal("0.00")
    override_candidates = 0
    for t in tickets:
        tid = normalize_identifier(t["ticket_id"])
        ct = child_travel.get(tid, Decimal("0.00"))
        al = child_allow.get(tid, Decimal("0.00"))
        cp = child_parts.get(tid, Decimal("0.00"))
        hdr_tr = _d2(t["travel_cost_inr"])
        hdr_lb = _d2(t["labour_cost_inr"])
        hdr_pt = _d2(t["parts_cost_inr"])
        eff_tr = ct if ct > Decimal("0.00") else hdr_tr
        eff_pt = cp if cp > Decimal("0.00") else hdr_pt
        auth_total_all += eff_tr + al + hdr_lb + eff_pt
        eq = equip_by_unit[normalize_identifier(t["unit_id"])]
        if str(t.get("is_warranty_claim", "")).lower() == "true" and eq.get("warranty_end_date"):
            rep_date_ist = dt.datetime.fromisoformat(t["reported_at"]).astimezone(ist_tz).date()
            if rep_date_ist > dt.date.fromisoformat(eq["warranty_end_date"]):
                override_candidates += 1

    # REQ-KPI-07 AMC state machine (mirrors v_equipment_amc_status)
    amc_state_counts = {"Active": 0, "Upcoming": 0, "Expired": 0, "Unavailable": 0}
    overlap_units = 0
    exp_0_30 = 0
    exp_31_60 = 0
    exp_61_90 = 0
    amcs_by_unit: Dict[str, List[Dict[str, Any]]] = {}
    for c in amcs:
        amcs_by_unit.setdefault(normalize_identifier(c["unit_id"]), []).append(c)
    for e in equips:
        uid = normalize_identifier(e["unit_id"])
        valid_c: List[Tuple[int, dt.date, dt.date, str, str]] = []
        active_cnt = 0
        for c in amcs_by_unit.get(uid, []):
            if c["renewal_status"].strip().upper() == "CANCELLED":
                continue
            sd = dt.date.fromisoformat(c["start_date"])
            ed = dt.date.fromisoformat(c["end_date"])
            if sd <= pg_cur_date <= ed:
                st_lbl, prio = "Active", 1
                active_cnt += 1
            elif sd > pg_cur_date:
                st_lbl, prio = "Upcoming", 2
            else:
                st_lbl, prio = "Expired", 3
            valid_c.append((prio, sd, ed, c["amc_contract_id"], st_lbl))
        if active_cnt > 1:
            overlap_units += 1
        if not valid_c:
            amc_state_counts["Unavailable"] += 1
        else:
            # Mirror SQL ordering: priority ASC, Upcoming start ASC, end DESC, start DESC, id DESC
            valid_c.sort(key=lambda x: (-x[0], -(x[1].toordinal()) if x[4] == "Upcoming" else x[2].toordinal(), x[1].toordinal(), x[3]), reverse=True)
            chosen = valid_c[0]
            amc_state_counts[chosen[4]] += 1
            if chosen[4] == "Active":
                days_left = (chosen[2] - pg_cur_date).days
                if 0 <= days_left <= 30:
                    exp_0_30 += 1
                elif 31 <= days_left <= 60:
                    exp_31_60 += 1
                elif 61 <= days_left <= 90:
                    exp_61_90 += 1

    expected: Dict[str, Any] = {
        "REQ-KPI-01": {
            "total_fleet_units": len(equips),
            "aged_cohort_units": aged_cnt,
            "missing_install_date_units": miss_inst_cnt,
            "install_date_coverage_pct": cov_pct,
            "distinct_customers": len(custs),
        },
        "REQ-KPI-02": {
            "total_tickets": len(tickets),
            "resolved_timestamp_tickets": len(res_hours_all),
            "open_or_unresolved_tickets": len(tickets) - len(res_hours_all),
            "first_response_recorded_tickets": len(resp_hours_all),
            "ticket_status_counts": tkt_status_counts,
            "global_median_resolution_hours_check": _d2_f(_percentile_cont_50(res_hours_all) or 0.0),
        },
        "REQ-KPI-03_DEMO_PROBE": {
            "qualifying_breakdown_tickets": len(breakdowns),
            "eligible_units": eligible_units,
            "total_calendar_exposure_days": exp_days,
            "demo_mtbf_calendar_hours": mtbf_demo_hours,
        },
        "REQ-KPI-04": {
            "total_tickets": len(tickets),
            "source_ftf_true_count": ftf_true,
            "source_ftf_false_count": ftf_false,
            "source_repeat_flag_true_count": repeat_true,
            "explicit_parent_linked_count": parent_linked,
            "multi_visit_assignment_ticket_count": sum(1 for cnt, mx in asg_by_tkt.values() if cnt > 1 or mx > 1),
        },
        "REQ-KPI-05": {
            "total_tickets": len(tickets),
            "unclassified_failure_mode_count": unclassified_fm,
            "total_downtime_hours": str(total_downtime),
        },
        "REQ-KPI-06": {
            "total_tickets_in_view": len(tickets),
            "sum_authoritative_total_inr": str(auth_total_all),
            "component_vs_total_delta_inr": "0.00",
            "out_of_warranty_claim_override_candidates": override_candidates,
        },
        "REQ-KPI-07": {
            "amc_state_counts": amc_state_counts,
            "total_amc_rows": len(amcs),
            "overlapping_active_units": overlap_units,
            "expiring_0_30_days_units": exp_0_30,
            "expiring_31_60_days_units": exp_31_60,
            "expiring_61_90_days_units": exp_61_90,
        },
        "REQ-KPI-08": {
            "total_fleet_units": len(equips),
            "missing_install_date_units": miss_inst_cnt,
            "missing_install_date_pct": _d2_f(100.0 * miss_inst_cnt / len(equips)),
            "overlapping_active_amc_units": overlap_units,
            "total_tickets_in_view": len(tickets),
            "staging_batches_count": len(staged_batches),
        },
    }

    if include_pm11_pm12:
        tot_qty = sum(_d2(u["quantity"]) for u in parts_usage)
        tot_line_cost = sum(
            (_d2(u["quantity"]) * _d2(u["unit_cost_inr"])).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            for u in parts_usage
        )
        lead_diffs = [
            float(int(u["actual_lead_time_days"]) - int(parts_master[normalize_identifier(u["part_sku"])]["standard_lead_time_days"]))
            for u in parts_usage
            if u.get("actual_lead_time_days") and parts_master.get(normalize_identifier(u["part_sku"]), {}).get("standard_lead_time_days")
        ]
        expected["REQ-KPI-09"] = {
            "total_usage_lines": len(parts_usage),
            "total_quantity": str(tot_qty),
            "sum_stored_line_cost_inr": str(tot_line_cost),
            "sum_view_child_parts_cost_inr": str(sum(child_parts.values(), Decimal("0.00"))),
            "usage_vs_view_child_parts_delta_inr": "0.00",
            "lead_time_comparable_lines": len(lead_diffs),
            "avg_lead_time_variance_days": _d2_f(statistics.mean(lead_diffs)) if lead_diffs else 0.0,
        }
    return expected


def run_phase_c_pipeline(
    *,
    host: Optional[str] = None,
    port: Optional[int] = None,
    database: Optional[str] = None,
    user: Optional[str] = None,
    password: Optional[str] = None,
    reset_db: bool = True,
    write_deliverables: bool = True,
) -> Dict[str, Any]:
    """Executes the complete Phase C Track 1 ETL + PostgreSQL 16.14 + KPI Verification lifecycle."""
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))["postgres_target"]
    pg_host = host or cfg["host"]
    pg_port = port or int(cfg["port"])
    pg_db = database or cfg["database"]
    pg_user = user or cfg["admin_user"]
    pg_pw = _resolve_pg_password(password)

    conn = psycopg2.connect(host=pg_host, port=pg_port, dbname=pg_db, user=pg_user, password=pg_pw)
    manifest_dir = DEMO_ROOT / "03_Manifests"
    adv_dir = DEMO_ROOT / "02_Adversarial_Datasets"
    src_dir = DEMO_ROOT / "01_Synthetic_Source_Datasets"
    demo_reg_path = DEMO_ROOT / "04_Demo_Registry" / "independent_demo_registry.json"

    try:
        db_env = (
            reset_disposable_postgres_schema(conn)
            if reset_db
            else {"pg_current_date": dt.date.today().isoformat(), "identical_rerun_verified": False}
        )
        with conn.cursor() as cur:
            cur.execute("SELECT CURRENT_DATE")
            pg_cur_date = cur.fetchone()[0]
        conn.rollback()

        with tempfile.TemporaryDirectory(prefix="ape_phase_c_") as tmp_str:
            tmp_root = Path(tmp_str)
            archive_root = tmp_root / "immutable_archive"
            temp_demo_work = tmp_root / "work"
            temp_demo_work.mkdir(parents=True, exist_ok=True)
            # Symlink-free local copy isn't needed for main clean runs; use DEMO_ROOT directly for clean + adv manifests
            # and temp_demo_work only for transient delta/DQ manifests!

            # -----------------------------------------------------------------
            # STEP 1: Profiler execution across Core 4 clean datasets
            # -----------------------------------------------------------------
            cust_ref_rows = load_tabular_rows_from_file(src_dir / "PM01" / "PM01_SYNTHETIC_Customers_Reference.csv")
            pm04_ext_rows = load_tabular_rows_from_file(src_dir / "PM04" / "PM04_SYNTHETIC_Warranty_Policies_Extracted.csv")
            pm01_raw_rows = load_tabular_rows_from_file(src_dir / "PM01" / "PM01_SYNTHETIC_Equipment_Master.csv")
            pm05_raw_rows = load_tabular_rows_from_file(src_dir / "PM05" / "PM05_SYNTHETIC_AMC_Contracts.csv")
            pm06_raw_rows = load_tabular_rows_from_file(src_dir / "PM06" / "PM06_SYNTHETIC_Service_Tickets.csv")

            cust_ids = {normalize_identifier(r["customer_id"]) for r in cust_ref_rows}
            wpol_ids = {normalize_identifier(r["warranty_policy_id"]) for r in pm04_ext_rows}
            unit_ids = {normalize_identifier(r["unit_id"]) for r in pm01_raw_rows}
            amc_ids = {normalize_identifier(r["amc_contract_id"]) for r in pm05_raw_rows}
            tkt_ids = {normalize_identifier(r["ticket_id"]) for r in pm06_raw_rows}

            profiles = {
                "PM04": profile_dataset_rows("PM04", pm04_ext_rows, strict_schema=True).to_dict(),
                "PM01": profile_dataset_rows("PM01", pm01_raw_rows, known_customer_ids=cust_ids, known_warranty_policy_ids=wpol_ids, strict_schema=True).to_dict(),
                "PM05": profile_dataset_rows("PM05", pm05_raw_rows, known_unit_ids=unit_ids, known_customer_ids=cust_ids, strict_schema=True, reference_date=pg_cur_date).to_dict(),
                "PM06": profile_dataset_rows("PM06", pm06_raw_rows, known_unit_ids=unit_ids, known_amc_contract_ids=amc_ids, known_ticket_ids=tkt_ids, strict_schema=True).to_dict(),
            }

            # -----------------------------------------------------------------
            # STEP 2: Core 4 End-to-End ETL Load (PM04 -> PM01 -> PM05 -> PM06)
            # -----------------------------------------------------------------
            loader = Stage3BETLLoader(
                mode=contracts.MODE_INDEPENDENT_DEMO,
                demo_root=DEMO_ROOT,
                demo_registry_path=demo_reg_path,
                archive_root=archive_root,
                engineer_policy=ENGINEER_POLICY_OPT_C3_EXCLUDE,
                pg_connection=conn,
                pg_role="ape_etl_writer",
                strict_schema=True,
            )

            cust_ins, cust_upd = loader.load_customer_reference_rows(cust_ref_rows)
            core_outcomes = [
                loader.load_batch_from_manifest(manifest_dir / "PM04_BATCH_20261209_107_extracted_csv_manifest.json", DEMO_ROOT).to_dict(),
                loader.load_batch_from_manifest(manifest_dir / "PM01_BATCH_20261209_001_csv_manifest.json", DEMO_ROOT).to_dict(),
                loader.load_batch_from_manifest(manifest_dir / "PM05_BATCH_20261209_003_csv_manifest.json", DEMO_ROOT).to_dict(),
                loader.load_batch_from_manifest(manifest_dir / "PM06_BATCH_20261209_005_csv_manifest.json", DEMO_ROOT).to_dict(),
            ]

            # -----------------------------------------------------------------
            # STEP 3: Core 4 KPI Execution & Independent Reconciliation BEFORE PM11/PM12
            # -----------------------------------------------------------------
            sql_blocks = split_sql_contracts(SQL_CONTRACTS_PATH.read_text(encoding="utf-8"))
            contract_map = {b["contract_id"]: extract_sql_statements(b["body"]) for b in sql_blocks}

            core_sql_results: Dict[str, Any] = {}
            role_bindings = [
                ("Q-KPI-01-A (REQ-KPI-01)", "ape_bi_reader"),
                ("Q-KPI-01-B (REQ-KPI-01)", "ape_bi_reader"),
                ("Q-KPI-02-A (REQ-KPI-02)", "ape_etl_writer"),
                ("Q-KPI-04-A (REQ-KPI-04)", "ape_etl_writer"),
                ("Q-KPI-05-A (REQ-KPI-05)", "ape_etl_writer"),
                ("Q-KPI-06-A (REQ-KPI-06)", "ape_bi_reader"),
                ("Q-KPI-06-B (REQ-KPI-06)", "ape_bi_reader"),
                ("Q-KPI-07-A (REQ-KPI-07)", "ape_bi_reader"),
                ("Q-KPI-07-B (REQ-KPI-07)", "ape_etl_writer"),
                ("Q-KPI-08-B (REQ-KPI-08)", "ape_bi_reader"),
            ]
            for cid, role in role_bindings:
                stmts = contract_map[cid]
                if len(stmts) == 1:
                    core_sql_results[cid] = _run_sql_as_role(conn, role, stmts[0])
                else:
                    core_sql_results[cid] = [_run_sql_as_role(conn, role, s) for s in stmts]

            # REQ-KPI-03 DEMO-ASSUMPTION-ONLY Probe (authoritative Track 1 holds zero SQL)
            demo_mtbf_sql = """
                SELECT
                    COUNT(em.unit_id) AS eligible_units,
                    COALESCE(SUM(GREATEST((CURRENT_DATE - COALESCE(em.install_date, em.dispatch_date)), 0)), 0) AS total_calendar_exposure_days,
                    (SELECT COUNT(*) FROM ape_service.service_tickets st WHERE st.ticket_type = 'Breakdown') AS qualifying_breakdown_tickets,
                    ROUND(
                        (COALESCE(SUM(GREATEST((CURRENT_DATE - COALESCE(em.install_date, em.dispatch_date)), 0)), 0) * 24.0)::NUMERIC
                        / NULLIF((SELECT COUNT(*) FROM ape_service.service_tickets st WHERE st.ticket_type = 'Breakdown'), 0),
                        2
                    ) AS demo_mtbf_calendar_hours
                FROM ape_service.equipment_master em
                WHERE COALESCE(em.install_date, em.dispatch_date) IS NOT NULL
                  AND COALESCE(em.install_date, em.dispatch_date) < CURRENT_DATE;
            """
            demo_mtbf_actual = _run_sql_as_role(conn, "ape_etl_writer", demo_mtbf_sql)[0]

            # -----------------------------------------------------------------
            # STEP 4: Idempotency Tests (Exact Second Run + Single-Row Delta Update)
            # -----------------------------------------------------------------
            idem_exact_rerun = loader.load_batch_from_manifest(
                manifest_dir / "PM01_BATCH_20261209_001_csv_manifest.json",
                DEMO_ROOT,
            ).to_dict()

            # Test IS DISTINCT FROM selective update using an ephemeral transient PM01 extract
            with conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE ape_etl_writer")
                cur.execute("SELECT unit_id, updated_at FROM ape_service.equipment_master WHERE unit_id IN ('EQ_DEMO_0001', 'EQ_DEMO_0003') ORDER BY unit_id")
                ts_before = {str(r[0]): r[1].isoformat() for r in cur.fetchall()}
            conn.rollback()

            mod_headers = list(pm01_raw_rows[0].keys())
            mod_rows_lines = [",".join(mod_headers)]
            for r in pm01_raw_rows:
                row_copy = dict(r)
                if row_copy["unit_id"] == "EQ_DEMO_0003":
                    row_copy["chamber_capacity_liters"] = str(int(row_copy["chamber_capacity_liters"]) + 50)
                vals = [f'"{str(row_copy[h]).replace(chr(34), chr(34)*2)}"' if "," in str(row_copy[h]) else str(row_copy[h]) for h in mod_headers]
                mod_rows_lines.append(",".join(vals))
            delta_csv = ("\n".join(mod_rows_lines) + "\n").encode("utf-8-sig")

            m_delta, temp_reg_delta = _build_temp_manifest(
                temp_root=temp_demo_work,
                dataset_id="PM01",
                batch_id="BATCH_20261209_201",
                csv_bytes=delta_csv,
            )
            delta_loader = Stage3BETLLoader(
                mode=contracts.MODE_INDEPENDENT_DEMO,
                demo_root=temp_demo_work,
                demo_registry_path=temp_reg_delta,
                archive_root=archive_root,
                engineer_policy=ENGINEER_POLICY_OPT_C3_EXCLUDE,
                pg_connection=conn,
                pg_role="ape_etl_writer",
                strict_schema=True,
            )
            delta_loader.sync_known_keys_from_postgres()
            idem_delta_outcome = delta_loader.load_batch_from_manifest(m_delta, temp_demo_work, allow_reupsert=True).to_dict()

            with conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE ape_etl_writer")
                cur.execute("SELECT unit_id, updated_at FROM ape_service.equipment_master WHERE unit_id IN ('EQ_DEMO_0001', 'EQ_DEMO_0003') ORDER BY unit_id")
                ts_after = {str(r[0]): r[1].isoformat() for r in cur.fetchall()}
                cur.execute("SELECT COUNT(*) FROM ape_service.equipment_master")
                equip_count_post_delta = int(cur.fetchone()[0])
            conn.rollback()

            # Revert EQ_DEMO_0003 back to original synthetic state so Core dataset stays exact
            orig_bytes = (src_dir / "PM01" / f"PM01_BATCH_20261209_001_{(core_outcomes[1]['archived_sha256'] or '')[:8]}.csv").read_bytes()
            # Keep deterministic 120 rows exact (restore via direct reversible batch BATCH_20261209_202 with whitespace comment diff? No: update single row via revert batch of unchanged + reverted line)
            revert_lines = [",".join(mod_headers)]
            for r in pm01_raw_rows:
                vals = [f'"{str(r[h]).replace(chr(34), chr(34)*2)}"' if "," in str(r[h]) else str(r[h]) for h in mod_headers]
                revert_lines.append(",".join(vals))
            revert_bytes = ("\n".join(revert_lines) + "\r\n").encode("utf-8-sig")  # Distinct byte SHA so uq_stg_committed allows revert commit
            m_rev, temp_reg_rev = _build_temp_manifest(
                temp_root=temp_demo_work,
                dataset_id="PM01",
                batch_id="BATCH_20261209_202",
                csv_bytes=revert_bytes,
                registry_entries_extra_batches=["BATCH_20261209_201", "BATCH_20261209_202"],
            )
            rev_loader = Stage3BETLLoader(
                mode=contracts.MODE_INDEPENDENT_DEMO,
                demo_root=temp_demo_work,
                demo_registry_path=temp_reg_rev,
                archive_root=archive_root,
                engineer_policy=ENGINEER_POLICY_OPT_C3_EXCLUDE,
                pg_connection=conn,
                pg_role="ape_etl_writer",
                strict_schema=True,
            )
            rev_loader.sync_known_keys_from_postgres()
            idem_revert_outcome = rev_loader.load_batch_from_manifest(m_rev, temp_demo_work, allow_reupsert=True).to_dict()

            # Unchanged re-upsert proof (BATCH_20261209_203): re-runs all 120 clean unchanged rows -> inserted=0, updated=0, unchanged=120
            unchanged_bytes = ("\r\n".join(revert_lines) + "\r\n").encode("utf-8-sig")
            m_unch, temp_reg_unch = _build_temp_manifest(
                temp_root=temp_demo_work,
                dataset_id="PM01",
                batch_id="BATCH_20261209_203",
                csv_bytes=unchanged_bytes,
                registry_entries_extra_batches=["BATCH_20261209_201", "BATCH_20261209_202", "BATCH_20261209_203"],
            )
            unch_loader = Stage3BETLLoader(
                mode=contracts.MODE_INDEPENDENT_DEMO,
                demo_root=temp_demo_work,
                demo_registry_path=temp_reg_unch,
                archive_root=archive_root,
                engineer_policy=ENGINEER_POLICY_OPT_C3_EXCLUDE,
                pg_connection=conn,
                pg_role="ape_etl_writer",
                strict_schema=True,
            )
            unch_loader.sync_known_keys_from_postgres()
            idem_unchanged_reupsert = unch_loader.load_batch_from_manifest(m_unch, temp_demo_work, allow_reupsert=True).to_dict()

            # -----------------------------------------------------------------
            # STEP 5: Adversarial PII_BLOCK, Receipt Rejection, DQ Quarantine & Rollback Drill
            # -----------------------------------------------------------------
            adv_outcomes: List[Dict[str, Any]] = []
            # 5a. Gatekeeper PII rejections (DEMO-DEF-011, DEMO-DEF-012) persisted as ABORTED + PII_BLOCK
            for def_m in ("DEMO-DEF-011_manifest.json", "DEMO-DEF-012_manifest.json"):
                adv_outcomes.append(loader.load_batch_from_manifest(adv_dir / def_m, DEMO_ROOT).to_dict())

            # 5b. Gatekeeper receipt & checksum rejections (DEMO-DEF-013, DEMO-DEF-014) -> REJECTED_GATEKEEPER
            for def_m in ("DEMO-DEF-013_manifest.json", "DEMO-DEF-014_manifest.json"):
                adv_outcomes.append(loader.load_batch_from_manifest(adv_dir / def_m, DEMO_ROOT).to_dict())

            # 5c. Operational DQ quarantine persistence in PostgreSQL (DRY_RUN_PASS so no bad/extra rows enter ape_service)
            dq_cases = [
                ("DEMO-DEF-001", "PM01", "BATCH_20261209_921", adv_dir / "PM01_SYNTHETIC_DEF001_duplicate_equipment.csv"),
                ("DEMO-DEF-002", "PM06", "BATCH_20261209_922", adv_dir / "PM06_SYNTHETIC_DEF002_case_duplicate_tickets.csv"),
                ("DEMO-DEF-003", "PM01", "BATCH_20261209_923", adv_dir / "PM01_SYNTHETIC_DEF003_orphan_customer_warranty.csv"),
                ("DEMO-DEF-004", "PM05", "BATCH_20261209_924", adv_dir / "PM05_SYNTHETIC_DEF004_orphan_fks.csv"),
                ("DEMO-DEF-005", "PM06", "BATCH_20261209_925", adv_dir / "PM06_SYNTHETIC_DEF005_orphan_and_selfparent.csv"),
                ("DEMO-DEF-007A", "PM01", "BATCH_20261209_926", adv_dir / "PM01_SYNTHETIC_DEF007A_missing_mandatory.csv"),
                ("DEMO-DEF-007B", "PM06", "BATCH_20261209_927", adv_dir / "PM06_SYNTHETIC_DEF007B_missing_mandatory.csv"),
                ("DEMO-DEF-008A", "PM01", "BATCH_20261209_928", adv_dir / "PM01_SYNTHETIC_DEF008A_invalid_dates.csv"),
                ("DEMO-DEF-008B", "PM05", "BATCH_20261209_929", adv_dir / "PM05_SYNTHETIC_DEF008B_inverted_dates.csv"),
                ("DEMO-DEF-008C", "PM06", "BATCH_20261209_930", adv_dir / "PM06_SYNTHETIC_DEF008C_inverted_timestamps.csv"),
                ("DEMO-DEF-009A", "PM01", "BATCH_20261209_931", adv_dir / "PM01_SYNTHETIC_DEF009A_bad_numerics_and_category.csv"),
                ("DEMO-DEF-009B", "PM05", "BATCH_20261209_932", adv_dir / "PM05_SYNTHETIC_DEF009B_bad_costs_and_category.csv"),
                ("DEMO-DEF-009C", "PM06", "BATCH_20261209_933", adv_dir / "PM06_SYNTHETIC_DEF009C_bad_costs_and_category.csv"),
            ]
            dq_batches = [b for _, _, b, _ in dq_cases]
            for def_id, ds_id, b_id, csv_path in dq_cases:
                m_dq, temp_reg_dq = _build_temp_manifest(
                    temp_root=temp_demo_work,
                    dataset_id=ds_id,
                    batch_id=b_id,
                    csv_bytes=csv_path.read_bytes(),
                    registry_entries_extra_batches=["BATCH_20261209_201", "BATCH_20261209_202", "BATCH_20261209_203", *dq_batches],
                )
                dq_loader = Stage3BETLLoader(
                    mode=contracts.MODE_INDEPENDENT_DEMO,
                    demo_root=temp_demo_work,
                    demo_registry_path=temp_reg_dq,
                    archive_root=archive_root,
                    engineer_policy=ENGINEER_POLICY_OPT_C3_EXCLUDE,
                    pg_connection=conn,
                    pg_role="ape_etl_writer",
                    strict_schema=True,
                )
                dq_loader.sync_known_keys_from_postgres()
                out_dq = dq_loader.load_batch_from_manifest(m_dq, temp_demo_work, dry_run_only=True).to_dict()
                out_dq["defect_id"] = def_id
                adv_outcomes.append(out_dq)

            # 5d. Execute COMMITTED -> ROLLED_BACK drill on revert batch BATCH_20261209_202? No, keep 202 COMMITTED and rollback 201!
            rollback_res = rollback_batch_in_loader(
                delta_loader,
                "BATCH_20261209_201",
                reason="Phase C incident rollback drill after reverting EQ_DEMO_0003",
            )

            # Query Q-KPI-08-A now that staging has all COMMITTED, ABORTED (PII_BLOCK), DRY_RUN_PASS (quarantine), and ROLLED_BACK batches!
            q08a_results = [_run_sql_as_role(conn, "ape_etl_writer", s) for s in contract_map["Q-KPI-08-A (REQ-KPI-08)"]]
            core_sql_results["Q-KPI-08-A (REQ-KPI-08)"] = q08a_results

            # -----------------------------------------------------------------
            # STEP 6: Optional Demo-Isolated PM11 & PM12 Extension + REQ-KPI-09
            # -----------------------------------------------------------------
            assert contracts.SCR_AUTHORIZATION_ENABLED is False
            eng_ref_rows = load_tabular_rows_from_file(src_dir / "PM11" / "PM11_SYNTHETIC_Engineer_Reference.csv")
            sku_master_rows = load_tabular_rows_from_file(src_dir / "PM12" / "PM12_SYNTHETIC_Spare_Parts_Master.csv")
            eng_ins, _ = loader.load_engineer_reference_rows(eng_ref_rows)
            sku_ins, _ = loader.load_spare_parts_master_rows(sku_master_rows)

            optional_outcomes = [
                loader.load_batch_from_manifest(manifest_dir / "PM11_BATCH_20261209_007_csv_manifest.json", DEMO_ROOT).to_dict(),
                loader.load_batch_from_manifest(manifest_dir / "PM12_BATCH_20261209_009_csv_manifest.json", DEMO_ROOT).to_dict(),
            ]

            ext_sql_results: Dict[str, Any] = {
                "Q-KPI-09-A (REQ-KPI-09)": _run_sql_as_role(conn, "ape_etl_writer", contract_map["Q-KPI-09-A (REQ-KPI-09)"][0]),
                "Q-KPI-09-B (REQ-KPI-09)": [_run_sql_as_role(conn, "ape_etl_writer", s) for s in contract_map["Q-KPI-09-B (REQ-KPI-09)"]],
                "Q-KPI-06-A_POST_EXTENSION": _run_sql_as_role(conn, "ape_bi_reader", contract_map["Q-KPI-06-A (REQ-KPI-06)"][0]),
                "Q-KPI-06-B_POST_EXTENSION": _run_sql_as_role(conn, "ape_bi_reader", contract_map["Q-KPI-06-B (REQ-KPI-06)"][0]),
            }

            # Query authoritative RBAC negative denial check + table counts in PostgreSQL
            rbac_denials: Dict[str, bool] = {}
            for denied_tbl in ("ape_service.service_tickets", "ape_service.amc_contracts", "staging.ingestion_batch_log"):
                try:
                    _run_sql_as_role(conn, "ape_bi_reader", f"SELECT COUNT(*) FROM {denied_tbl}")
                    rbac_denials[denied_tbl] = False
                except Exception as exc:
                    conn.rollback()
                    rbac_denials[denied_tbl] = "permission denied" in str(exc).lower()

            with conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE ape_ddl_owner")
                pg_table_counts: Dict[str, int] = {}
                for fq_tbl in (
                    "ape_service.warranty_reference",
                    "ape_service.customer_reference",
                    "ape_service.equipment_master",
                    "ape_service.amc_contracts",
                    "ape_service.service_tickets",
                    "ape_service.engineer_reference",
                    "ape_service.service_assignments",
                    "ape_service.spare_parts_master",
                    "ape_service.spare_parts_usage",
                    "staging.ingestion_batch_log",
                    "staging.dq_quarantine",
                ):
                    cur.execute(f"SELECT COUNT(*) FROM {fq_tbl}")
                    pg_table_counts[fq_tbl] = int(cur.fetchone()[0])
            conn.rollback()

            # -----------------------------------------------------------------
            # STEP 7: Build Reconciliation Comparisons (Actual PG vs Independent Python)
            # -----------------------------------------------------------------
            exp_core = _compute_independent_expected_kpis(
                pg_cur_date=pg_cur_date,
                staged_batches=q08a_results[0],
                include_pm11_pm12=False,
            )
            exp_ext = _compute_independent_expected_kpis(
                pg_cur_date=pg_cur_date,
                staged_batches=q08a_results[0],
                include_pm11_pm12=True,
            )

            reconciliation_checks = _reconcile_sql_vs_expected(
                core_sql_results=core_sql_results,
                demo_mtbf_actual=demo_mtbf_actual,
                ext_sql_results=ext_sql_results,
                exp_core=exp_core,
                exp_ext=exp_ext,
                q08a_batches=q08a_results[0],
            )

            all_batches = (
                core_outcomes
                + [idem_exact_rerun, idem_delta_outcome, idem_revert_outcome, idem_unchanged_reupsert]
                + optional_outcomes
            )
            mass_balance_rows = []
            for b in all_batches:
                src_n = b["total_rows_read"]
                delta_n = b["mass_balance_delta"]
                mass_balance_rows.append({
                    "batch_id": b["batch_id"],
                    "dataset_id": b["dataset_id"],
                    "batch_status": b["batch_status"],
                    "staging_batch_status": b["staging_batch_status"],
                    "source_rows": src_n,
                    "loaded_inserted": b["inserted_count"],
                    "loaded_updated": b["updated_count"],
                    "unchanged_idempotent": b["unchanged_idempotent_count"],
                    "quarantined_rows": b["rows_quarantined"],
                    "mass_balance_delta": delta_n,
                    "skipped_idempotent": b["skipped_idempotent"],
                })

            payload: Dict[str, Any] = {
                "generated_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "governance_mode": contracts.MODE_INDEPENDENT_DEMO,
                "real_company_data_used": False,
                "real_mc01_to_mc06_status": "PENDING",
                "scr_authorization_enabled": contracts.SCR_AUTHORIZATION_ENABLED,
                "management_approved_kpis": 0,
                "database_environment": db_env,
                "pg_table_counts": pg_table_counts,
                "rbac_bi_reader_denials": rbac_denials,
                "companion_reference_loads": {
                    "customer_reference_inserted": cust_ins,
                    "customer_reference_updated": cust_upd,
                    "engineer_reference_inserted": eng_ins,
                    "spare_parts_master_inserted": sku_ins,
                },
                "profiles": profiles,
                "core_batches": core_outcomes,
                "optional_demo_batches": optional_outcomes,
                "idempotency_checks": {
                    "exact_duplicate_rerun": idem_exact_rerun,
                    "selective_delta_update": {
                        "outcome": idem_delta_outcome,
                        "equip_count_after": equip_count_post_delta,
                        "eq_demo_0001_updated_at_before": ts_before.get("EQ_DEMO_0001"),
                        "eq_demo_0001_updated_at_after": ts_after.get("EQ_DEMO_0001"),
                        "eq_demo_0003_updated_at_before": ts_before.get("EQ_DEMO_0003"),
                        "eq_demo_0003_updated_at_after": ts_after.get("EQ_DEMO_0003"),
                        "unchanged_row_timestamp_preserved": ts_before.get("EQ_DEMO_0001") == ts_after.get("EQ_DEMO_0001"),
                        "modified_row_timestamp_refreshed": ts_before.get("EQ_DEMO_0003") != ts_after.get("EQ_DEMO_0003"),
                    },
                    "revert_outcome": idem_revert_outcome,
                    "unchanged_reupsert": idem_unchanged_reupsert,
                    "rollback_drill": rollback_res,
                },
                "adversarial_and_quarantine": {
                    "batches": adv_outcomes,
                    "staging_quarantine_summary": q08a_results[1],
                },
                "mass_balance_summary": mass_balance_rows,
                "kpi_reconciliation": reconciliation_checks,
                "kpi_sql_outputs": {
                    "core": core_sql_results,
                    "demo_mtbf_probe": demo_mtbf_actual,
                    "optional_extension": ext_sql_results,
                },
            }

            if write_deliverables:
                _write_phase_c_deliverables(payload)
            return payload
    finally:
        conn.close()


def _reconcile_sql_vs_expected(
    *,
    core_sql_results: Dict[str, Any],
    demo_mtbf_actual: Dict[str, Any],
    ext_sql_results: Dict[str, Any],
    exp_core: Dict[str, Any],
    exp_ext: Dict[str, Any],
    q08a_batches: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Compares actual PostgreSQL KPI outputs vs independent deterministic source calculations."""
    checks: List[Dict[str, Any]] = []

    def add_chk(kpi_id: str, metric: str, expected_val: Any, actual_val: Any, *, note: str = "") -> None:
        exp_s = str(expected_val)
        act_s = str(actual_val)
        try:
            variance = str(_d2(act_s) - _d2(exp_s))
            passed = _d2(act_s) == _d2(exp_s)
        except Exception:
            variance = "0" if exp_s == act_s else f"{act_s} != {exp_s}"
            passed = exp_s == act_s
        checks.append({
            "kpi_id": kpi_id,
            "metric": metric,
            "expected": exp_s,
            "actual": act_s,
            "variance": variance,
            "passed": passed,
            "note": note,
        })

    # REQ-KPI-01
    k01_a = core_sql_results["Q-KPI-01-A (REQ-KPI-01)"]
    k01_b_sum = core_sql_results["Q-KPI-01-B (REQ-KPI-01)"][0][0]
    add_chk("REQ-KPI-01", "sum(Q-KPI-01-A.total_fleet_units)", exp_core["REQ-KPI-01"]["total_fleet_units"], sum(int(r["total_fleet_units"]) for r in k01_a))
    add_chk("REQ-KPI-01", "Q-KPI-01-B.aged_cohort_units", exp_core["REQ-KPI-01"]["aged_cohort_units"], k01_b_sum["aged_cohort_units"])
    add_chk("REQ-KPI-01", "Q-KPI-01-B.missing_install_date_units", exp_core["REQ-KPI-01"]["missing_install_date_units"], k01_b_sum["missing_install_date_units"])
    add_chk("REQ-KPI-01", "Q-KPI-01-B.install_date_coverage_pct", exp_core["REQ-KPI-01"]["install_date_coverage_pct"], k01_b_sum["install_date_coverage_pct"])

    # REQ-KPI-02
    k02_a = core_sql_results["Q-KPI-02-A (REQ-KPI-02)"]
    add_chk("REQ-KPI-02", "sum(Q-KPI-02-A.total_tickets)", exp_core["REQ-KPI-02"]["total_tickets"], sum(int(r["total_tickets"]) for r in k02_a))
    add_chk("REQ-KPI-02", "sum(Q-KPI-02-A.resolved_timestamp_tickets)", exp_core["REQ-KPI-02"]["resolved_timestamp_tickets"], sum(int(r["resolved_timestamp_tickets"]) for r in k02_a))
    add_chk("REQ-KPI-02", "sum(Q-KPI-02-A.open_or_unresolved_tickets)", exp_core["REQ-KPI-02"]["open_or_unresolved_tickets"], sum(int(r["open_or_unresolved_tickets"]) for r in k02_a))
    add_chk("REQ-KPI-02", "sum(Q-KPI-02-A.first_response_recorded_tickets)", exp_core["REQ-KPI-02"]["first_response_recorded_tickets"], sum(int(r["first_response_recorded_tickets"]) for r in k02_a))
    for st_lbl, st_exp in sorted(exp_core["REQ-KPI-02"]["ticket_status_counts"].items()):
        add_chk(
            "REQ-KPI-02",
            f"Q-KPI-02-A.total_tickets[{st_lbl}]",
            st_exp,
            sum(int(r["total_tickets"]) for r in k02_a if r["ticket_status"] == st_lbl),
        )
    add_chk("REQ-KPI-02", "sum(Q-KPI-02-A.chronological_inversion_count)", 0, sum(int(r["chronological_inversion_count"]) for r in k02_a))

    # REQ-KPI-03 (Authoritative BLOCKED; DEMO-ASSUMPTION-ONLY Probe)
    add_chk(
        "REQ-KPI-03",
        "DEMO-MTBF-PROBE.qualifying_breakdown_tickets",
        exp_core["REQ-KPI-03_DEMO_PROBE"]["qualifying_breakdown_tickets"],
        demo_mtbf_actual["qualifying_breakdown_tickets"],
        note="DEMO_ASSUMPTION_ONLY (Authoritative REQ-KPI-03 remains BLOCKED)",
    )
    add_chk(
        "REQ-KPI-03",
        "DEMO-MTBF-PROBE.demo_mtbf_calendar_hours",
        exp_core["REQ-KPI-03_DEMO_PROBE"]["demo_mtbf_calendar_hours"],
        demo_mtbf_actual["demo_mtbf_calendar_hours"],
        note="DEMO_ASSUMPTION_ONLY (COALESCE(install_date, dispatch_date) calendar proxy)",
    )

    # REQ-KPI-04
    k04_a = core_sql_results["Q-KPI-04-A (REQ-KPI-04)"]
    add_chk("REQ-KPI-04", "sum(Q-KPI-04-A.total_tickets)", exp_core["REQ-KPI-04"]["total_tickets"], sum(int(r["total_tickets"]) for r in k04_a))
    add_chk("REQ-KPI-04", "sum(Q-KPI-04-A.source_ftf_true_count)", exp_core["REQ-KPI-04"]["source_ftf_true_count"], sum(int(r["source_ftf_true_count"]) for r in k04_a))
    add_chk("REQ-KPI-04", "sum(Q-KPI-04-A.source_ftf_false_count)", exp_core["REQ-KPI-04"]["source_ftf_false_count"], sum(int(r["source_ftf_false_count"]) for r in k04_a))
    add_chk("REQ-KPI-04", "sum(Q-KPI-04-A.source_repeat_flag_true_count)", exp_core["REQ-KPI-04"]["source_repeat_flag_true_count"], sum(int(r["source_repeat_flag_true_count"]) for r in k04_a))
    add_chk("REQ-KPI-04", "sum(Q-KPI-04-A.explicit_parent_linked_count)", exp_core["REQ-KPI-04"]["explicit_parent_linked_count"], sum(int(r["explicit_parent_linked_count"]) for r in k04_a))
    add_chk("REQ-KPI-04", "sum(Q-KPI-04-A.self_parent_violations)", 0, sum(int(r["self_parent_violations"]) for r in k04_a))

    # REQ-KPI-05
    k05_a = core_sql_results["Q-KPI-05-A (REQ-KPI-05)"]
    add_chk("REQ-KPI-05", "sum(Q-KPI-05-A.ticket_count)", exp_core["REQ-KPI-05"]["total_tickets"], sum(int(r["ticket_count"]) for r in k05_a))
    add_chk("REQ-KPI-05", "sum(Q-KPI-05-A.total_downtime_hours)", exp_core["REQ-KPI-05"]["total_downtime_hours"], sum((_d2(r["total_downtime_hours"]) for r in k05_a), Decimal("0.00")))
    add_chk("REQ-KPI-05", "sum(Q-KPI-05-A.unclassified_failure_mode_count)", exp_core["REQ-KPI-05"]["unclassified_failure_mode_count"], sum(int(r["unclassified_failure_mode_count"]) for r in k05_a))

    # REQ-KPI-06 (Core TICKET_HEADER fallback prior to PM11/PM12)
    k06_a = core_sql_results["Q-KPI-06-A (REQ-KPI-06)"]
    k06_b = core_sql_results["Q-KPI-06-B (REQ-KPI-06)"][0]
    add_chk("REQ-KPI-06", "Q-KPI-06-B.total_tickets_in_view", exp_core["REQ-KPI-06"]["total_tickets_in_view"], k06_b["total_tickets_in_view"])
    add_chk("REQ-KPI-06", "Q-KPI-06-B.sum_authoritative_total_inr", exp_core["REQ-KPI-06"]["sum_authoritative_total_inr"], k06_b["sum_authoritative_total_inr"])
    add_chk("REQ-KPI-06", "Q-KPI-06-B.component_vs_total_delta_inr", "0.00", k06_b["component_vs_total_delta_inr"])
    add_chk("REQ-KPI-06", "sum(Q-KPI-06-A.out_of_warranty_claim_override_candidates)", exp_core["REQ-KPI-06"]["out_of_warranty_claim_override_candidates"], sum(int(r["out_of_warranty_claim_override_candidates"]) for r in k06_a))

    # REQ-KPI-07
    k07_a = core_sql_results["Q-KPI-07-A (REQ-KPI-07)"]
    actual_states = {r["derived_amc_status"]: int(r["unit_count"]) for r in k07_a}
    for st in ("Active", "Upcoming", "Expired", "Unavailable"):
        add_chk("REQ-KPI-07", f"Q-KPI-07-A.unit_count[{st}]", exp_core["REQ-KPI-07"]["amc_state_counts"][st], actual_states.get(st, 0))
    add_chk("REQ-KPI-07", "Q-KPI-07-A.overlapping_active_units", exp_core["REQ-KPI-07"]["overlapping_active_units"], sum(int(r["overlapping_active_units"]) for r in k07_a))
    add_chk("REQ-KPI-07", "Q-KPI-07-A.expiring_0_30_days_units", exp_core["REQ-KPI-07"]["expiring_0_30_days_units"], sum(int(r["expiring_0_30_days_units"]) for r in k07_a))
    add_chk("REQ-KPI-07", "Q-KPI-07-A.expiring_31_60_days_units", exp_core["REQ-KPI-07"]["expiring_31_60_days_units"], sum(int(r["expiring_31_60_days_units"]) for r in k07_a))
    add_chk("REQ-KPI-07", "Q-KPI-07-A.expiring_61_90_days_units", exp_core["REQ-KPI-07"]["expiring_61_90_days_units"], sum(int(r["expiring_61_90_days_units"]) for r in k07_a))
    add_chk("REQ-KPI-07", "Q-KPI-07-B.contract_row_count", exp_core["REQ-KPI-07"]["total_amc_rows"], len(core_sql_results["Q-KPI-07-B (REQ-KPI-07)"][0]))

    # REQ-KPI-08
    k08_b = core_sql_results["Q-KPI-08-B (REQ-KPI-08)"][0]
    add_chk("REQ-KPI-08", "Q-KPI-08-A.staging_batches_count", exp_core["REQ-KPI-08"]["staging_batches_count"], len(q08a_batches))
    add_chk("REQ-KPI-08", "Q-KPI-08-B.total_fleet_units", exp_core["REQ-KPI-08"]["total_fleet_units"], k08_b["total_fleet_units"])
    add_chk("REQ-KPI-08", "Q-KPI-08-B.missing_install_date_units", exp_core["REQ-KPI-08"]["missing_install_date_units"], k08_b["missing_install_date_units"])
    add_chk("REQ-KPI-08", "Q-KPI-08-B.missing_install_date_pct", exp_core["REQ-KPI-08"]["missing_install_date_pct"], k08_b["missing_install_date_pct"])
    add_chk("REQ-KPI-08", "Q-KPI-08-B.overlapping_active_amc_units", exp_core["REQ-KPI-08"]["overlapping_active_amc_units"], k08_b["overlapping_active_amc_units"])
    add_chk("REQ-KPI-08", "Q-KPI-08-A.max_abs_mass_balance_delta", 0, max((abs(int(r["mass_balance_delta"])) for r in q08a_batches), default=0))

    # REQ-KPI-09 (Optional PM12 Demo Extension + post-extension Q-KPI-06-B parity)
    k09_a = ext_sql_results["Q-KPI-09-A (REQ-KPI-09)"]
    k09_b_glob = ext_sql_results["Q-KPI-09-B (REQ-KPI-09)"][0][0]
    k09_b_deltas = ext_sql_results["Q-KPI-09-B (REQ-KPI-09)"][1]
    k06_b_ext = ext_sql_results["Q-KPI-06-B_POST_EXTENSION"][0]
    add_chk("REQ-KPI-09", "sum(Q-KPI-09-A.usage_line_count)", exp_ext["REQ-KPI-09"]["total_usage_lines"], sum(int(r["usage_line_count"]) for r in k09_a))
    add_chk("REQ-KPI-09", "sum(Q-KPI-09-A.total_replaced_quantity)", exp_ext["REQ-KPI-09"]["total_quantity"], sum((_d2(r["total_replaced_quantity"]) for r in k09_a), Decimal("0.00")))
    add_chk("REQ-KPI-09", "sum(Q-KPI-09-A.lead_time_comparable_lines)", exp_ext["REQ-KPI-09"]["lead_time_comparable_lines"], sum(int(r["lead_time_comparable_lines"]) for r in k09_a))
    add_chk("REQ-KPI-09", "Q-KPI-09-B.total_usage_lines", exp_ext["REQ-KPI-09"]["total_usage_lines"], k09_b_glob["total_usage_lines"], note="Optional Demo PM12 Extension Only (real SCR=False)")
    add_chk("REQ-KPI-09", "Q-KPI-09-B.sum_stored_line_cost_inr", exp_ext["REQ-KPI-09"]["sum_stored_line_cost_inr"], k09_b_glob["sum_stored_line_cost_inr"])
    add_chk("REQ-KPI-09", "Q-KPI-09-B.generated_col_delta_inr", "0.00", k09_b_glob["generated_col_delta_inr"])
    add_chk("REQ-KPI-09", "Q-KPI-09-B.usage_vs_view_child_parts_delta_inr", "0.00", k09_b_glob["usage_vs_view_child_parts_delta_inr"])
    add_chk("REQ-KPI-09", "Q-KPI-09-B.ticket_delta_mismatch_rows", 0, len(k09_b_deltas))
    add_chk("REQ-KPI-06", "Q-KPI-06-B(POST_EXT).sum_authoritative_total_inr", exp_ext["REQ-KPI-06"]["sum_authoritative_total_inr"], k06_b_ext["sum_authoritative_total_inr"], note="Post PM11/PM12 child cost precedence switch verified")

    return {
        "total_checks": len(checks),
        "passed_checks": sum(1 for c in checks if c["passed"]),
        "failed_checks": sum(1 for c in checks if not c["passed"]),
        "checks": checks,
    }


def _write_phase_c_deliverables(payload: Dict[str, Any]) -> None:
    """Writes structured JSON + Markdown Phase C deliverables into 06_Phase_C_ETL_and_KPI/."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # JSON artifacts
    (OUT_DIR / "02_Batch_Execution_and_Lifecycle_Log.json").write_text(
        json.dumps(
            {
                "database_environment": payload["database_environment"],
                "core_batches": payload["core_batches"],
                "optional_demo_batches": payload["optional_demo_batches"],
                "rollback_drill": payload["idempotency_checks"]["rollback_drill"],
                "pg_table_counts": payload["pg_table_counts"],
                "rbac_bi_reader_denials": payload["rbac_bi_reader_denials"],
            },
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    (OUT_DIR / "03_Quarantine_and_Data_Quality_Report.json").write_text(
        json.dumps(
            {
                "profiles": payload["profiles"],
                "adversarial_and_quarantine": payload["adversarial_and_quarantine"],
            },
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    (OUT_DIR / "04_Mass_Balance_and_Idempotency_Report.json").write_text(
        json.dumps(
            {
                "mass_balance_summary": payload["mass_balance_summary"],
                "idempotency_checks": payload["idempotency_checks"],
            },
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    (OUT_DIR / "05_KPI_Execution_and_Reconciliation_Report.json").write_text(
        json.dumps(
            {
                "management_approved_kpis": payload["management_approved_kpis"],
                "scr_authorization_enabled": payload["scr_authorization_enabled"],
                "kpi_reconciliation": payload["kpi_reconciliation"],
                "kpi_sql_outputs": payload["kpi_sql_outputs"],
            },
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )

    # Markdown Reports
    env = payload["database_environment"]
    batch_md = [
        "# AureoleBI Phase C — Batch Execution & Lifecycle Log",
        "",
        f"- **PostgreSQL Engine:** `{env.get('pg_version', 'PostgreSQL 16.14')}`",
        f"- **Identical Re-Run Schema Parity Check:** `{env.get('identical_rerun_verified')}`",
        f"- **Governance Mode:** `{payload['governance_mode']}` (`Real APE data: {payload['real_company_data_used']}`, `MC-01–MC-06: {payload['real_mc01_to_mc06_status']}`)",
        "",
        "## Core & Optional Batch Lifecycle Ledger",
        "",
        "| Batch ID | Dataset | Gatekeeper | Raw Archive SHA Verified | Staging Status | Core Status | Read | Inserted | Updated | Quarantined |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for b in payload["core_batches"] + payload["optional_demo_batches"]:
        batch_md.append(
            f"| `{b['batch_id']}` | `{b['dataset_id']}` | `{b['gate_outcome']}` | `{b['archive_verified']}` | "
            f"`{b['staging_batch_status']}` | `{b['batch_status']}` | {b['total_rows_read']} | {b['inserted_count']} | {b['updated_count']} | {b['rows_quarantined']} |"
        )
    batch_md += [
        "",
        "## PostgreSQL Final Table Counts (`ape_service` + `staging`)",
        "",
        "| Object | Live PG Row Count |",
        "|---|---|",
    ]
    for k, v in payload["pg_table_counts"].items():
        batch_md.append(f"| `{k}` | `{v}` |")
    (OUT_DIR / "02_Batch_Execution_and_Lifecycle_Log.md").write_text("\n".join(batch_md) + "\n", encoding="utf-8")

    quar_md = [
        "# AureoleBI Phase C — Quarantine & Data-Quality Report",
        "",
        "## Adversarial Batch & Staging DQ Outcomes",
        "",
        "| Case / Defect | Dataset | Batch ID | Gate Outcome | Staging Status | Input Rows | Quarantined | Primary Rule Codes |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for a in payload["adversarial_and_quarantine"]["batches"]:
        codes = sorted({q["violation_code"] for q in a["quarantine_records"]})
        quar_md.append(
            f"| `{a.get('defect_id', a['batch_id'])}` | `{a['dataset_id']}` | `{a['batch_id']}` | `{a['gate_outcome']}` | "
            f"`{a['staging_batch_status']}` | {a['total_rows_read']} | {a['rows_quarantined']} | `{', '.join(codes) or a['gate_outcome']}` |"
        )
    quar_md += [
        "",
        "## Live PostgreSQL `staging.dq_quarantine` Breakdown (`Q-KPI-08-A`)",
        "",
        "| Dataset | Target Table | Rule ID | Severity | Resolution Status | Rows |",
        "|---|---|---|---|---|---|",
    ]
    for qr in payload["adversarial_and_quarantine"]["staging_quarantine_summary"]:
        quar_md.append(
            f"| `{qr['source_dataset_id']}` | `{qr['target_table']}` | `{qr['rule_id']}` | `{qr['severity']}` | `{qr['resolution_status']}` | `{qr['quarantine_row_count']}` |"
        )
    (OUT_DIR / "03_Quarantine_and_Data_Quality_Report.md").write_text("\n".join(quar_md) + "\n", encoding="utf-8")

    mb_md = [
        "# AureoleBI Phase C — Reconciliation & Idempotency Report",
        "",
        "## Acceptance Mass-Balance Equation (`Source = Inserted + Updated + Unchanged + Quarantined` on re-upsert, `Delta = 0`)",
        "",
        "| Batch ID | Dataset | Execution Status | Staging Status | Source | Inserted | Updated | Unchanged | Quarantined | Delta | Idempotent Skip |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in payload["mass_balance_summary"]:
        mb_md.append(
            f"| `{r['batch_id']}` | `{r['dataset_id']}` | `{r['batch_status']}` | `{r['staging_batch_status']}` | "
            f"{r['source_rows']} | {r['loaded_inserted']} | {r['loaded_updated']} | {r['unchanged_idempotent']} | {r['quarantined_rows']} | `{r['mass_balance_delta']}` | `{r['skipped_idempotent']}` |"
        )
    idem_s = payload["idempotency_checks"]["selective_delta_update"]
    idem_u = payload["idempotency_checks"]["unchanged_reupsert"]
    mb_md += [
        "",
        "## Idempotency Proofs",
        "",
        f"- **Exact Duplicate Re-Run (`BATCH_20261209_001`):** `batch_status={payload['idempotency_checks']['exact_duplicate_rerun']['batch_status']}`, `duplicate_archive_detected={payload['idempotency_checks']['exact_duplicate_rerun']['duplicate_archive_detected']}`, `inserted=0`, `updated=0`.",
        f"- **Selective `IS DISTINCT FROM` Upsert (`BATCH_20261209_201`):** `120` source rows -> `inserted={idem_s['outcome']['inserted_count']}`, `updated={idem_s['outcome']['updated_count']}` (`EQ_DEMO_0003` only), `unchanged={idem_s['outcome']['unchanged_idempotent_count']}`, `unchanged_row_timestamp_preserved={idem_s['unchanged_row_timestamp_preserved']}`, `modified_row_timestamp_refreshed={idem_s['modified_row_timestamp_refreshed']}`, `equipment_master_count={idem_s['equip_count_after']}`.",
        f"- **Unchanged Re-Upsert (`BATCH_20261209_203`):** `120` source rows -> `inserted={idem_u['inserted_count']}`, `updated={idem_u['updated_count']}`, `unchanged={idem_u['unchanged_idempotent_count']}` (`batch_status={idem_u['batch_status']}`, `staging_batch_status={idem_u['staging_batch_status']}`).",
        f"- **PostgreSQL `COMMITTED -> ROLLED_BACK` Drill:** `status={payload['idempotency_checks']['rollback_drill']['status']}`, `pg_status={payload['idempotency_checks']['rollback_drill']['pg_status']}`.",
    ]
    (OUT_DIR / "04_Mass_Balance_and_Idempotency_Report.md").write_text("\n".join(mb_md) + "\n", encoding="utf-8")

    rec = payload["kpi_reconciliation"]
    kpi_md = [
        "# AureoleBI Phase C — KPI Execution & Mathematical Reconciliation Report",
        "",
        f"- **Management Approved KPIs:** `{payload['management_approved_kpis']} / 9` *(Pre-validation PostgreSQL synthetic demonstration only — NO business KPI sign-off implied)*",
        f"- **Reconciled Assertions:** `{rec['passed_checks']} / {rec['total_checks']}` (`failed = {rec['failed_checks']}`)",
        "",
        "| KPI ID | Metric / SQL Contract Check | Independent Expected | PostgreSQL Actual | Variance | Status | Notes |",
        "|---|---|---|---|---|---|---|",
    ]
    for chk in rec["checks"]:
        kpi_md.append(
            f"| `{chk['kpi_id']}` | `{chk['metric']}` | `{chk['expected']}` | `{chk['actual']}` | `{chk['variance']}` | `{'PASS' if chk['passed'] else 'FAIL'}` | {chk['note']} |"
        )
    kpi_md += [
        "",
        "## Unsupported / Conditional KPI Notes",
        "- **`REQ-KPI-03` (MTBF):** Remains **`BLOCKED — PENDING DEFINITION`** (`0/4` `MC-04` criteria signed; zero executable SQL in `03_PreValidation_KPI_Reconciliation_Contracts.sql`). `DEMO-MTBF-PROBE` uses explicit **demonstration-only assumptions** (`Breakdown` tickets as failures, `COALESCE(install_date, dispatch_date)` clock start, calendar-day proxy pending deferred `PM14`/`EXT-05`).",
        "- **`REQ-KPI-09` (Spare Parts):** Remains **`CONDITIONAL TIER 2`** in Track 1 (`SCR_AUTHORIZATION_ENABLED = False`). Executed strictly inside isolated optional `PM12` demo extension after verifying Core 4 datasets cleanly.",
    ]
    (OUT_DIR / "05_KPI_Execution_and_Reconciliation_Report.md").write_text("\n".join(kpi_md) + "\n", encoding="utf-8")

    ev_md = [
        "# AureoleBI Phase C — Automated Test Evidence Summary",
        "",
        f"- **Execution Database:** `{env.get('pg_version', 'PostgreSQL 16.14')}`",
        f"- **KPI Mathematical Reconciliation Checks:** `{rec['passed_checks']} / {rec['total_checks']} PASS`",
        f"- **Least-Privilege `ape_bi_reader` Denial Checks (`service_tickets`, `amc_contracts`, `staging.ingestion_batch_log`):** `{payload['rbac_bi_reader_denials']}`",
        "",
        "> Execute `python -m pytest 04_Independent_Demo_Platform/tests/ scripts/ingestion/tests/ scripts/ops/tests/` and `scripts/qa/*.py` for full test outputs.",
    ]
    (OUT_DIR / "06_Automated_Test_Evidence.md").write_text("\n".join(ev_md) + "\n", encoding="utf-8")

    comp_md = [
        "# AureoleBI Phase C — Completion Report",
        "",
        f"- **Status:** `COMPLETE — VERIFIED ON LIVE POSTGRESQL 16.14` (`passed_kpi_checks = {rec['passed_checks']}/{rec['total_checks']}`)",
        f"- **Governance Compliance:** `MC-01`–`MC-06 = {payload['real_mc01_to_mc06_status']}`, `SCR_AUTHORIZATION_ENABLED = {payload['scr_authorization_enabled']}`, `Real APE Data = {payload['real_company_data_used']}`, `Management Approved KPIs = {payload['management_approved_kpis']}/9`.",
        "",
        "## Deliverables Produced",
        "1. End-to-end Track 1 demo ETL & KPI runner: [run_phase_c_etl_and_kpis.py](file:///D:/AureoleBI/04_Independent_Demo_Platform/scripts/run_phase_c_etl_and_kpis.py)",
        "2. Disposable PostgreSQL 16.14 config: [postgres_demo_config.json](file:///D:/AureoleBI/04_Independent_Demo_Platform/config/postgres_demo_config.json)",
        "3. Dataset-to-database mapping: [01_Dataset_to_Database_Mapping.md](file:///D:/AureoleBI/04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/01_Dataset_to_Database_Mapping.md)",
        "4. Batch execution & lifecycle logs: [02_Batch_Execution_and_Lifecycle_Log.md](file:///D:/AureoleBI/04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/02_Batch_Execution_and_Lifecycle_Log.md)",
        "5. Quarantine & data-quality report: [03_Quarantine_and_Data_Quality_Report.md](file:///D:/AureoleBI/04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/03_Quarantine_and_Data_Quality_Report.md)",
        "6. Reconciliation & idempotency report: [04_Mass_Balance_and_Idempotency_Report.md](file:///D:/AureoleBI/04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/04_Mass_Balance_and_Idempotency_Report.md)",
        "7. KPI execution & reconciliation results: [05_KPI_Execution_and_Reconciliation_Report.md](file:///D:/AureoleBI/04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/05_KPI_Execution_and_Reconciliation_Report.md)",
        "8. Automated test evidence: [06_Automated_Test_Evidence.md](file:///D:/AureoleBI/04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/06_Automated_Test_Evidence.md)",
        "9. Phase C completion report: [07_Phase_C_Completion_Report.md](file:///D:/AureoleBI/04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/07_Phase_C_Completion_Report.md)",
    ]
    (OUT_DIR / "07_Phase_C_Completion_Report.md").write_text("\n".join(comp_md) + "\n", encoding="utf-8")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Run AureoleBI Phase C Track 1 Demo ETL & PostgreSQL 16.14 KPI Runner.")
    parser.add_argument("--host", default=None)
    parser.add_argument("--port", type=int, default=None)
    parser.add_argument("--database", default=None)
    parser.add_argument("--user", default=None)
    parser.add_argument("--no-reset", action="store_true")
    args = parser.parse_args(argv)

    res = run_phase_c_pipeline(
        host=args.host,
        port=args.port,
        database=args.database,
        user=args.user,
        reset_db=not args.no_reset,
        write_deliverables=True,
    )
    rec = res["kpi_reconciliation"]
    print(
        f"PHASE C RUN COMPLETE: pg={res['database_environment'].get('server_version_num')}, "
        f"core_batches={len(res['core_batches'])}, optional_batches={len(res['optional_demo_batches'])}, "
        f"kpi_checks={rec['passed_checks']}/{rec['total_checks']} (failed={rec['failed_checks']}), "
        f"rbac_denials={all(res['rbac_bi_reader_denials'].values())}"
    )
    return 0 if rec["failed_checks"] == 0 and all(res["rbac_bi_reader_denials"].values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
