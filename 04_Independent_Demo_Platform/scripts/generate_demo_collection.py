"""Deterministic Track 1 Independent Demo Data Collection Generator.

Generates an isolated, reproducible synthetic dataset collection under
04_Independent_Demo_Platform/ (completely separate from Track 1 real data,
AureoleBI_Synthetic_Stage3B_DryRun, and Track 2 aureole_synth).

All outputs:
- Use fixed PRNG seed (20261209) and fixed deterministic timestamps.
- Produce byte-for-byte identical CSV, TXT, PDF, XLSX, and JSON manifests across runs.
- Label every file SYNTHETIC and enforce zero real PII.
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import json
import random
import re
import zipfile
import zlib
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import openpyxl

REPO_ROOT = Path(__file__).resolve().parents[2]
DEMO_ROOT = REPO_ROOT / "04_Independent_Demo_Platform"
SOURCE_DIR = DEMO_ROOT / "01_Synthetic_Source_Datasets"
ADV_DIR = DEMO_ROOT / "02_Adversarial_Datasets"
MANIFEST_DIR = DEMO_ROOT / "03_Manifests"
REGISTRY_DIR = DEMO_ROOT / "04_Demo_Registry"
DOCS_DIR = DEMO_ROOT / "05_Documentation_and_Reports"

SEED = 20261209
GENERATED_DATE = "2026-12-09"
GENERATED_AT_UTC = "2026-12-09T00:00:00Z"
SCHEMA_VERSION = "ape_service_v2.0_demo_collection_v1.0"
DEMO_AUTH_REF = "DEMO-AUTH-20261209-001"
BATCH_PREFIX = "BATCH_20261209"
FIXED_PROP_DT = dt.datetime(2026, 12, 9, 0, 0, 0)
FIXED_ZIP_DT = (2026, 12, 9, 0, 0, 0)
IST_TZ = dt.timezone(dt.timedelta(hours=5, minutes=30))


def sha256_bytes(data: bytes) -> str:
    """Computes lowercase hex SHA-256 digest."""
    return hashlib.sha256(data).hexdigest().lower()


def rows_to_csv_bytes(headers: Sequence[str], rows: Sequence[Sequence[Any]], *, bom: bool = False) -> bytes:
    """Serializes tabular rows deterministically into UTF-8 CSV bytes."""
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(headers)
    for row in rows:
        writer.writerow(["" if val is None else val for val in row])
    return buf.getvalue().encode("utf-8-sig" if bom else "utf-8")


def rows_to_xlsx_bytes(headers: Sequence[str], rows: Sequence[Sequence[Any]], sheet_name: str = "Data") -> bytes:
    """Serializes tabular rows into deterministic, macro-free XLSX bytes with normalized ZIP metadata."""
    wb = openpyxl.Workbook()
    wb.properties.created = FIXED_PROP_DT
    wb.properties.modified = FIXED_PROP_DT
    wb.properties.creator = "SYNTHETIC_DEMO_GENERATOR"
    wb.properties.title = f"SYNTHETIC_{sheet_name}"
    ws = wb.active
    ws.title = sheet_name[:31]
    ws.append(list(headers))
    for row in rows:
        ws.append([None if val == "" else val for val in row])

    raw_bio = io.BytesIO()
    wb.save(raw_bio)
    wb.close()

    norm_bio = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(raw_bio.getvalue()), "r") as zin, zipfile.ZipFile(
        norm_bio, "w", compression=zipfile.ZIP_DEFLATED
    ) as zout:
        for info in sorted(zin.infolist(), key=lambda x: x.filename):
            new_info = zipfile.ZipInfo(filename=info.filename, date_time=FIXED_ZIP_DT)
            new_info.compress_type = zipfile.ZIP_DEFLATED
            data = zin.read(info.filename)
            if info.filename == "docProps/core.xml":
                xml_txt = re.sub(
                    r"(<dcterms:modified\b[^>]*>)[^<]*(</dcterms:modified>)",
                    rf"\g<1>{GENERATED_AT_UTC}\g<2>",
                    data.decode("utf-8"),
                )
                data = xml_txt.encode("utf-8")
            zout.writestr(new_info, data)
    return norm_bio.getvalue()


def build_pdf_bytes(lines: Sequence[str]) -> bytes:
    """Builds a minimal pure-Python %PDF-1.4 payload readable by the Gatekeeper FlateDecode parser."""
    ops: List[str] = []
    y_pos = 760
    for line in lines:
        escaped = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        ops.append(f"BT /F1 10 Tf 50 {y_pos} Td ({escaped}) Tj ET")
        y_pos -= 15
    stream_raw = "\n".join(ops).encode("latin-1", errors="replace")
    compressed = zlib.compress(stream_raw)
    return (
        b"%PDF-1.4\n"
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /Contents 4 0 R >>\nendobj\n"
        b"4 0 obj\n<< /Filter /FlateDecode /Length "
        + str(len(compressed)).encode("ascii")
        + b" >>\nstream\n"
        + compressed
        + b"\nendstream\nendobj\n"
        b"trailer\n<< /Root 1 0 R >>\n%%EOF\n"
    )


def _write_canonical_dataset(
    *,
    dataset_dir: Path,
    friendly_name: str,
    batch_id: str,
    dataset_id: str,
    ext: str,
    payload: bytes,
    row_count: int,
    column_count: int,
    source_system_tag: str,
    notes: str,
    demo_root: Path,
    manifest_dir: Path,
    manifest_name: Optional[str] = None,
) -> Dict[str, Any]:
    """Writes friendly & canonical payload files plus a Gatekeeper-compliant INDEPENDENT_DEMO manifest."""
    dataset_dir.mkdir(parents=True, exist_ok=True)
    manifest_dir.mkdir(parents=True, exist_ok=True)

    sha = sha256_bytes(payload)
    canonical_filename = f"{dataset_id}_{batch_id}_{sha[:8]}.{ext}"
    friendly_path = dataset_dir / f"{friendly_name}.{ext}"
    canonical_path = dataset_dir / canonical_filename

    friendly_path.write_bytes(payload)
    canonical_path.write_bytes(payload)

    rel_from_demo = canonical_path.relative_to(demo_root).as_posix()
    manifest_obj = {
        "batch_id": batch_id,
        "dataset_id": dataset_id,
        "file_format": ext.upper(),
        "original_filename": canonical_filename,
        "file_relpath": rel_from_demo,
        "raw_storage_relpath": f"demo/raw/{batch_id}/{canonical_filename}",
        "sha256_checksum": sha,
        "file_size_bytes": len(payload),
        "row_count": row_count,
        "column_count": column_count,
        "schema_version": SCHEMA_VERSION,
        "generated_at_utc": GENERATED_AT_UTC,
        "random_seed": SEED,
        "target_entity_code": "APE",
        "source_system_tag": source_system_tag,
        "mc06_release_ref": "DEMO-NO-MC06",
        "demo_auth_ref": DEMO_AUTH_REF,
        "received_date": GENERATED_DATE,
        "data_classification": "SYNTHETIC_INDEPENDENT_DEMO",
        "synthetic_label": "SYNTHETIC",
        "notes": notes,
    }
    m_filename = manifest_name or f"{dataset_id}_{batch_id}_{ext}_manifest.json"
    manifest_path = manifest_dir / m_filename
    manifest_path.write_text(json.dumps(manifest_obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    return {
        "dataset_id": dataset_id,
        "batch_id": batch_id,
        "file_format": ext.upper(),
        "row_count": row_count,
        "column_count": column_count,
        "schema_version": SCHEMA_VERSION,
        "generated_at_utc": GENERATED_AT_UTC,
        "synthetic_label": "SYNTHETIC",
        "friendly_relpath": friendly_path.relative_to(demo_root).as_posix(),
        "canonical_relpath": rel_from_demo,
        "manifest_relpath": manifest_path.relative_to(demo_root).as_posix(),
        "sha256_checksum": sha,
        "file_size_bytes": len(payload),
        "notes": notes,
    }


def _write_adv_case(
    *,
    adv_dir: Path,
    demo_root: Path,
    defect_id: str,
    dataset_id: str,
    record_key: str,
    field: str,
    defect_category: str,
    filename: str,
    payload: bytes,
    expected_layer: str,
    expected_outcome: str,
    expected_rule_code: str,
    batch_id: Optional[str] = None,
    manifest_overrides: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Writes an adversarial payload (and optional manifest) and returns its defect registry entry."""
    adv_dir.mkdir(parents=True, exist_ok=True)
    fpath = adv_dir / filename
    fpath.write_bytes(payload)
    sha = sha256_bytes(payload)

    manifest_rel = ""
    if batch_id is not None:
        ext = fpath.suffix.lstrip(".").lower()
        m_obj: Dict[str, Any] = {
            "batch_id": batch_id,
            "dataset_id": dataset_id,
            "file_format": ext.upper(),
            "original_filename": filename,
            "file_relpath": fpath.relative_to(demo_root).as_posix(),
            "raw_storage_relpath": f"demo/raw/{batch_id}/{filename}",
            "sha256_checksum": sha,
            "file_size_bytes": len(payload),
            "target_entity_code": "APE",
            "source_system_tag": "DEMO_SYNTH_ADV_TEST",
            "mc06_release_ref": "DEMO-NO-MC06",
            "demo_auth_ref": DEMO_AUTH_REF,
            "received_date": GENERATED_DATE,
            "data_classification": "SYNTHETIC_INDEPENDENT_DEMO",
            "synthetic_label": "SYNTHETIC",
        }
        if manifest_overrides:
            m_obj.update(manifest_overrides)
        mpath = adv_dir / f"{defect_id}_manifest.json"
        mpath.write_text(json.dumps(m_obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        manifest_rel = mpath.relative_to(demo_root).as_posix()

    return {
        "defect_id": defect_id,
        "dataset_id": dataset_id,
        "record_key": record_key,
        "field": field,
        "defect_category": defect_category,
        "file_relpath": fpath.relative_to(demo_root).as_posix(),
        "manifest_relpath": manifest_rel,
        "sha256": sha,
        "expected_layer": expected_layer,
        "expected_outcome": expected_outcome,
        "expected_rule_code": expected_rule_code,
    }


def _generate_pm04(
    *,
    source_dir: Path,
    manifest_dir: Path,
    demo_root: Path,
) -> Tuple[List[List[Any]], List[str], List[Dict[str, Any]]]:
    """Generates 6 fictional warranty policy documents (12/18/24 months) and structured extraction records."""
    pm04_dir = source_dir / "PM04"
    specs = [
        ("WPOL_DEMO_01", "Horizontal Autoclave", 12, True, True, False, True,
         "Door silicone gaskets, safety valve springs, and fuses excluded from standard warranty.", "2023-01-01", "", True, "txt"),
        ("WPOL_DEMO_02", "Vertical Autoclave", 12, True, True, False, True,
         "Wear seals, chamber O-rings, and third-party steam utility damage excluded.", "2023-06-01", "", True, "pdf"),
        ("WPOL_DEMO_03", "Pure Steam Generator", 18, True, True, True, True,
         "Feedwater scaling above RO conductivity limits and filter cartridges excluded.", "2024-01-01", "", True, "txt"),
        ("WPOL_DEMO_04", "ETO Sterilizer", 18, True, False, False, True,
         "Single-use ETO gas cartridges, vacuum oil, and catalytic media excluded; travel billed extra.", "2024-04-01", "", True, "pdf"),
        ("WPOL_DEMO_05", "Multi-Column Distillation", 24, True, True, True, True,
         "CIP chemical reagents, gaskets, and mechanical seal faces excluded.", "2024-07-01", "2028-12-31", True, "txt"),
        ("WPOL_DEMO_06", "Lab Autoclave Benchtop", 24, True, True, False, True,
         "Door gasket, heating cartridge consumables, and customer voltage surges excluded.", "2025-01-01", "2029-12-31", True, "pdf"),
    ]
    headers = [
        "warranty_policy_id", "model_type", "standard_warranty_months",
        "parts_covered", "labour_covered", "travel_covered",
        "consumables_excluded", "exclusions_summary", "effective_from",
        "effective_to", "active_flag", "target_entity_code",
        "data_classification", "synthetic_label",
    ]
    rows: List[List[Any]] = []
    entries: List[Dict[str, Any]] = []

    for idx, (pol_id, model, months, parts, labour, travel, cons, excl, eff_from, eff_to, active, ext) in enumerate(specs, start=1):
        rows.append([
            pol_id, model, months, parts, labour, travel, cons,
            f"SYNTHETIC POLICY {pol_id}: {excl}", eff_from, eff_to, active,
            "APE", "SYNTHETIC_INDEPENDENT_DEMO", "SYNTHETIC",
        ])
        doc_lines = [
            "SYNTHETIC WARRANTY POLICY DOCUMENT - INDEPENDENT DEMO ONLY",
            f"Classification: SYNTHETIC_INDEPENDENT_DEMO | Policy ID: {pol_id} | Target Entity: APE",
            f"Covered Model: {model}",
            f"Standard Warranty Duration: {months} months (install_date or dispatch_date + 18m demo rule)",
            f"Coverage Matrix: parts_covered={parts}, labour_covered={labour}, travel_covered={travel}, consumables_excluded={cons}",
            f"Effective Window: {eff_from} to {eff_to or 'OPEN_ENDED'} | Active={active}",
            f"Exclusions Summary: {excl}",
            "Governance Notice: SYNTHETIC DEMO RECORD ONLY - ZERO REAL APE COMPANY SIGNATURE",
        ]
        payload = ("\n".join(doc_lines) + "\n").encode("utf-8") if ext == "txt" else build_pdf_bytes(doc_lines)
        batch_id = f"{BATCH_PREFIX}_{100 + idx:03d}"
        entries.append(
            _write_canonical_dataset(
                dataset_dir=pm04_dir,
                friendly_name=f"PM04_SYNTHETIC_Policy_{idx:02d}_{pol_id}",
                batch_id=batch_id,
                dataset_id="PM04",
                ext=ext,
                payload=payload,
                row_count=len(doc_lines),
                column_count=1,
                source_system_tag="DEMO_SYNTH_POLICY_DOC",
                notes=f"SYNTHETIC fictional PM04 warranty policy ({months}m) for {model}",
                demo_root=demo_root,
                manifest_dir=manifest_dir,
                manifest_name=f"PM04_{batch_id}_{pol_id}_{ext}_manifest.json",
            )
        )

    entries.append(
        _write_canonical_dataset(
            dataset_dir=pm04_dir,
            friendly_name="PM04_SYNTHETIC_Warranty_Policies_Extracted",
            batch_id=f"{BATCH_PREFIX}_107",
            dataset_id="PM04",
            ext="csv",
            payload=rows_to_csv_bytes(headers, rows),
            row_count=len(rows),
            column_count=len(headers),
            source_system_tag="DEMO_SYNTH_POLICY_EXT",
            notes="6 structured synthetic PM04 warranty extraction records (12/18/24 months)",
            demo_root=demo_root,
            manifest_dir=manifest_dir,
            manifest_name=f"PM04_{BATCH_PREFIX}_107_extracted_csv_manifest.json",
        )
    )
    entries.append(
        _write_canonical_dataset(
            dataset_dir=pm04_dir,
            friendly_name="PM04_SYNTHETIC_Warranty_Policies_Extracted",
            batch_id=f"{BATCH_PREFIX}_108",
            dataset_id="PM04",
            ext="xlsx",
            payload=rows_to_xlsx_bytes(headers, rows, "PM04_Warranty_Policies"),
            row_count=len(rows),
            column_count=len(headers),
            source_system_tag="DEMO_SYNTH_POLICY_EXT",
            notes="6 structured synthetic PM04 warranty extraction records XLSX",
            demo_root=demo_root,
            manifest_dir=manifest_dir,
            manifest_name=f"PM04_{BATCH_PREFIX}_108_extracted_xlsx_manifest.json",
        )
    )
    return rows, headers, entries


def _generate_pm01(
    *,
    rng: random.Random,
    pm04_rows: Sequence[Sequence[Any]],
    source_dir: Path,
    manifest_dir: Path,
    demo_root: Path,
) -> Tuple[List[List[Any]], List[str], Dict[str, Dict[str, Any]], List[List[Any]], List[str], List[Dict[str, Any]]]:
    """Generates 40 synthetic customer records and 120 equipment records across 4 families."""
    pm01_dir = source_dir / "PM01"
    segments = ["Pharma", "Biotech", "Hospital", "Research", "Chemical"]
    regions = [
        ("West", "Maharashtra"),
        ("West", "Gujarat"),
        ("South", "Karnataka"),
        ("South", "Telangana"),
        ("North", "Himachal Pradesh"),
        ("Central", "Madhya Pradesh"),
        ("East", "West Bengal"),
        ("Export", "UAE"),
    ]

    cust_headers = [
        "customer_id", "client_segment", "region", "state_or_country",
        "is_key_account", "active_flag", "target_entity_code",
        "data_classification", "synthetic_label",
    ]
    cust_rows: List[List[Any]] = []
    cust_map: Dict[str, Tuple[str, str, str, bool, bool]] = {}
    for c in range(1, 41):
        cid = f"CUST_{c:04d}"
        seg = segments[(c - 1) % len(segments)]
        reg, state = regions[(c - 1) % len(regions)]
        key_acc = (c % 5 == 0)
        cust_map[cid] = (seg, reg, state, key_acc, True)
        cust_rows.append([
            cid, seg, reg, state, key_acc, True,
            "APE", "SYNTHETIC_INDEPENDENT_DEMO", "SYNTHETIC",
        ])

    # Standalone 40-customer reference CSV + XLSX (explicit synthetic reference file)
    (pm01_dir).mkdir(parents=True, exist_ok=True)
    cust_csv_bytes = rows_to_csv_bytes(cust_headers, cust_rows)
    cust_xlsx_bytes = rows_to_xlsx_bytes(cust_headers, cust_rows, "PM01_Customers_Reference")
    (pm01_dir / "PM01_SYNTHETIC_Customers_Reference.csv").write_bytes(cust_csv_bytes)
    (pm01_dir / "PM01_SYNTHETIC_Customers_Reference.xlsx").write_bytes(cust_xlsx_bytes)

    # 4 balanced equipment families (30 units each = 120 total)
    family_models = [
        ("Autoclave", [("Horizontal Autoclave", [250, 500, 1000]), ("Vertical Autoclave", [100, 150, 200]), ("Lab Autoclave Benchtop", [50, 75, 100])]),
        ("PSG", [("Pure Steam Generator", [300, 500, 1200])]),
        ("ETO_Sterilizer", [("ETO Sterilizer", [400, 800, 1500])]),
        ("Distillation", [("Multi-Column Distillation", [500, 1000, 2000])]),
    ]
    controls = ["PLC_HMI", "Microprocessor", "Relay_Logic"]
    statuses = ["Active", "Active", "Active", "Under_Warranty", "Decommissioned"]
    policy_by_model = {r[1]: (r[0], int(r[2])) for r in pm04_rows}

    eq_headers = [
        "unit_id", "model_type", "product_family", "chamber_capacity_liters",
        "control_type", "customer_id", "client_segment", "region", "state_or_country",
        "is_key_account", "active_flag", "warranty_policy_id", "manufacturing_year",
        "dispatch_date", "install_date", "sat_date", "warranty_start_date",
        "warranty_end_date", "lifecycle_status", "target_entity_code",
        "data_classification", "synthetic_label",
    ]
    eq_rows: List[List[Any]] = []
    unit_meta: Dict[str, Dict[str, Any]] = {}
    base_date = dt.date(2022, 1, 15)

    for u in range(1, 121):
        uid = f"EQ_DEMO_{u:04d}"
        fam, model_opts = family_models[(u - 1) % 4]
        model, caps = model_opts[((u - 1) // 4) % len(model_opts)]
        cap = caps[rng.randrange(len(caps))]
        ctrl = controls[rng.randrange(len(controls))]
        cid = f"CUST_{((u - 1) % 40) + 1:04d}"
        seg, reg, state, key_acc, cust_active = cust_map[cid]
        wpol_id, wmonths = policy_by_model[model]

        dispatch = base_date + dt.timedelta(days=u * 10 + rng.randint(0, 4))
        mfg_year = dispatch.year
        # 18 units keep install_date/sat_date NULL to test ISS-3A-02 nullable commissioning
        if u % 7 == 0:
            install_s, sat_s = "", ""
            w_start = dispatch
        else:
            install = dispatch + dt.timedelta(days=rng.randint(6, 22))
            sat = install + dt.timedelta(days=rng.randint(1, 9))
            install_s, sat_s = install.isoformat(), sat.isoformat()
            w_start = install
        w_end = w_start + dt.timedelta(days=30 * wmonths)
        status = statuses[rng.randrange(len(statuses))]

        eq_rows.append([
            uid, model, fam, cap, ctrl, cid, seg, reg, state, key_acc, cust_active,
            wpol_id, mfg_year, dispatch.isoformat(), install_s, sat_s,
            w_start.isoformat(), w_end.isoformat(), status, "APE",
            "SYNTHETIC_INDEPENDENT_DEMO", "SYNTHETIC",
        ])
        unit_meta[uid] = {
            "customer_id": cid,
            "dispatch_date": dispatch,
            "w_start": w_start,
            "w_end": w_end,
            "product_family": fam,
            "model_type": model,
        }

    entries = [
        _write_canonical_dataset(
            dataset_dir=pm01_dir,
            friendly_name="PM01_SYNTHETIC_Equipment_Master",
            batch_id=f"{BATCH_PREFIX}_001",
            dataset_id="PM01",
            ext="csv",
            payload=rows_to_csv_bytes(eq_headers, eq_rows, bom=True),
            row_count=len(eq_rows),
            column_count=len(eq_headers),
            source_system_tag="DEMO_SYNTH_ERP_EQUIP",
            notes="120 synthetic equipment records across 40 synthetic customers and 4 families (CSV UTF-8 BOM)",
            demo_root=demo_root,
            manifest_dir=manifest_dir,
        ),
        _write_canonical_dataset(
            dataset_dir=pm01_dir,
            friendly_name="PM01_SYNTHETIC_Equipment_Master",
            batch_id=f"{BATCH_PREFIX}_002",
            dataset_id="PM01",
            ext="xlsx",
            payload=rows_to_xlsx_bytes(eq_headers, eq_rows, "PM01_Equipment_Master"),
            row_count=len(eq_rows),
            column_count=len(eq_headers),
            source_system_tag="DEMO_SYNTH_ERP_EQUIP",
            notes="120 synthetic equipment records across 40 synthetic customers and 4 families (XLSX)",
            demo_root=demo_root,
            manifest_dir=manifest_dir,
        ),
    ]
    return eq_rows, eq_headers, unit_meta, cust_rows, cust_headers, entries


def _generate_pm05(
    *,
    rng: random.Random,
    unit_meta: Dict[str, Dict[str, Any]],
    source_dir: Path,
    manifest_dir: Path,
    demo_root: Path,
) -> Tuple[List[List[Any]], List[str], Dict[str, str], List[Dict[str, Any]]]:
    """Generates 64 synthetic AMC contracts across Active/Upcoming/Expired/Cancelled + 2 overlap pairs."""
    pm05_dir = source_dir / "PM05"
    headers = [
        "amc_contract_id", "unit_id", "customer_id", "contract_type",
        "start_date", "end_date", "annual_fee_inr", "entitled_pm_visits",
        "renewal_status", "target_entity_code", "data_classification", "synthetic_label",
    ]
    ctypes = ["Comprehensive", "Non-Comprehensive", "Calibration_Only"]
    ref_today = dt.date(2026, 12, 9)
    rows: List[List[Any]] = []
    amc_by_unit: Dict[str, str] = {}

    for a in range(1, 65):
        amc_id = f"AMC_DEMO_{a:04d}"
        if a == 61:
            uid = "EQ_DEMO_0001"  # Intentional active overlap pair 1
        elif a == 62:
            uid = "EQ_DEMO_0002"  # Intentional active overlap pair 2
        else:
            uid = f"EQ_DEMO_{a:04d}"
        cid = unit_meta[uid]["customer_id"]
        ctype = ctypes[(a - 1) % len(ctypes)]

        if a <= 38 or a in (61, 62):
            s_d = ref_today - dt.timedelta(days=110 + (a % 35))
            e_d = s_d + dt.timedelta(days=364)
            rstat = "Renewed" if a % 3 == 0 else "Active"
        elif a <= 48:
            s_d = ref_today + dt.timedelta(days=15 + (a % 30))
            e_d = s_d + dt.timedelta(days=364)
            rstat = "Pending"
        elif a <= 58:
            s_d = ref_today - dt.timedelta(days=480)
            e_d = ref_today - dt.timedelta(days=30 + (a % 20))
            rstat = "Expired"
        else:
            s_d = ref_today - dt.timedelta(days=80)
            e_d = ref_today + dt.timedelta(days=284)
            rstat = "Cancelled"

        fee = round(rng.uniform(24000.0, 98000.0), 2)
        visits = 4 if ctype == "Comprehensive" else 2
        rows.append([
            amc_id, uid, cid, ctype, s_d.isoformat(), e_d.isoformat(),
            f"{fee:.2f}", visits, rstat, "APE", "SYNTHETIC_INDEPENDENT_DEMO", "SYNTHETIC",
        ])
        if rstat in ("Active", "Renewed") and uid not in amc_by_unit:
            amc_by_unit[uid] = amc_id

    entries = [
        _write_canonical_dataset(
            dataset_dir=pm05_dir,
            friendly_name="PM05_SYNTHETIC_AMC_Contracts",
            batch_id=f"{BATCH_PREFIX}_003",
            dataset_id="PM05",
            ext="csv",
            payload=rows_to_csv_bytes(headers, rows),
            row_count=len(rows),
            column_count=len(headers),
            source_system_tag="DEMO_SYNTH_AMC_REG",
            notes="64 synthetic AMC contracts (Active, Upcoming, Expired, Cancelled, 2 active overlap pairs)",
            demo_root=demo_root,
            manifest_dir=manifest_dir,
        ),
        _write_canonical_dataset(
            dataset_dir=pm05_dir,
            friendly_name="PM05_SYNTHETIC_AMC_Contracts",
            batch_id=f"{BATCH_PREFIX}_004",
            dataset_id="PM05",
            ext="xlsx",
            payload=rows_to_xlsx_bytes(headers, rows, "PM05_AMC_Contracts"),
            row_count=len(rows),
            column_count=len(headers),
            source_system_tag="DEMO_SYNTH_AMC_REG",
            notes="64 synthetic AMC contracts XLSX",
            demo_root=demo_root,
            manifest_dir=manifest_dir,
        ),
    ]
    return rows, headers, amc_by_unit, entries


def _generate_pm06(
    *,
    rng: random.Random,
    amc_by_unit: Dict[str, str],
    source_dir: Path,
    manifest_dir: Path,
    demo_root: Path,
) -> Tuple[List[List[Any]], List[str], List[Dict[str, Any]]]:
    """Generates 180 synthetic service tickets covering Breakdown, PM, Warranty, and Installation."""
    pm06_dir = source_dir / "PM06"
    headers = [
        "ticket_id", "unit_id", "amc_contract_id", "parent_ticket_id",
        "reported_at", "first_response_at", "resolved_at", "ticket_type",
        "failure_mode", "severity", "ticket_status", "is_warranty_claim",
        "downtime_hours", "first_time_fix_flag", "repeat_visit_flag",
        "travel_cost_inr", "labour_cost_inr", "parts_cost_inr",
        "engineer_id", "resolution_summary", "target_entity_code",
        "data_classification", "synthetic_label",
    ]
    ttypes = ["Breakdown", "Preventive_Maintenance", "Warranty", "Installation"]
    fmodes = ["Gasket", "Valve", "Vacuum_Pump", "Sensor", "PLC", "Heater", "Mechanical"]
    sevs = ["Critical", "High", "Medium", "Low"]
    rows: List[List[Any]] = []

    for t in range(1, 181):
        tid = f"TKT_DEMO_{t:04d}"
        uid = f"EQ_DEMO_{((t - 1) % 120) + 1:04d}"
        amc_ref = amc_by_unit.get(uid, "")
        parent_tid = f"TKT_DEMO_{t - 100:04d}" if t > 168 else ""

        month = 1 + ((t - 1) % 11)
        day = 1 + ((t - 1) % 27)
        rep_dt = dt.datetime(2026, month, day, 9 + (t % 8), 15, tzinfo=IST_TZ)
        resp_dt = rep_dt + dt.timedelta(hours=rng.randint(1, 10))
        open_ticket = (t % 15 == 0)
        res_dt_s = "" if open_ticket else (resp_dt + dt.timedelta(hours=rng.randint(2, 64))).isoformat()
        t_status = "Open" if open_ticket else "Closed"

        ttype = ttypes[(t - 1) % len(ttypes)]
        fmode = "UNCLASSIFIED" if ttype in ("Preventive_Maintenance", "Installation") else fmodes[rng.randrange(len(fmodes))]
        sev = sevs[rng.randrange(len(sevs))]
        is_war = (ttype == "Warranty")
        dtime = f"{round(rng.uniform(1.5, 42.0), 2):.2f}" if not open_ticket else ""
        ftf = False if parent_tid else (not open_ticket and (t % 4 != 0))
        rep_flag = bool(parent_tid)

        tr_c = round(rng.uniform(450.0, 3200.0), 2)
        lb_c = round(rng.uniform(900.0, 4800.0), 2)
        pt_c = 0.0 if ttype == "Preventive_Maintenance" else round(rng.uniform(600.0, 11500.0), 2)
        eng_id = f"ENG_{((t - 1) % 15) + 1:04d}"
        summary = f"SYNTHETIC DEMO LOG: {ttype} service call for {fmode} on {uid} handled cleanly."

        rows.append([
            tid, uid, amc_ref, parent_tid, rep_dt.isoformat(), resp_dt.isoformat(),
            res_dt_s, ttype, fmode, sev, t_status, is_war, dtime, ftf, rep_flag,
            f"{tr_c:.2f}", f"{lb_c:.2f}", f"{pt_c:.2f}", eng_id, summary, "APE",
            "SYNTHETIC_INDEPENDENT_DEMO", "SYNTHETIC",
        ])

    entries = [
        _write_canonical_dataset(
            dataset_dir=pm06_dir,
            friendly_name="PM06_SYNTHETIC_Service_Tickets",
            batch_id=f"{BATCH_PREFIX}_005",
            dataset_id="PM06",
            ext="csv",
            payload=rows_to_csv_bytes(headers, rows),
            row_count=len(rows),
            column_count=len(headers),
            source_system_tag="DEMO_SYNTH_SVC_DESK",
            notes="180 synthetic service tickets (Breakdown, Preventive_Maintenance, Warranty, Installation)",
            demo_root=demo_root,
            manifest_dir=manifest_dir,
        ),
        _write_canonical_dataset(
            dataset_dir=pm06_dir,
            friendly_name="PM06_SYNTHETIC_Service_Tickets",
            batch_id=f"{BATCH_PREFIX}_006",
            dataset_id="PM06",
            ext="xlsx",
            payload=rows_to_xlsx_bytes(headers, rows, "PM06_Service_Tickets"),
            row_count=len(rows),
            column_count=len(headers),
            source_system_tag="DEMO_SYNTH_SVC_DESK",
            notes="180 synthetic service tickets XLSX",
            demo_root=demo_root,
            manifest_dir=manifest_dir,
        ),
    ]
    return rows, headers, entries


def _generate_pm11(
    *,
    rng: random.Random,
    pm06_rows: Sequence[Sequence[Any]],
    source_dir: Path,
    manifest_dir: Path,
    demo_root: Path,
) -> Tuple[List[List[Any]], List[str], List[List[Any]], List[str], List[Dict[str, Any]]]:
    """Generates 15 synthetic engineers and 210 engineer assignment/visit records (demo-isolated optional PM11)."""
    pm11_dir = source_dir / "PM11"
    eng_headers = [
        "engineer_id", "home_base_region", "skill_tier", "employment_type",
        "active_flag", "target_entity_code", "data_classification", "synthetic_label",
    ]
    regions = ["West", "South", "North", "Central", "East"]
    tiers = ["Senior", "Specialist", "Field_Engineer"]
    emp_types = ["Full_Time", "Full_Time", "Contract"]
    eng_rows: List[List[Any]] = []
    for e in range(1, 16):
        eng_rows.append([
            f"ENG_{e:04d}", regions[(e - 1) % len(regions)], tiers[(e - 1) % len(tiers)],
            emp_types[(e - 1) % len(emp_types)], True, "APE",
            "SYNTHETIC_INDEPENDENT_DEMO", "SYNTHETIC",
        ])
    pm11_dir.mkdir(parents=True, exist_ok=True)
    (pm11_dir / "PM11_SYNTHETIC_Engineer_Reference.csv").write_bytes(rows_to_csv_bytes(eng_headers, eng_rows))
    (pm11_dir / "PM11_SYNTHETIC_Engineer_Reference.xlsx").write_bytes(
        rows_to_xlsx_bytes(eng_headers, eng_rows, "PM11_Engineer_Reference")
    )

    asg_headers = [
        "assignment_id", "ticket_id", "engineer_id", "visit_number",
        "assigned_at", "site_arrival_at", "site_departure_at", "visit_outcome",
        "travel_distance_km", "travel_cost_inr", "allowance_inr",
        "target_entity_code", "data_classification", "synthetic_label",
    ]
    asg_rows: List[List[Any]] = []
    asg_id = 1

    # 180 primary visits (1 per ticket)
    for idx, t_row in enumerate(pm06_rows, start=1):
        tid = t_row[0]
        rep_dt = dt.datetime.fromisoformat(t_row[4])
        is_open = (t_row[10] == "Open")
        eng_id = t_row[18]
        assigned_dt = rep_dt + dt.timedelta(minutes=30)
        arrival_dt = assigned_dt + dt.timedelta(hours=rng.randint(1, 6))
        if is_open:
            dep_s = ""
            outcome = "Pending"
        else:
            dep_dt = arrival_dt + dt.timedelta(hours=rng.randint(2, 10))
            dep_s = dep_dt.isoformat()
            outcome = "Follow_Up_Required" if idx <= 30 else "Resolved"
        dist = round(rng.uniform(12.0, 240.0), 2)
        tr_cost = round(float(t_row[15]), 2)
        allow = round(rng.uniform(250.0, 1200.0), 2)
        asg_rows.append([
            asg_id, tid, eng_id, 1, assigned_dt.isoformat(), arrival_dt.isoformat(),
            dep_s, outcome, f"{dist:.2f}", f"{tr_cost:.2f}", f"{allow:.2f}",
            "APE", "SYNTHETIC_INDEPENDENT_DEMO", "SYNTHETIC",
        ])
        asg_id += 1

    # 30 follow-up visit_number=2 rows -> 210 total assignment/visit records
    for idx in range(30):
        t_row = pm06_rows[idx]
        tid = t_row[0]
        rep_dt = dt.datetime.fromisoformat(t_row[4])
        eng_id = f"ENG_{((idx + 3) % 15) + 1:04d}"
        assigned_dt = rep_dt + dt.timedelta(days=1, hours=1)
        arrival_dt = assigned_dt + dt.timedelta(hours=rng.randint(1, 5))
        dep_dt = arrival_dt + dt.timedelta(hours=rng.randint(2, 8))
        dist = round(rng.uniform(15.0, 210.0), 2)
        tr_cost = round(rng.uniform(350.0, 1800.0), 2)
        allow = round(rng.uniform(250.0, 950.0), 2)
        asg_rows.append([
            asg_id, tid, eng_id, 2, assigned_dt.isoformat(), arrival_dt.isoformat(),
            dep_dt.isoformat(), "Resolved", f"{dist:.2f}", f"{tr_cost:.2f}", f"{allow:.2f}",
            "APE", "SYNTHETIC_INDEPENDENT_DEMO", "SYNTHETIC",
        ])
        asg_id += 1

    entries = [
        _write_canonical_dataset(
            dataset_dir=pm11_dir,
            friendly_name="PM11_SYNTHETIC_Engineer_Assignments",
            batch_id=f"{BATCH_PREFIX}_007",
            dataset_id="PM11",
            ext="csv",
            payload=rows_to_csv_bytes(asg_headers, asg_rows),
            row_count=len(asg_rows),
            column_count=len(asg_headers),
            source_system_tag="DEMO_SYNTH_FIELD_OPS",
            notes="210 synthetic engineer assignment/visit records across 15 engineers (INDEPENDENT_DEMO isolated from real SCR)",
            demo_root=demo_root,
            manifest_dir=manifest_dir,
        ),
        _write_canonical_dataset(
            dataset_dir=pm11_dir,
            friendly_name="PM11_SYNTHETIC_Engineer_Assignments",
            batch_id=f"{BATCH_PREFIX}_008",
            dataset_id="PM11",
            ext="xlsx",
            payload=rows_to_xlsx_bytes(asg_headers, asg_rows, "PM11_Engineer_Assignments"),
            row_count=len(asg_rows),
            column_count=len(asg_headers),
            source_system_tag="DEMO_SYNTH_FIELD_OPS",
            notes="210 synthetic engineer assignment/visit records XLSX",
            demo_root=demo_root,
            manifest_dir=manifest_dir,
        ),
    ]
    return asg_rows, asg_headers, eng_rows, eng_headers, entries


def _generate_pm12(
    *,
    rng: random.Random,
    pm06_rows: Sequence[Sequence[Any]],
    source_dir: Path,
    manifest_dir: Path,
    demo_root: Path,
) -> Tuple[List[List[Any]], List[str], List[List[Any]], List[str], List[Dict[str, Any]]]:
    """Generates 18 synthetic spare parts master items and 95 spare-parts consumption records (demo-isolated PM12)."""
    pm12_dir = source_dir / "PM12"
    master_headers = [
        "part_sku", "part_name", "part_category", "uom",
        "standard_unit_cost_inr", "standard_lead_time_days", "criticality_tier",
        "active_flag", "target_entity_code", "data_classification", "synthetic_label",
    ]
    parts_catalog = [
        ("SKU_DEMO_001", "Synthetic Silicone Door Gasket 500L", "Gasket", "Nos", 1850.00, 3, "Critical"),
        ("SKU_DEMO_002", "Synthetic Silicone Door Gasket 1000L", "Gasket", "Nos", 2650.00, 4, "Critical"),
        ("SKU_DEMO_003", "Synthetic Steam Solenoid Valve 25mm", "Valve", "Nos", 4200.00, 5, "Critical"),
        ("SKU_DEMO_004", "Synthetic Safety Relief Valve SS316", "Valve", "Nos", 5400.00, 7, "Critical"),
        ("SKU_DEMO_005", "Synthetic PT100 Chamber Temperature Probe", "Sensor", "Nos", 2100.00, 3, "Critical"),
        ("SKU_DEMO_006", "Synthetic Pressure Transmitter 0-4 Bar", "Sensor", "Nos", 6800.00, 6, "Critical"),
        ("SKU_DEMO_007", "Synthetic Water-Ring Vacuum Pump Seal Kit", "Pump", "Set", 4950.00, 7, "High"),
        ("SKU_DEMO_008", "Synthetic Vacuum Pump Impeller Assembly", "Pump", "Nos", 9800.00, 10, "High"),
        ("SKU_DEMO_009", "Synthetic Immersion Heating Element 9kW", "Heater", "Nos", 3600.00, 4, "High"),
        ("SKU_DEMO_010", "Synthetic Power Contactor 32A", "Electronics", "Nos", 1450.00, 2, "Standard"),
        ("SKU_DEMO_011", "Synthetic PLC Analog Input Module", "Electronics", "Nos", 11200.00, 12, "Critical"),
        ("SKU_DEMO_012", "Synthetic HMI Touch Overlay 7-Inch", "Electronics", "Nos", 7400.00, 9, "High"),
        ("SKU_DEMO_013", "Synthetic HEPA Vent Filter Cartridge", "Consumable", "Nos", 1250.00, 2, "Standard"),
        ("SKU_DEMO_014", "Synthetic RO Feed Cartridge 5-Micron", "Consumable", "Nos", 650.00, 2, "Standard"),
        ("SKU_DEMO_015", "Synthetic Door Hinge Bearing Bush", "Other", "Nos", 950.00, 5, "Standard"),
        ("SKU_DEMO_016", "Synthetic ETO Abator Media Pack", "Consumable", "Kg", 3100.00, 7, "High"),
        ("SKU_DEMO_017", "Synthetic Sanitary Tri-Clamp EPDM Seal", "Gasket", "Nos", 320.00, 2, "Standard"),
        ("SKU_DEMO_018", "Synthetic Level Switch Float Sensor", "Sensor", "Nos", 2750.00, 4, "High"),
    ]
    master_rows: List[List[Any]] = [
        [sku, name, cat, uom, f"{cost:.2f}", lead, crit, True, "APE", "SYNTHETIC_INDEPENDENT_DEMO", "SYNTHETIC"]
        for (sku, name, cat, uom, cost, lead, crit) in parts_catalog
    ]
    pm12_dir.mkdir(parents=True, exist_ok=True)
    (pm12_dir / "PM12_SYNTHETIC_Spare_Parts_Master.csv").write_bytes(rows_to_csv_bytes(master_headers, master_rows))
    (pm12_dir / "PM12_SYNTHETIC_Spare_Parts_Master.xlsx").write_bytes(
        rows_to_xlsx_bytes(master_headers, master_rows, "PM12_Spare_Parts_Master")
    )

    usage_headers = [
        "usage_id", "ticket_id", "part_sku", "quantity", "unit_cost_inr",
        "line_cost_inr", "is_warranty_covered", "actual_lead_time_days",
        "replaced_at", "target_entity_code", "data_classification", "synthetic_label",
    ]
    eligible_tickets = [r for r in pm06_rows if r[7] != "Preventive_Maintenance"]
    usage_rows: List[List[Any]] = []
    for u in range(1, 96):
        t_row = eligible_tickets[(u - 1) % len(eligible_tickets)]
        tid = t_row[0]
        sku, _name, _cat, _uom, std_cost, std_lead, _crit = parts_catalog[(u - 1) % len(parts_catalog)]
        qty = float(rng.choice([1, 1, 2, 3]))
        unit_cost = round(std_cost * rng.uniform(0.95, 1.05), 2)
        line_cost = round(qty * unit_cost, 2)
        war_cov = bool(t_row[11])
        lead_days = max(0, std_lead + rng.randint(-1, 3))
        rep_date = dt.datetime.fromisoformat(t_row[4]).date() + dt.timedelta(days=rng.randint(0, 2))
        usage_rows.append([
            u, tid, sku, f"{qty:.2f}", f"{unit_cost:.2f}", f"{line_cost:.2f}",
            war_cov, lead_days, rep_date.isoformat(),
            "APE", "SYNTHETIC_INDEPENDENT_DEMO", "SYNTHETIC",
        ])

    entries = [
        _write_canonical_dataset(
            dataset_dir=pm12_dir,
            friendly_name="PM12_SYNTHETIC_Spare_Parts_Usage",
            batch_id=f"{BATCH_PREFIX}_009",
            dataset_id="PM12",
            ext="csv",
            payload=rows_to_csv_bytes(usage_headers, usage_rows),
            row_count=len(usage_rows),
            column_count=len(usage_headers),
            source_system_tag="DEMO_SYNTH_STORES",
            notes="95 synthetic spare-parts consumption records across 18 synthetic SKUs (INDEPENDENT_DEMO isolated from real SCR)",
            demo_root=demo_root,
            manifest_dir=manifest_dir,
        ),
        _write_canonical_dataset(
            dataset_dir=pm12_dir,
            friendly_name="PM12_SYNTHETIC_Spare_Parts_Usage",
            batch_id=f"{BATCH_PREFIX}_010",
            dataset_id="PM12",
            ext="xlsx",
            payload=rows_to_xlsx_bytes(usage_headers, usage_rows, "PM12_Spare_Parts_Usage"),
            row_count=len(usage_rows),
            column_count=len(usage_headers),
            source_system_tag="DEMO_SYNTH_STORES",
            notes="95 synthetic spare-parts consumption records XLSX",
            demo_root=demo_root,
            manifest_dir=manifest_dir,
        ),
    ]
    return usage_rows, usage_headers, master_rows, master_headers, entries


def _generate_adversarial_datasets(
    *,
    adv_dir: Path,
    demo_root: Path,
    pm01_headers: Sequence[str],
    pm01_ok: Sequence[Any],
    pm05_headers: Sequence[str],
    pm05_ok: Sequence[Any],
    pm06_headers: Sequence[str],
    pm06_ok: Sequence[Any],
    pm11_headers: Sequence[str],
    pm11_ok: Sequence[Any],
    pm12_headers: Sequence[str],
    pm12_ok: Sequence[Any],
) -> List[Dict[str, Any]]:
    """Generates adversarial datasets covering every defect type with deterministic expected outcomes."""
    defects: List[Dict[str, Any]] = []

    # 1. Duplicate equipment identifiers (exact + case/whitespace)
    r_d1 = list(pm01_ok); r_d1[0] = "EQ_DEMO_0001"
    r_d2 = list(pm01_ok); r_d2[0] = " eq_demo_0002 "
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-001", dataset_id="PM01",
        record_key="EQ_DEMO_0001 / eq_demo_0002", field="unit_id",
        defect_category="Duplicate equipment identifiers (exact + case-folded)",
        filename="PM01_SYNTHETIC_DEF001_duplicate_equipment.csv",
        payload=rows_to_csv_bytes(pm01_headers, [r_d1, r_d2]),
        expected_layer="COLLECTION_SCHEMA_VALIDATOR",
        expected_outcome="QUARANTINED_DUPLICATE_KEY (2 rows)",
        expected_rule_code="CF08_CASE_FOLDED_PK_COLLISION",
    ))

    # 2. Case-insensitive duplicate ticket identifiers (intra-batch + cross-batch)
    r_t1 = list(pm06_ok); r_t1[0] = "tkt_demo_0999"
    r_t2 = list(pm06_ok); r_t2[0] = "TKT_DEMO_0999"
    r_t3 = list(pm06_ok); r_t3[0] = " tkt_demo_0001 "
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-002", dataset_id="PM06",
        record_key="tkt_demo_0999 / TKT_DEMO_0999 / tkt_demo_0001", field="ticket_id",
        defect_category="Case-insensitive duplicate ticket identifiers",
        filename="PM06_SYNTHETIC_DEF002_case_duplicate_tickets.csv",
        payload=rows_to_csv_bytes(pm06_headers, [r_t1, r_t2, r_t3]),
        expected_layer="COLLECTION_SCHEMA_VALIDATOR",
        expected_outcome="QUARANTINED_DUPLICATE_KEY (2 duplicate rows, 1 accepted)",
        expected_rule_code="CF08_CASE_FOLDED_PK_COLLISION",
    ))

    # 3. Orphan customer & warranty references in PM01
    r_oc = list(pm01_ok); r_oc[0] = "EQ_DEMO_BAD_003A"; r_oc[5] = "CUST_9999"
    r_ow = list(pm01_ok); r_ow[0] = "EQ_DEMO_BAD_003B"; r_ow[11] = "WPOL_DEMO_99"
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-003", dataset_id="PM01",
        record_key="EQ_DEMO_BAD_003A..B", field="customer_id,warranty_policy_id",
        defect_category="Orphan customer and warranty policy references",
        filename="PM01_SYNTHETIC_DEF003_orphan_customer_warranty.csv",
        payload=rows_to_csv_bytes(pm01_headers, [r_oc, r_ow]),
        expected_layer="COLLECTION_SCHEMA_VALIDATOR",
        expected_outcome="QUARANTINED_FK_ORPHAN (2 rows)",
        expected_rule_code="FK_ORPHAN",
    ))

    # 4. Orphan unit_id & customer_id in PM05
    r_au = list(pm05_ok); r_au[0] = "AMC_DEMO_BAD_004A"; r_au[1] = "EQ_DEMO_9999"
    r_ac = list(pm05_ok); r_ac[0] = "AMC_DEMO_BAD_004B"; r_ac[2] = "CUST_9999"
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-004", dataset_id="PM05",
        record_key="AMC_DEMO_BAD_004A..B", field="unit_id,customer_id",
        defect_category="Orphan equipment and customer references in PM05",
        filename="PM05_SYNTHETIC_DEF004_orphan_fks.csv",
        payload=rows_to_csv_bytes(pm05_headers, [r_au, r_ac]),
        expected_layer="COLLECTION_SCHEMA_VALIDATOR",
        expected_outcome="QUARANTINED_FK_ORPHAN (2 rows)",
        expected_rule_code="FK_ORPHAN",
    ))

    # 5. Orphan unit_id, amc_contract_id, parent_ticket_id, self-parent in PM06
    r_tu = list(pm06_ok); r_tu[0] = "TKT_DEMO_BAD_005A"; r_tu[1] = "EQ_DEMO_9999"
    r_ta = list(pm06_ok); r_ta[0] = "TKT_DEMO_BAD_005B"; r_ta[2] = "AMC_DEMO_9999"
    r_tp = list(pm06_ok); r_tp[0] = "TKT_DEMO_BAD_005C"; r_tp[3] = "TKT_DEMO_9999"
    r_ts = list(pm06_ok); r_ts[0] = "TKT_DEMO_BAD_005D"; r_ts[3] = "TKT_DEMO_BAD_005D"
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-005", dataset_id="PM06",
        record_key="TKT_DEMO_BAD_005A..D", field="unit_id,amc_contract_id,parent_ticket_id",
        defect_category="Orphan equipment/AMC/parent references and self-parent",
        filename="PM06_SYNTHETIC_DEF005_orphan_and_selfparent.csv",
        payload=rows_to_csv_bytes(pm06_headers, [r_tu, r_ta, r_tp, r_ts]),
        expected_layer="COLLECTION_SCHEMA_VALIDATOR",
        expected_outcome="QUARANTINED_FK_ORPHAN (4 rows)",
        expected_rule_code="FK_ORPHAN",
    ))

    # 6. Orphan ticket/engineer/SKU in PM11 & PM12
    r_11a = list(pm11_ok); r_11a[0] = 9001; r_11a[1] = "TKT_DEMO_9999"
    r_11b = list(pm11_ok); r_11b[0] = 9002; r_11b[2] = "ENG_9999"
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-006A", dataset_id="PM11",
        record_key="9001..9002", field="ticket_id,engineer_id",
        defect_category="Orphan ticket and engineer references in PM11",
        filename="PM11_SYNTHETIC_DEF006A_orphan_refs.csv",
        payload=rows_to_csv_bytes(pm11_headers, [r_11a, r_11b]),
        expected_layer="COLLECTION_SCHEMA_VALIDATOR",
        expected_outcome="QUARANTINED_FK_ORPHAN (2 rows)",
        expected_rule_code="FK_ORPHAN",
    ))

    r_12a = list(pm12_ok); r_12a[0] = 9001; r_12a[1] = "TKT_DEMO_9999"
    r_12b = list(pm12_ok); r_12b[0] = 9002; r_12b[2] = "SKU_DEMO_999"
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-006B", dataset_id="PM12",
        record_key="9001..9002", field="ticket_id,part_sku",
        defect_category="Orphan ticket and spare-part SKU references in PM12",
        filename="PM12_SYNTHETIC_DEF006B_orphan_refs.csv",
        payload=rows_to_csv_bytes(pm12_headers, [r_12a, r_12b]),
        expected_layer="COLLECTION_SCHEMA_VALIDATOR",
        expected_outcome="QUARANTINED_FK_ORPHAN (2 rows)",
        expected_rule_code="FK_ORPHAN",
    ))

    # 7. Missing mandatory fields (PM01 row-level + PM06 row-level + PM01 missing header)
    r_m1 = list(pm01_ok); r_m1[0] = ""
    r_m2 = list(pm01_ok); r_m2[0] = "EQ_DEMO_BAD_007B"; r_m2[1] = ""
    r_m3 = list(pm01_ok); r_m3[0] = "EQ_DEMO_BAD_007C"; r_m3[2] = ""
    r_m4 = list(pm01_ok); r_m4[0] = "EQ_DEMO_BAD_007D"; r_m4[5] = ""
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-007A", dataset_id="PM01",
        record_key="EQ_DEMO_BAD_007*", field="unit_id,model_type,product_family,customer_id",
        defect_category="Missing mandatory fields in PM01",
        filename="PM01_SYNTHETIC_DEF007A_missing_mandatory.csv",
        payload=rows_to_csv_bytes(pm01_headers, [r_m1, r_m2, r_m3, r_m4]),
        expected_layer="COLLECTION_SCHEMA_VALIDATOR",
        expected_outcome="QUARANTINED_MISSING_MANDATORY (4 rows)",
        expected_rule_code="MISSING_MANDATORY_FIELD",
    ))

    r_mt1 = list(pm06_ok); r_mt1[0] = ""
    r_mt2 = list(pm06_ok); r_mt2[0] = "TKT_DEMO_BAD_007B"; r_mt2[1] = ""
    r_mt3 = list(pm06_ok); r_mt3[0] = "TKT_DEMO_BAD_007C"; r_mt3[4] = ""
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-007B", dataset_id="PM06",
        record_key="TKT_DEMO_BAD_007*", field="ticket_id,unit_id,reported_at",
        defect_category="Missing mandatory fields in PM06",
        filename="PM06_SYNTHETIC_DEF007B_missing_mandatory.csv",
        payload=rows_to_csv_bytes(pm06_headers, [r_mt1, r_mt2, r_mt3]),
        expected_layer="COLLECTION_SCHEMA_VALIDATOR",
        expected_outcome="QUARANTINED_MISSING_MANDATORY (3 rows)",
        expected_rule_code="MISSING_MANDATORY_FIELD",
    ))

    # 8. Invalid dates and chronological inconsistencies
    r_dt1 = list(pm01_ok); r_dt1[0] = "EQ_DEMO_BAD_008A"; r_dt1[13] = "32/13/2026"
    r_dt2 = list(pm01_ok); r_dt2[0] = "EQ_DEMO_BAD_008B"; r_dt2[13] = "2025-06-15"; r_dt2[14] = "2025-05-01"
    r_dt3 = list(pm01_ok); r_dt3[0] = "EQ_DEMO_BAD_008C"; r_dt3[14] = "2025-06-15"; r_dt3[15] = "2025-06-01"
    r_dt4 = list(pm01_ok); r_dt4[0] = "EQ_DEMO_BAD_008D"; r_dt4[16] = "2025-06-15"; r_dt4[17] = "2025-01-01"
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-008A", dataset_id="PM01",
        record_key="EQ_DEMO_BAD_008A..D", field="dispatch_date,install_date,sat_date,warranty_end_date",
        defect_category="Invalid dates and chronological inconsistencies in PM01",
        filename="PM01_SYNTHETIC_DEF008A_invalid_dates.csv",
        payload=rows_to_csv_bytes(pm01_headers, [r_dt1, r_dt2, r_dt3, r_dt4]),
        expected_layer="COLLECTION_SCHEMA_VALIDATOR",
        expected_outcome="QUARANTINED_DATE_CHECK (4 rows)",
        expected_rule_code="DATE_CHRONOLOGY_ERROR",
    ))

    r_dt5 = list(pm05_ok); r_dt5[0] = "AMC_DEMO_BAD_008E"; r_dt5[4] = "2026-10-01"; r_dt5[5] = "2026-01-01"
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-008B", dataset_id="PM05",
        record_key="AMC_DEMO_BAD_008E", field="start_date,end_date",
        defect_category="Inverted AMC start/end dates",
        filename="PM05_SYNTHETIC_DEF008B_inverted_dates.csv",
        payload=rows_to_csv_bytes(pm05_headers, [r_dt5]),
        expected_layer="COLLECTION_SCHEMA_VALIDATOR",
        expected_outcome="QUARANTINED_DATE_CHECK (1 row)",
        expected_rule_code="DATE_CHRONOLOGY_ERROR",
    ))

    r_dt6 = list(pm06_ok); r_dt6[0] = "TKT_DEMO_BAD_008F"; r_dt6[5] = "2025-01-01T00:00:00+05:30"
    r_dt7 = list(pm06_ok); r_dt7[0] = "TKT_DEMO_BAD_008G"; r_dt7[6] = "2025-01-01T00:00:00+05:30"
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-008C", dataset_id="PM06",
        record_key="TKT_DEMO_BAD_008F..G", field="first_response_at,resolved_at",
        defect_category="Inverted ticket timestamps",
        filename="PM06_SYNTHETIC_DEF008C_inverted_timestamps.csv",
        payload=rows_to_csv_bytes(pm06_headers, [r_dt6, r_dt7]),
        expected_layer="COLLECTION_SCHEMA_VALIDATOR",
        expected_outcome="QUARANTINED_DATE_CHECK (2 rows)",
        expected_rule_code="DATE_CHRONOLOGY_ERROR",
    ))

    r_dt8 = list(pm11_ok); r_dt8[0] = 9003; r_dt8[5] = "2025-01-01T00:00:00+05:30"
    r_dt9 = list(pm11_ok); r_dt9[0] = 9004; r_dt9[6] = "2025-01-01T00:00:00+05:30"
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-008D", dataset_id="PM11",
        record_key="9003..9004", field="site_arrival_at,site_departure_at",
        defect_category="Inverted assignment site arrival/departure timestamps",
        filename="PM11_SYNTHETIC_DEF008D_inverted_timestamps.csv",
        payload=rows_to_csv_bytes(pm11_headers, [r_dt8, r_dt9]),
        expected_layer="COLLECTION_SCHEMA_VALIDATOR",
        expected_outcome="QUARANTINED_DATE_CHECK (2 rows)",
        expected_rule_code="DATE_CHRONOLOGY_ERROR",
    ))

    # 9. Invalid costs, numerics & categorical values
    r_n1 = list(pm01_ok); r_n1[0] = "EQ_DEMO_BAD_009A"; r_n1[3] = -500
    r_n2 = list(pm01_ok); r_n2[0] = "EQ_DEMO_BAD_009B"; r_n2[12] = 1980
    r_c1 = list(pm01_ok); r_c1[0] = "EQ_DEMO_BAD_009C"; r_c1[6] = "Semiconductor_Unmapped"
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-009A", dataset_id="PM01",
        record_key="EQ_DEMO_BAD_009A..C", field="chamber_capacity_liters,manufacturing_year,client_segment",
        defect_category="Invalid numeric bounds and unmapped category in PM01",
        filename="PM01_SYNTHETIC_DEF009A_bad_numerics_and_category.csv",
        payload=rows_to_csv_bytes(pm01_headers, [r_n1, r_n2, r_c1]),
        expected_layer="COLLECTION_SCHEMA_VALIDATOR",
        expected_outcome="QUARANTINED_NUMERIC_AND_CATEGORY (2 quarantined, 1 unmapped category)",
        expected_rule_code="INVALID_NUMERIC_OR_CATEGORY",
    ))

    r_f1 = list(pm05_ok); r_f1[0] = "AMC_DEMO_BAD_009D"; r_f1[6] = "-12000.00"
    r_f2 = list(pm05_ok); r_f2[0] = "AMC_DEMO_BAD_009E"; r_f2[7] = -3
    r_f3 = list(pm05_ok); r_f3[0] = "AMC_DEMO_BAD_009F"; r_f3[3] = "Gold_Tier_Unmapped"
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-009B", dataset_id="PM05",
        record_key="AMC_DEMO_BAD_009D..F", field="annual_fee_inr,entitled_pm_visits,contract_type",
        defect_category="Negative AMC fee/visits and unmapped contract_type",
        filename="PM05_SYNTHETIC_DEF009B_bad_costs_and_category.csv",
        payload=rows_to_csv_bytes(pm05_headers, [r_f1, r_f2, r_f3]),
        expected_layer="COLLECTION_SCHEMA_VALIDATOR",
        expected_outcome="QUARANTINED_NUMERIC_AND_CATEGORY (2 quarantined, 1 unmapped category)",
        expected_rule_code="INVALID_NUMERIC_OR_CATEGORY",
    ))

    r_k1 = list(pm06_ok); r_k1[0] = "TKT_DEMO_BAD_009G"; r_k1[15] = "-250.00"
    r_k2 = list(pm06_ok); r_k2[0] = "TKT_DEMO_BAD_009H"; r_k2[16] = "BAD_COST"
    r_k3 = list(pm06_ok); r_k3[0] = "TKT_DEMO_BAD_009I"; r_k3[12] = "-8.00"
    r_k4 = list(pm06_ok); r_k4[0] = "TKT_DEMO_BAD_009J"; r_k4[7] = "Audit_Call_Unmapped"; r_k4[8] = "Chiller_Unmapped"
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-009C", dataset_id="PM06",
        record_key="TKT_DEMO_BAD_009G..J", field="travel_cost_inr,labour_cost_inr,downtime_hours,ticket_type,failure_mode",
        defect_category="Invalid ticket costs, negative downtime, and unmapped ticket categories",
        filename="PM06_SYNTHETIC_DEF009C_bad_costs_and_category.csv",
        payload=rows_to_csv_bytes(pm06_headers, [r_k1, r_k2, r_k3, r_k4]),
        expected_layer="COLLECTION_SCHEMA_VALIDATOR",
        expected_outcome="QUARANTINED_NUMERIC_AND_CATEGORY (3 quarantined, 1 unmapped category)",
        expected_rule_code="INVALID_NUMERIC_OR_CATEGORY",
    ))

    r_p1 = list(pm12_ok); r_p1[0] = 9005; r_p1[3] = "0"
    r_p2 = list(pm12_ok); r_p2[0] = 9006; r_p2[4] = "-100.00"
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-009D", dataset_id="PM12",
        record_key="9005..9006", field="quantity,unit_cost_inr",
        defect_category="Non-positive quantity and negative spare-part unit cost",
        filename="PM12_SYNTHETIC_DEF009D_bad_costs_qty.csv",
        payload=rows_to_csv_bytes(pm12_headers, [r_p1, r_p2]),
        expected_layer="COLLECTION_SCHEMA_VALIDATOR",
        expected_outcome="QUARANTINED_NUMERIC_AND_CATEGORY (2 rows)",
        expected_rule_code="INVALID_NUMERIC_OR_CATEGORY",
    ))

    # 10. Overlapping AMC contracts (VR-AMC-04 detection)
    r_ov1 = list(pm05_ok); r_ov1[0] = "AMC_DEMO_OVR_01"; r_ov1[1] = "EQ_DEMO_0010"; r_ov1[2] = "CUST_0010"
    r_ov1[4] = "2026-06-01"; r_ov1[5] = "2027-05-31"; r_ov1[8] = "Active"
    r_ov2 = list(pm05_ok); r_ov2[0] = "AMC_DEMO_OVR_02"; r_ov2[1] = "EQ_DEMO_0010"; r_ov2[2] = "CUST_0010"
    r_ov2[4] = "2026-09-01"; r_ov2[5] = "2027-08-31"; r_ov2[8] = "Active"
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-010", dataset_id="PM05",
        record_key="AMC_DEMO_OVR_01..02", field="unit_id,start_date,end_date",
        defect_category="Overlapping active AMC contracts on EQ_DEMO_0010",
        filename="PM05_SYNTHETIC_DEF010_overlapping_amc.csv",
        payload=rows_to_csv_bytes(pm05_headers, [r_ov1, r_ov2]),
        expected_layer="COLLECTION_SCHEMA_VALIDATOR",
        expected_outcome="WARNING_AMC_OVERLAP_DETECTED (1 unit overlap)",
        expected_rule_code="VR-AMC-04",
    ))

    # 11. Gatekeeper PII rejection under INDEPENDENT_DEMO (with valid synthetic manifest)
    r_pii = list(pm06_ok); r_pii[0] = "TKT_DEMO_PII_011"
    r_pii[19] = "SYNTHETIC TEST LEAK: email demo.leak@example.invalid phone +91-9000000099 PAN ABCDE1234F"
    pii_bytes = rows_to_csv_bytes(pm06_headers, [r_pii])
    pii_sha8 = sha256_bytes(pii_bytes)[:8]
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-011", dataset_id="PM06",
        record_key="TKT_DEMO_PII_011", field="resolution_summary",
        defect_category="Embedded synthetic email, mobile, and PAN PII",
        filename=f"PM06_{BATCH_PREFIX}_911_{pii_sha8}.csv",
        payload=pii_bytes,
        expected_layer="GATEKEEPER_PII",
        expected_outcome="FAIL_PII_REJECTED",
        expected_rule_code="ANON-04",
        batch_id=f"{BATCH_PREFIX}_911",
    ))

    # 12. Gatekeeper Non-APE entity contamination (ANON-05)
    r_ent = list(pm01_ok); r_ent[0] = "EQ_DEMO_ENT_012"; r_ent[19] = "APT"; r_ent[7] = "Adyukta Foods West"
    ent_bytes = rows_to_csv_bytes(pm01_headers, [r_ent])
    ent_sha8 = sha256_bytes(ent_bytes)[:8]
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-012", dataset_id="PM01",
        record_key="EQ_DEMO_ENT_012", field="target_entity_code,region",
        defect_category="Non-APE entity contamination (APT / Adyukta Foods)",
        filename=f"PM01_{BATCH_PREFIX}_912_{ent_sha8}.csv",
        payload=ent_bytes,
        expected_layer="GATEKEEPER_PII",
        expected_outcome="FAIL_PII_REJECTED",
        expected_rule_code="ANON-05",
        batch_id=f"{BATCH_PREFIX}_912",
    ))

    # 13. Non-SYNTHETIC real-style payload + STAGE_3B_AUTHORIZED attempted in INDEPENDENT_DEMO
    r_real = list(pm01_ok); r_real[0] = "EQ_APE_PROD_013"; r_real[20] = "PROD"; r_real[21] = "PRODUCTION"
    real_bytes = rows_to_csv_bytes(pm01_headers, [r_real])
    real_sha8 = sha256_bytes(real_bytes)[:8]
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-013", dataset_id="PM01",
        record_key="EQ_APE_PROD_013", field="data_classification,synthetic_label",
        defect_category="Real-style non-SYNTHETIC payload rejected by INDEPENDENT_DEMO guard",
        filename=f"PM01_{BATCH_PREFIX}_913_{real_sha8}.csv",
        payload=real_bytes,
        expected_layer="GATEKEEPER_RECEIPT",
        expected_outcome="REJECTED_CONTRACT_OR_RECEIPT",
        expected_rule_code="DEMO_CLASSIFICATION_AND_PAYLOAD_GUARD",
        batch_id=f"{BATCH_PREFIX}_913",
        manifest_overrides={
            "data_classification": "STAGE_3B_AUTHORIZED",
            "synthetic_label": "REAL",
            "mc06_release_ref": "MC06-REL-FAKE-013",
            "source_system_tag": "APE_ERP_PROD",
        },
    ))

    # 14. Tampered SHA-256 manifest in INDEPENDENT_DEMO
    r_tam = list(pm01_ok); r_tam[0] = "EQ_DEMO_TAM_014"
    tam_bytes = rows_to_csv_bytes(pm01_headers, [r_tam])
    tam_sha8 = sha256_bytes(tam_bytes)[:8]
    defects.append(_write_adv_case(
        adv_dir=adv_dir, demo_root=demo_root, defect_id="DEMO-DEF-014", dataset_id="PM01",
        record_key="MANIFEST", field="sha256_checksum",
        defect_category="Tampered SHA-256 checksum in INDEPENDENT_DEMO manifest",
        filename=f"PM01_{BATCH_PREFIX}_914_{tam_sha8}.csv",
        payload=tam_bytes,
        expected_layer="GATEKEEPER_RECEIPT",
        expected_outcome="REJECTED_CONTRACT_OR_RECEIPT",
        expected_rule_code="SHA256_MISMATCH",
        batch_id=f"{BATCH_PREFIX}_914",
        manifest_overrides={"sha256_checksum": "0" * 64},
    ))

    return defects


def generate_demo_collection(demo_root: Path = DEMO_ROOT) -> Dict[str, Any]:
    """Generates the complete deterministic synthetic & adversarial demo data collection."""
    rng = random.Random(SEED)
    source_dir = demo_root / "01_Synthetic_Source_Datasets"
    adv_dir = demo_root / "02_Adversarial_Datasets"
    manifest_dir = demo_root / "03_Manifests"
    registry_dir = demo_root / "04_Demo_Registry"

    # Remove stale hash-named bundle artifacts before regenerating deterministically
    for old_dir in (source_dir, adv_dir, manifest_dir):
        if old_dir.exists():
            for old_f in old_dir.rglob("*"):
                if old_f.is_file():
                    old_f.unlink()

    pm04_rows, _pm04_h, pm04_entries = _generate_pm04(
        source_dir=source_dir, manifest_dir=manifest_dir, demo_root=demo_root
    )
    pm01_rows, pm01_headers, unit_meta, cust_rows, _cust_h, pm01_entries = _generate_pm01(
        rng=rng, pm04_rows=pm04_rows, source_dir=source_dir, manifest_dir=manifest_dir, demo_root=demo_root
    )
    pm05_rows, pm05_headers, amc_by_unit, pm05_entries = _generate_pm05(
        rng=rng, unit_meta=unit_meta, source_dir=source_dir, manifest_dir=manifest_dir, demo_root=demo_root
    )
    pm06_rows, pm06_headers, pm06_entries = _generate_pm06(
        rng=rng, amc_by_unit=amc_by_unit, source_dir=source_dir, manifest_dir=manifest_dir, demo_root=demo_root
    )
    pm11_rows, pm11_headers, eng_rows, _eng_h, pm11_entries = _generate_pm11(
        rng=rng, pm06_rows=pm06_rows, source_dir=source_dir, manifest_dir=manifest_dir, demo_root=demo_root
    )
    pm12_rows, pm12_headers, parts_master_rows, _pm12m_h, pm12_entries = _generate_pm12(
        rng=rng, pm06_rows=pm06_rows, source_dir=source_dir, manifest_dir=manifest_dir, demo_root=demo_root
    )

    all_entries = pm04_entries + pm01_entries + pm05_entries + pm06_entries + pm11_entries + pm12_entries

    defects = _generate_adversarial_datasets(
        adv_dir=adv_dir,
        demo_root=demo_root,
        pm01_headers=pm01_headers,
        pm01_ok=pm01_rows[0],
        pm05_headers=pm05_headers,
        pm05_ok=pm05_rows[0],
        pm06_headers=pm06_headers,
        pm06_ok=pm06_rows[0],
        pm11_headers=pm11_headers,
        pm11_ok=pm11_rows[0],
        pm12_headers=pm12_headers,
        pm12_ok=pm12_rows[0],
    )

    # Write Adversarial Defect Register CSV & JSON
    adv_cols = [
        "defect_id", "dataset_id", "record_key", "field", "defect_category",
        "expected_layer", "expected_outcome", "expected_rule_code",
        "file_relpath", "manifest_relpath", "sha256",
    ]
    adv_csv_buf = io.StringIO(newline="")
    adv_writer = csv.DictWriter(adv_csv_buf, fieldnames=adv_cols, lineterminator="\n")
    adv_writer.writeheader()
    adv_writer.writerows(defects)
    (adv_dir / "Adversarial_Defect_Register.csv").write_text(adv_csv_buf.getvalue(), encoding="utf-8")
    (adv_dir / "Adversarial_Defect_Register.json").write_text(
        json.dumps({"generated_at_utc": GENERATED_AT_UTC, "defects": defects}, indent=2) + "\n",
        encoding="utf-8",
    )

    # Write Dedicated Independent Demo Authorization Registry
    registry_dir.mkdir(parents=True, exist_ok=True)
    authorized_batches = sorted({e["batch_id"] for e in all_entries})
    demo_registry = {
        "registry_mode": "INDEPENDENT_DEMO",
        "registry_version": "1.0",
        "generated_at_utc": GENERATED_AT_UTC,
        "real_company_data_permitted": False,
        "real_mc01_to_mc06_status": "PENDING",
        "real_scr_authorization_enabled": False,
        "governance_note": (
            "Authorizes SYNTHETIC demo datasets ONLY under INDEPENDENT_DEMO mode. "
            "Real APE extracts and real MC-01..MC-06 / SCR approvals remain strictly PENDING."
        ),
        "demo_authorizations": [
            {
                "demo_auth_ref": DEMO_AUTH_REF,
                "status": "DEMO_APPROVED",
                "synthetic_only": True,
                "real_company_data_permitted": False,
                "target_entity_code": "APE",
                "allowed_datasets": ["PM01", "PM04", "PM05", "PM06", "PM11", "PM12"],
                "demo_optional_datasets_enabled": True,
                "isolated_from_real_scr": True,
                "allowed_batches": authorized_batches + [f"{BATCH_PREFIX}_911", f"{BATCH_PREFIX}_912"],
                "issued_at_utc": GENERATED_AT_UTC,
            }
        ],
    }
    (registry_dir / "independent_demo_registry.json").write_text(
        json.dumps(demo_registry, indent=2) + "\n", encoding="utf-8"
    )

    # Write Consolidated SHA-256 Manifests (all files under 01_Synthetic_Source_Datasets & 02_Adversarial_Datasets)
    manifest_rows: List[Dict[str, Any]] = []
    for scan_dir in (source_dir, adv_dir):
        for fpath in sorted(scan_dir.rglob("*")):
            if not fpath.is_file():
                continue
            rel = fpath.relative_to(demo_root).as_posix()
            raw = fpath.read_bytes()
            ds_tag = rel.split("/")[1] if rel.startswith("01_Synthetic_Source_Datasets/") else "ADVERSARIAL"
            manifest_rows.append({
                "relative_path": rel,
                "dataset_scope": ds_tag,
                "synthetic_label": "SYNTHETIC",
                "schema_version": SCHEMA_VERSION,
                "generated_at_utc": GENERATED_AT_UTC,
                "size_bytes": len(raw),
                "sha256": sha256_bytes(raw),
            })

    sha_csv_buf = io.StringIO(newline="")
    sha_writer = csv.DictWriter(
        sha_csv_buf,
        fieldnames=["relative_path", "dataset_scope", "synthetic_label", "schema_version", "generated_at_utc", "size_bytes", "sha256"],
        lineterminator="\n",
    )
    sha_writer.writeheader()
    sha_writer.writerows(manifest_rows)
    (manifest_dir / "SHA256_Manifest.csv").write_text(sha_csv_buf.getvalue(), encoding="utf-8")
    (manifest_dir / "SHA256_Manifest.json").write_text(
        json.dumps({"generated_at_utc": GENERATED_AT_UTC, "random_seed": SEED, "files": manifest_rows}, indent=2) + "\n",
        encoding="utf-8",
    )

    # Write Collection Summary JSON (consumed by verifier and workbench API)
    summary = {
        "classification": "SYNTHETIC_INDEPENDENT_DEMO",
        "synthetic_label": "SYNTHETIC",
        "governance_mode": "INDEPENDENT_DEMO",
        "real_company_data_used": False,
        "real_mc01_to_mc06_status": "PENDING",
        "real_scr_status": "DISABLED_PM11_PM12_DEMO_ISOLATED",
        "schema_version": SCHEMA_VERSION,
        "random_seed": SEED,
        "generated_at_utc": GENERATED_AT_UTC,
        "demo_auth_ref": DEMO_AUTH_REF,
        "datasets": [
            {
                "dataset_id": "PM01",
                "name": "Equipment Master & Customers Reference",
                "tier": "Core Track 1 Demo",
                "status": "READY_SYNTHETIC",
                "synthetic_label": "SYNTHETIC",
                "record_counts": {
                    "equipment_master": len(pm01_rows),
                    "customers_reference": len(cust_rows),
                    "equipment_families": 4,
                    "null_install_date_rows": sum(1 for r in pm01_rows if r[14] == ""),
                },
                "formats": ["CSV", "XLSX"],
                "schema_version": SCHEMA_VERSION,
                "generated_at_utc": GENERATED_AT_UTC,
            },
            {
                "dataset_id": "PM04",
                "name": "Fictional Warranty Policies (12/18/24 Months)",
                "tier": "Core Track 1 Demo",
                "status": "READY_SYNTHETIC",
                "synthetic_label": "SYNTHETIC",
                "record_counts": {
                    "policy_documents": 6,
                    "extracted_policy_records": len(pm04_rows),
                    "month_variations": [12, 18, 24],
                },
                "formats": ["TXT", "PDF", "CSV", "XLSX"],
                "schema_version": SCHEMA_VERSION,
                "generated_at_utc": GENERATED_AT_UTC,
            },
            {
                "dataset_id": "PM05",
                "name": "AMC Contracts Register",
                "tier": "Core Track 1 Demo",
                "status": "READY_SYNTHETIC",
                "synthetic_label": "SYNTHETIC",
                "record_counts": {
                    "amc_contracts": len(pm05_rows),
                    "active_or_renewed": sum(1 for r in pm05_rows if r[8] in ("Active", "Renewed")),
                    "upcoming_pending": sum(1 for r in pm05_rows if r[8] == "Pending"),
                    "expired": sum(1 for r in pm05_rows if r[8] == "Expired"),
                    "cancelled": sum(1 for r in pm05_rows if r[8] == "Cancelled"),
                    "intentional_overlap_units": 2,
                },
                "formats": ["CSV", "XLSX"],
                "schema_version": SCHEMA_VERSION,
                "generated_at_utc": GENERATED_AT_UTC,
            },
            {
                "dataset_id": "PM06",
                "name": "Service Tickets & Breakdown Log",
                "tier": "Core Track 1 Demo",
                "status": "READY_SYNTHETIC",
                "synthetic_label": "SYNTHETIC",
                "record_counts": {
                    "service_tickets": len(pm06_rows),
                    "breakdown": sum(1 for r in pm06_rows if r[7] == "Breakdown"),
                    "preventive_maintenance": sum(1 for r in pm06_rows if r[7] == "Preventive_Maintenance"),
                    "warranty": sum(1 for r in pm06_rows if r[7] == "Warranty"),
                    "installation_commissioning": sum(1 for r in pm06_rows if r[7] == "Installation"),
                    "open_tickets": sum(1 for r in pm06_rows if r[10] == "Open"),
                },
                "formats": ["CSV", "XLSX"],
                "schema_version": SCHEMA_VERSION,
                "generated_at_utc": GENERATED_AT_UTC,
            },
            {
                "dataset_id": "PM11",
                "name": "Engineer Assignments & Visits (Optional Demo-Isolated)",
                "tier": "Optional Tier 2 (Demo Only)",
                "status": "READY_SYNTHETIC_DEMO_ISOLATED",
                "synthetic_label": "SYNTHETIC",
                "record_counts": {
                    "service_assignments": len(pm11_rows),
                    "engineer_reference": len(eng_rows),
                },
                "formats": ["CSV", "XLSX"],
                "schema_version": SCHEMA_VERSION,
                "generated_at_utc": GENERATED_AT_UTC,
            },
            {
                "dataset_id": "PM12",
                "name": "Spare Parts Consumption & Master (Optional Demo-Isolated)",
                "tier": "Optional Tier 2 (Demo Only)",
                "status": "READY_SYNTHETIC_DEMO_ISOLATED",
                "synthetic_label": "SYNTHETIC",
                "record_counts": {
                    "spare_parts_usage": len(pm12_rows),
                    "spare_parts_master": len(parts_master_rows),
                },
                "formats": ["CSV", "XLSX"],
                "schema_version": SCHEMA_VERSION,
                "generated_at_utc": GENERATED_AT_UTC,
            },
        ],
        "dataset_bundles": all_entries,
        "adversarial_defect_count": len(defects),
        "manifest_file_count": len(manifest_rows),
    }
    (manifest_dir / "Collection_Summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    res = generate_demo_collection()
    print(
        f"Generated {len(res['dataset_bundles'])} clean dataset bundles, "
        f"{res['adversarial_defect_count']} adversarial cases, and {res['manifest_file_count']} SHA-256 manifest entries."
    )
