"""Reproducible Workstream A Synthetic Stage 3B Dataset & Defect Generator.

Classification: WORKSTREAM A - SYNTHETIC STAGE 3B DRY RUN
Seed: 20261205 (fixed deterministic PRNG)
Isolation: Writes strictly inside D:\\AureoleBI\\AureoleBI_Synthetic_Stage3B_DryRun\\.
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import json
import random
import zipfile
import zlib
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

import openpyxl

ROOT = Path(r"D:\AureoleBI\AureoleBI_Synthetic_Stage3B_DryRun")
CONFIG_PATH = ROOT / "05_Expected_Results" / "Stage3B_Synthetic_Config.json"


def sha256_bytes(data: bytes) -> str:
    """Returns lowercase hex SHA-256 digest."""
    return hashlib.sha256(data).hexdigest().lower()


def build_pdf_bytes(lines: Sequence[str], *, encrypted: bool = False, lzw_filter: bool = False, empty_text: bool = False) -> bytes:
    """Builds a minimal pure-Python valid %PDF-1.4 payload compatible with Slice 3 FlateDecode parser."""
    if empty_text:
        return b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages /Kids [] /Count 0 >>\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF\n"
    if lzw_filter:
        return (
            b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
            b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
            b"3 0 obj\n<< /Type /Page /Parent 2 0 R /Contents 4 0 R >>\nendobj\n"
            b"4 0 obj\n<< /Filter /LZWDecode /Length 12 >>\nstream\nFAKE_LZW_DAT\nendstream\nendobj\n"
            b"trailer\n<< /Root 1 0 R >>\n%%EOF\n"
        )
    content_ops = []
    y = 740
    for line in lines:
        esc = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        content_ops.append(f"BT /F1 10 Tf 50 {y} Td ({esc}) Tj ET")
        y -= 16
    stream_raw = "\n".join(content_ops).encode("latin-1", errors="replace")
    comp = zlib.compress(stream_raw)
    enc_tag = b"/Encrypt 9 0 R " if encrypted else b""
    return (
        b"%PDF-1.4\n"
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /Contents 4 0 R >>\nendobj\n"
        b"4 0 obj\n<< /Filter /FlateDecode /Length "
        + str(len(comp)).encode("ascii")
        + b" >>\nstream\n"
        + comp
        + b"\nendstream\nendobj\n"
        + b"trailer\n<< "
        + enc_tag
        + b"/Root 1 0 R >>\n%%EOF\n"
    )


def build_pdf_hex_email_bytes(email_text: str) -> bytes:
    """Builds a PDF containing a hex-encoded synthetic email token for DEF-032."""
    hex_str = email_text.encode("utf-8").hex().upper()
    stream_raw = f"BT /F1 10 Tf 50 740 Td <{hex_str}> Tj ET".encode("ascii")
    comp = zlib.compress(stream_raw)
    return (
        b"%PDF-1.4\n"
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /Contents 4 0 R >>\nendobj\n"
        b"4 0 obj\n<< /Filter /FlateDecode /Length "
        + str(len(comp)).encode("ascii")
        + b" >>\nstream\n"
        + comp
        + b"\nendstream\nendobj\n"
        b"trailer\n<< /Root 1 0 R >>\n%%EOF\n"
    )


def rows_to_csv_bytes(headers: Sequence[str], rows: Sequence[Sequence[Any]], *, bom: bool = False) -> bytes:
    """Serializes tabular data deterministically into UTF-8 CSV bytes."""
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(headers)
    for r in rows:
        writer.writerow(["" if v is None else v for v in r])
    encoding = "utf-8-sig" if bom else "utf-8"
    return buf.getvalue().encode(encoding)


def rows_to_xlsx_bytes(headers: Sequence[str], rows: Sequence[Sequence[Any]], sheet_name: str = "Data") -> bytes:
    """Serializes tabular data deterministically into clean macro-free OOXML XLSX bytes."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet_name
    ws.append(list(headers))
    for r in rows:
        ws.append([None if v == "" else v for v in r])
    bio = io.BytesIO()
    wb.save(bio)
    wb.close()
    return bio.getvalue()


def write_bundle_pair(
    source_path: Path,
    valid_path: Path,
    batch_id: str,
    dataset_id: str,
    ext: str,
    payload: bytes,
    source_system_tag: str,
    mc06_ref: str,
    notes: str = "",
) -> Dict[str, Any]:
    """Writes identical bytes to source & valid dirs plus canonical manifest pair."""
    source_path.parent.mkdir(parents=True, exist_ok=True)
    valid_path.parent.mkdir(parents=True, exist_ok=True)
    source_path.write_bytes(payload)
    valid_path.write_bytes(payload)

    sha = sha256_bytes(payload)
    canonical_name = f"{dataset_id}_{batch_id}_{sha[:8]}.{ext}"
    canonical_file = valid_path.parent / canonical_name
    canonical_file.write_bytes(payload)

    manifest = {
        "batch_id": batch_id,
        "dataset_id": dataset_id,
        "file_format": ext.upper(),
        "original_filename": canonical_name,
        "file_relpath": f"02_Valid_Datasets/{canonical_name}",
        "raw_storage_relpath": f"data/raw/{batch_id}/{canonical_name}",
        "sha256_checksum": sha,
        "file_size_bytes": len(payload),
        "target_entity_code": "APE",
        "source_system_tag": source_system_tag,
        "mc06_release_ref": mc06_ref,
        "received_date": "2026-12-05",
        "data_classification": "SYNTHETIC_FIXTURE",
        "workstream_classification": "WORKSTREAM A - SYNTHETIC STAGE 3B DRY RUN",
        "notes": notes,
    }
    manifest_path = valid_path.parent / f"{dataset_id}_{batch_id}_SYNTHETIC_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    return {
        "dataset_id": dataset_id,
        "batch_id": batch_id,
        "source_file": str(source_path.relative_to(ROOT)).replace("\\", "/"),
        "valid_file": str(valid_path.relative_to(ROOT)).replace("\\", "/"),
        "canonical_file": str(canonical_file.relative_to(ROOT)).replace("\\", "/"),
        "manifest_file": str(manifest_path.relative_to(ROOT)).replace("\\", "/"),
        "sha256": sha,
        "size_bytes": len(payload),
    }


def generate_source_to_field_matrix_csv() -> None:
    """Exports exact Source-to-Field Matrix CSV aligned to Phase 2 & DDL v2.0."""
    out_csv = ROOT / "05_Expected_Results" / "Source_to_Field_Matrix.csv"
    rows = [
        # PM01
        ("PM01", "unit_id", "MAP-046", "ape_service.equipment_master.unit_id", "VARCHAR(30)", "NO", "PK", "TRIM(UPPER(unit_id)); VR-EQP-01 dup check; chk_equip_text_nonblank", "Exact DDL/Spec match (case dup normalized in staging: CF-08)"),
        ("PM01", "model_type", "MAP-047", "ape_service.equipment_master.model_type", "VARCHAR(60)", "NO", "ATTR", "TRIM(model_type); chk_equip_text_nonblank", "Aligned"),
        ("PM01", "product_family", "MAP-048", "ape_service.equipment_master.product_family", "VARCHAR(40)", "NO", "ATTR", "TRIM(product_family); chk_equip_text_nonblank", "Aligned"),
        ("PM01", "chamber_capacity_liters", "MAP-049", "ape_service.equipment_master.chamber_capacity_liters", "INTEGER", "YES", "ATTR", "Positive integer or NULL; chk_capacity_positive", "Aligned"),
        ("PM01", "control_type", "MAP-050", "ape_service.equipment_master.control_type", "VARCHAR(30)", "NO", "ATTR", "Blank -> Unknown; chk_equip_text_nonblank", "Aligned"),
        ("PM01", "customer_id", "MAP-026/051", "ape_service.customer_reference.customer_id;equipment_master.customer_id", "VARCHAR(20)", "NO", "PK/FK", "^CUST_[A-Za-z0-9_-]+$; ANON-01 mandatory", "CF-01: Spec prose VARCHAR(30) overridden by DDL VARCHAR(20)"),
        ("PM01", "client_segment", "MAP-027", "ape_service.customer_reference.client_segment", "VARCHAR(40)", "NO", "FK", "ref_client_segments; unmapped -> UNCLASSIFIED + WARNING", "Aligned"),
        ("PM01", "region", "MAP-028", "ape_service.customer_reference.region", "VARCHAR(50)", "NO", "ATTR", "Coarse geo only (no PIN/phone); blank -> Unknown", "CF-02: Spec VARCHAR(40) vs DDL VARCHAR(50)"),
        ("PM01", "state_or_country", "MAP-029", "ape_service.customer_reference.state_or_country", "VARCHAR(60)", "NO", "ATTR", "Coarse geo only; ANON-02 PIN/phone scan", "Aligned"),
        ("PM01", "warranty_policy_id", "MAP-052", "ape_service.equipment_master.warranty_policy_id", "VARCHAR(20)", "YES", "FK", "FK -> warranty_reference", "CF-03: Spec VARCHAR(30) vs DDL VARCHAR(20)"),
        ("PM01", "manufacturing_year", "MAP-053", "ape_service.equipment_master.manufacturing_year", "SMALLINT", "YES", "ATTR", "1995..2035; chk_mfg_year", "Aligned"),
        ("PM01", "dispatch_date", "MAP-054", "ape_service.equipment_master.dispatch_date", "DATE", "YES", "ATTR", "ISO YYYY-MM-DD", "Aligned"),
        ("PM01", "install_date", "MAP-055", "ape_service.equipment_master.install_date", "DATE", "YES", "ATTR", "Nullable (DEC-009); >= dispatch_date", "Aligned (DEC-009)"),
        ("PM01", "sat_date", "MAP-056", "ape_service.equipment_master.sat_date", "DATE", "YES", "ATTR", ">= install_date; chk_sat_after_install", "Aligned"),
        ("PM01", "warranty_start_date", "MAP-057", "ape_service.equipment_master.warranty_start_date", "DATE", "YES", "ATTR", "Paired with warranty_end_date", "Aligned"),
        ("PM01", "warranty_end_date", "MAP-058", "ape_service.equipment_master.warranty_end_date", "DATE", "YES", "ATTR", ">= warranty_start_date; chk_warranty_dates", "Aligned"),
        ("PM01", "lifecycle_status", "MAP-059", "ape_service.equipment_master.lifecycle_status", "VARCHAR(30)", "NO", "ATTR", "Blank -> Unknown; chk_equip_text_nonblank", "Aligned"),
        # PM04
        ("PM04", "warranty_policy_id", "MAP-034", "ape_service.warranty_reference.warranty_policy_id", "VARCHAR(20)", "NO", "PK", "Extracted from documentary policy", "CF-03 / CF-06"),
        ("PM04", "model_type", "MAP-035", "ape_service.warranty_reference.model_type", "VARCHAR(60)", "NO", "ATTR", "chk_war_model_nonblank", "CF-06 Documentary extraction"),
        ("PM04", "standard_warranty_months", "MAP-036", "ape_service.warranty_reference.standard_warranty_months", "SMALLINT", "NO", "ATTR", "0..120; chk_warranty_months", "Aligned"),
        ("PM04", "parts_covered", "MAP-037", "ape_service.warranty_reference.parts_covered", "BOOLEAN", "NO", "ATTR", "Boolean default TRUE", "Aligned"),
        ("PM04", "labour_covered", "MAP-038", "ape_service.warranty_reference.labour_covered", "BOOLEAN", "NO", "ATTR", "Boolean default TRUE", "Aligned"),
        ("PM04", "travel_covered", "MAP-039", "ape_service.warranty_reference.travel_covered", "BOOLEAN", "NO", "ATTR", "Boolean default FALSE", "Aligned"),
        ("PM04", "consumables_excluded", "MAP-040", "ape_service.warranty_reference.consumables_excluded", "BOOLEAN", "NO", "ATTR", "Boolean default TRUE", "Aligned"),
        ("PM04", "exclusions_summary", "MAP-041", "ape_service.warranty_reference.exclusions_summary", "TEXT", "YES", "ATTR", "Zero-PII scanned PDF/TXT text", "Aligned"),
        ("PM04", "effective_from", "MAP-042", "ape_service.warranty_reference.effective_from", "DATE", "NO", "ATTR", "ISO YYYY-MM-DD", "Aligned"),
        ("PM04", "effective_to", "MAP-043", "ape_service.warranty_reference.effective_to", "DATE", "YES", "ATTR", ">= effective_from or NULL", "Aligned"),
        ("PM04", "active_flag", "MAP-044", "ape_service.warranty_reference.active_flag", "BOOLEAN", "NO", "ATTR", "Boolean default TRUE", "Aligned"),
        # PM05
        ("PM05", "amc_contract_id", "MAP-062", "ape_service.amc_contracts.amc_contract_id", "VARCHAR(30)", "NO", "PK", "VR-AMC-05 uniq; chk_amc_text_nonblank", "Aligned"),
        ("PM05", "unit_id", "MAP-063", "ape_service.amc_contracts.unit_id", "VARCHAR(30)", "NO", "FK", "TRIM(UPPER); FK -> equipment_master", "Aligned"),
        ("PM05", "customer_id", "MAP-064", "ape_service.amc_contracts.customer_id", "VARCHAR(20)", "NO", "FK", "ANON-01; FK -> customer_reference", "CF-01"),
        ("PM05", "contract_type", "MAP-065", "ape_service.amc_contracts.contract_type", "VARCHAR(40)", "NO", "FK", "ref_amc_contract_types fallback UNCLASSIFIED", "Aligned"),
        ("PM05", "start_date", "MAP-066", "ape_service.amc_contracts.start_date", "DATE", "NO", "ATTR", "NOT NULL ISO DATE", "Aligned"),
        ("PM05", "end_date", "MAP-067", "ape_service.amc_contracts.end_date", "DATE", "NO", "ATTR", ">= start_date; chk_amc_dates", "Aligned"),
        ("PM05", "annual_fee_inr", "MAP-068", "ape_service.amc_contracts.annual_fee_inr", "NUMERIC(12,2)", "NO", "ATTR", ">= 0; chk_amc_fee_nonneg", "Aligned"),
        ("PM05", "entitled_pm_visits", "MAP-069", "ape_service.amc_contracts.entitled_pm_visits", "SMALLINT", "NO", "ATTR", ">= 0; chk_amc_pm_visits", "Aligned"),
        ("PM05", "renewal_status", "MAP-070", "ape_service.amc_contracts.renewal_status", "VARCHAR(30)", "NO", "ATTR", "Blank -> Pending; chk_amc_text_nonblank", "Aligned"),
        # PM06
        ("PM06", "ticket_id", "MAP-079", "ape_service.service_tickets.ticket_id", "VARCHAR(30)", "NO", "PK", "PK; chk_tkt_text_nonblank", "Aligned"),
        ("PM06", "unit_id", "MAP-080", "ape_service.service_tickets.unit_id", "VARCHAR(30)", "NO", "FK", "TRIM(UPPER); VR-TKT-02 orphan quarantine", "Aligned"),
        ("PM06", "amc_contract_id", "MAP-081", "ape_service.service_tickets.amc_contract_id", "VARCHAR(30)", "YES", "FK", "FK -> amc_contracts or NULL", "Aligned"),
        ("PM06", "parent_ticket_id", "MAP-082", "ape_service.service_tickets.parent_ticket_id", "VARCHAR(30)", "YES", "FK", "Root before child; <> ticket_id", "Aligned"),
        ("PM06", "reported_at", "MAP-083", "ape_service.service_tickets.reported_at", "TIMESTAMPTZ", "NO", "ATTR", "ISO +05:30 TIMESTAMPTZ NOT NULL", "Aligned"),
        ("PM06", "first_response_at", "MAP-084", "ape_service.service_tickets.first_response_at", "TIMESTAMPTZ", "YES", "ATTR", ">= reported_at; chk_first_resp_dates", "Aligned"),
        ("PM06", "resolved_at", "MAP-085", "ape_service.service_tickets.resolved_at", "TIMESTAMPTZ", "YES", "ATTR", ">= reported_at; chk_ticket_dates", "Aligned"),
        ("PM06", "ticket_type", "MAP-086", "ape_service.service_tickets.ticket_type", "VARCHAR(40)", "NO", "FK", "ref_ticket_types fallback UNCLASSIFIED", "Aligned"),
        ("PM06", "failure_mode", "MAP-087", "ape_service.service_tickets.failure_mode", "VARCHAR(60)", "NO", "FK", "ref_failure_modes fallback UNCLASSIFIED", "Aligned"),
        ("PM06", "severity", "MAP-088", "ape_service.service_tickets.severity", "VARCHAR(30)", "NO", "ATTR", "Blank -> Unclassified", "CF-04: Spec VARCHAR(20) vs DDL VARCHAR(30)"),
        ("PM06", "ticket_status", "MAP-089", "ape_service.service_tickets.ticket_status", "VARCHAR(30)", "NO", "ATTR", "Blank -> Open", "Aligned"),
        ("PM06", "is_warranty_claim", "MAP-090", "ape_service.service_tickets.is_warranty_claim", "BOOLEAN", "NO", "ATTR", "Default FALSE", "Aligned"),
        ("PM06", "downtime_hours", "MAP-091", "ape_service.service_tickets.downtime_hours", "NUMERIC(8,2)", "YES", "ATTR", ">= 0; warn if > 720", "Aligned"),
        ("PM06", "first_time_fix_flag", "MAP-092", "ape_service.service_tickets.first_time_fix_flag", "BOOLEAN", "YES", "ATTR", "Boolean or NULL", "Aligned"),
        ("PM06", "repeat_visit_flag", "MAP-093", "ape_service.service_tickets.repeat_visit_flag", "BOOLEAN", "NO", "ATTR", "Default FALSE", "Aligned"),
        ("PM06", "travel_cost_inr", "MAP-094", "ape_service.service_tickets.travel_cost_inr", "NUMERIC(12,2)", "NO", "ATTR", ">= 0; default 0.00", "Aligned"),
        ("PM06", "labour_cost_inr", "MAP-095", "ape_service.service_tickets.labour_cost_inr", "NUMERIC(12,2)", "NO", "ATTR", ">= 0; default 0.00", "Aligned"),
        ("PM06", "parts_cost_inr", "MAP-096", "ape_service.service_tickets.parts_cost_inr", "NUMERIC(12,2)", "NO", "ATTR", ">= 0; default 0.00", "Aligned"),
        ("PM06", "resolution_summary", "MAP-097", "ape_service.service_tickets.resolution_summary", "TEXT", "YES", "ATTR", "ANON-04/02/05 scanned text", "Aligned"),
        ("PM06", "engineer_id", "MAP-102(inline)", "DEFERRED (no DDL col in service_tickets; PM11 blocked)", "VARCHAR(20)", "YES", "INLINE_REF", "ANON-03 format ^ENG_... scanned; not loaded into service_tickets", "CF-05 documented conflict"),
    ]
    with out_csv.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Source_ID", "Source_Field", "Map_ID", "Target_Column", "DDL_Type", "Nullable", "Role", "Transformation_and_Validation", "Spec_vs_DDL_Status"])
        w.writerows(rows)


def main() -> None:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    rng = random.Random(cfg["random_seed"])
    mc06_ref = cfg["mc06_dryrun_ref"]
    tags = cfg["source_system_tags"]
    batches = cfg["valid_batches"]

    generate_source_to_field_matrix_csv()
    inventory: List[Dict[str, Any]] = []

    # ------------------------------------------------------------------
    # 1. PM04 — 18 Mock Documentary Policy Artifacts (10 TXT + 8 PDF)
    # ------------------------------------------------------------------
    pm04_models = [
        ("Horizontal Autoclave", 12, True, True, False, True, "Silicone gaskets and heater cartridges excluded"),
        ("Vertical Autoclave", 12, True, True, False, True, "Consumable seals and safety valves subject to normal wear"),
        ("Pure Steam Generator", 18, True, True, True, True, "Feedwater scaling damage excluded when RO TDS out of spec"),
        ("ETO Sterilizer", 12, True, False, False, True, "ETO cartridges and catalytic abator media excluded"),
        ("Multi-Column Distillation", 24, True, True, True, True, "CIP chemical consumables and O-rings excluded"),
        ("Lab Autoclave Benchtop", 12, True, True, False, True, "Door gasket and fuse consumables excluded"),
    ]
    pm04_extracted_rows: List[List[Any]] = []
    pm04_extracted_headers = [
        "warranty_policy_id", "model_type", "standard_warranty_months",
        "parts_covered", "labour_covered", "travel_covered",
        "consumables_excluded", "exclusions_summary", "effective_from",
        "effective_to", "active_flag",
    ]
    for i in range(1, 19):
        model_type, base_months, parts, labour, travel, cons, excl = pm04_models[(i - 1) % len(pm04_models)]
        pol_id = f"WPOL_SYN_{i:02d}"
        months = base_months + (6 if i > 12 else 0)
        eff_from = dt.date(2023 + (i % 3), ((i - 1) % 6) + 1, 1)
        eff_to = "" if i <= 14 else dt.date(2028, 12, 31).isoformat()
        active = True
        pm04_extracted_rows.append([
            pol_id, model_type, months, parts, labour, travel, cons,
            f"SYNTHETIC POLICY CLAUSE {pol_id}: {excl}. Entity APE only.",
            eff_from.isoformat(), eff_to, active,
        ])
        doc_lines = [
            "SYNTHETIC TEST DOCUMENT - NOT AN ACTUAL APE RECORD",
            "Classification: WORKSTREAM A - SYNTHETIC STAGE 3B DRY RUN",
            f"Policy Identifier: {pol_id} | Target Entity: APE",
            f"Covered Equipment Model: {model_type}",
            f"Standard Warranty Duration: {months} months from dispatch/commissioning gate (pending MC-02/BA-03)",
            f"Coverage Terms: parts_covered={parts}, labour_covered={labour}, travel_covered={travel}, consumables_excluded={cons}",
            f"Effective Window: {eff_from.isoformat()} to {eff_to or 'OPEN_ENDED'} | Active={active}",
            f"Exclusions Clause: {excl}. Applies strictly to Ape/APE service operations; no field PII stored.",
            "Approval Status: SYNTHETIC MOCK DOCUMENT ONLY - ZERO COMPANY SIGNATURE OR SEAL",
        ]
        if i <= 10:
            ext = "txt"
            payload = ("\n".join(doc_lines) + "\n").encode("utf-8")
            b_id = f"BATCH_20261205_{200 + i:03d}"
        else:
            ext = "pdf"
            payload = build_pdf_bytes(doc_lines)
            b_id = f"BATCH_20261205_{200 + i:03d}"
        src_p = ROOT / "01_Source_Files" / "PM04" / f"PM04_SYNTHETIC_WARRANTY_{i:02d}.{ext}"
        val_p = ROOT / "02_Valid_Datasets" / f"PM04_SYNTHETIC_WARRANTY_{i:02d}.{ext}"
        inventory.append(write_bundle_pair(src_p, val_p, b_id, "PM04", ext, payload, tags["PM04"], mc06_ref, f"Mock PM04 documentary policy {pol_id}"))

    pm04_ext_csv = rows_to_csv_bytes(pm04_extracted_headers, pm04_extracted_rows)
    (ROOT / "02_Valid_Datasets" / "PM04_SYNTHETIC_WARRANTY_EXTRACTED.csv").write_bytes(pm04_ext_csv)

    # ------------------------------------------------------------------
    # 2. PM01 — 120 Valid Equipment Rows across 40 Customers
    # ------------------------------------------------------------------
    segments = ["Pharma", "Biotech", "Hospital", "Research", "Chemical"]
    regions_states = [
        ("West", "Maharashtra"),
        ("West", "Gujarat"),
        ("South", "Karnataka"),
        ("South", "Telangana"),
        ("North", "Himachal Pradesh"),
        ("Central", "Madhya Pradesh"),
        ("Export", "UAE"),
    ]
    families_models = [
        ("Autoclave", "Horizontal Autoclave", [250, 500, 1000]),
        ("Autoclave", "Vertical Autoclave", [100, 150, 200]),
        ("PSG", "Pure Steam Generator", [300, 500, 1200]),
        ("ETO_Sterilizer", "ETO Sterilizer", [400, 800, 1500]),
        ("Distillation", "Multi-Column Distillation", [500, 1000, 2000]),
        ("Autoclave", "Lab Autoclave Benchtop", [50, 75, 100]),
    ]
    controls = ["PLC_HMI", "Microprocessor", "Relay_Logic", "Unknown"]
    statuses = ["Active", "Active", "Active", "Under_Warranty", "Decommissioned"]

    customers: Dict[str, Tuple[str, str, str, bool, bool]] = {}
    for c in range(1, 41):
        cid = f"CUST_{c:04d}"
        seg = segments[(c - 1) % len(segments)]
        reg, st = regions_states[(c - 1) % len(regions_states)]
        customers[cid] = (seg, reg, st, c % 5 == 0, True)

    pm01_headers = [
        "unit_id", "model_type", "product_family", "chamber_capacity_liters",
        "control_type", "customer_id", "client_segment", "region", "state_or_country",
        "is_key_account", "active_flag", "warranty_policy_id", "manufacturing_year",
        "dispatch_date", "install_date", "sat_date", "warranty_start_date",
        "warranty_end_date", "lifecycle_status", "target_entity",
    ]
    pm01_rows: List[List[Any]] = []
    unit_meta: Dict[str, Dict[str, Any]] = {}
    base_date = dt.date(2022, 1, 10)
    for u in range(1, 121):
        uid = f"EQ_SYN_{u:04d}"
        fam, model, caps = families_models[(u - 1) % len(families_models)]
        cap = caps[rng.randrange(len(caps))]
        ctrl = controls[rng.randrange(len(controls))]
        cid = f"CUST_{((u - 1) % 40) + 1:04d}"
        seg, reg, st, key_acc, cust_act = customers[cid]
        pol_idx = next((idx + 1 for idx, r in enumerate(pm04_extracted_rows) if r[1] == model), 1)
        wpol = f"WPOL_SYN_{pol_idx:02d}"
        dispatch = base_date + dt.timedelta(days=u * 9 + rng.randint(0, 5))
        mfg_year = dispatch.year
        # 20 rows intentionally have NULL install_date & sat_date per DEC-009
        if u % 6 == 0:
            install_s, sat_s = "", ""
            w_start = dispatch
        else:
            install = dispatch + dt.timedelta(days=rng.randint(5, 25))
            sat = install + dt.timedelta(days=rng.randint(1, 10))
            install_s, sat_s = install.isoformat(), sat.isoformat()
            w_start = install
        months = int(pm04_extracted_rows[pol_idx - 1][2])
        w_end = w_start + dt.timedelta(days=30 * months)
        status = statuses[rng.randrange(len(statuses))]
        pm01_rows.append([
            uid, model, fam, cap, ctrl, cid, seg, reg, st, key_acc, cust_act,
            wpol, mfg_year, dispatch.isoformat(), install_s, sat_s,
            w_start.isoformat(), w_end.isoformat(), status, "APE",
        ])
        unit_meta[uid] = {
            "customer_id": cid,
            "dispatch_date": dispatch,
            "w_start": w_start,
            "w_end": w_end,
        }

    pm01_csv = rows_to_csv_bytes(pm01_headers, pm01_rows, bom=True)
    pm01_xlsx = rows_to_xlsx_bytes(pm01_headers, pm01_rows, "PM01_Equipment_Master")
    inventory.append(write_bundle_pair(
        ROOT / "01_Source_Files" / "PM01" / "PM01_SYNTHETIC_VALID.csv",
        ROOT / "02_Valid_Datasets" / "PM01_SYNTHETIC_VALID.csv",
        batches["PM01_CSV"], "PM01", "csv", pm01_csv, tags["PM01"], mc06_ref, "120 valid synthetic equipment rows (20 NULL install_date, UTF-8 BOM)",
    ))
    inventory.append(write_bundle_pair(
        ROOT / "01_Source_Files" / "PM01" / "PM01_SYNTHETIC_VALID.xlsx",
        ROOT / "02_Valid_Datasets" / "PM01_SYNTHETIC_VALID.xlsx",
        batches["PM01_XLSX"], "PM01", "xlsx", pm01_xlsx, tags["PM01"], mc06_ref, "120 valid synthetic equipment rows XLSX",
    ))

    # ------------------------------------------------------------------
    # 3. PM05 — 64 Valid AMC Contracts (with 2 active overlap pairs VR-AMC-04)
    # ------------------------------------------------------------------
    pm05_headers = [
        "amc_contract_id", "unit_id", "customer_id", "contract_type",
        "start_date", "end_date", "annual_fee_inr", "entitled_pm_visits",
        "renewal_status", "target_entity",
    ]
    ctypes = ["Comprehensive", "Non-Comprehensive", "Calibration_Only"]
    pm05_rows: List[List[Any]] = []
    amc_by_unit: Dict[str, str] = {}
    ref_today = dt.date(2026, 12, 5)

    for a in range(1, 65):
        amc_id = f"AMC_SYN_{a:04d}"
        if a == 61:
            uid = "EQ_SYN_0001"  # Deliberate active overlap pair 1 (VR-AMC-04)
        elif a == 62:
            uid = "EQ_SYN_0002"  # Deliberate active overlap pair 2 (VR-AMC-04)
        else:
            uid = f"EQ_SYN_{a:04d}"
        cid = unit_meta[uid]["customer_id"]
        ctype = ctypes[(a - 1) % len(ctypes)]
        if a <= 42 or a in (61, 62):  # Active on 2026-12-05
            s_d = ref_today - dt.timedelta(days=120 + (a % 30))
            e_d = s_d + dt.timedelta(days=364)
            rstat = "Renewed" if a % 3 == 0 else "Active"
        elif a <= 50:  # Upcoming
            s_d = ref_today + dt.timedelta(days=20 + (a % 25))
            e_d = s_d + dt.timedelta(days=364)
            rstat = "Pending"
        elif a <= 58:  # Expired
            s_d = ref_today - dt.timedelta(days=500)
            e_d = ref_today - dt.timedelta(days=45)
            rstat = "Expired"
        else:  # Cancelled
            s_d = ref_today - dt.timedelta(days=90)
            e_d = ref_today + dt.timedelta(days=270)
            rstat = "Cancelled"
        fee = round(rng.uniform(22000.0, 95000.0), 2)
        visits = 4 if ctype == "Comprehensive" else 2
        pm05_rows.append([
            amc_id, uid, cid, ctype, s_d.isoformat(), e_d.isoformat(),
            f"{fee:.2f}", visits, rstat, "APE",
        ])
        if rstat in ("Active", "Renewed") and uid not in amc_by_unit:
            amc_by_unit[uid] = amc_id

    pm05_csv = rows_to_csv_bytes(pm05_headers, pm05_rows)
    pm05_xlsx = rows_to_xlsx_bytes(pm05_headers, pm05_rows, "PM05_AMC_Contracts")
    inventory.append(write_bundle_pair(
        ROOT / "01_Source_Files" / "PM05" / "PM05_SYNTHETIC_VALID.csv",
        ROOT / "02_Valid_Datasets" / "PM05_SYNTHETIC_VALID.csv",
        batches["PM05_CSV"], "PM05", "csv", pm05_csv, tags["PM05"], mc06_ref, "64 valid AMC contracts incl. 2 active overlaps (VR-AMC-04)",
    ))
    inventory.append(write_bundle_pair(
        ROOT / "01_Source_Files" / "PM05" / "PM05_SYNTHETIC_VALID.xlsx",
        ROOT / "02_Valid_Datasets" / "PM05_SYNTHETIC_VALID.xlsx",
        batches["PM05_XLSX"], "PM05", "xlsx", pm05_xlsx, tags["PM05"], mc06_ref, "64 valid AMC contracts XLSX",
    ))

    # ------------------------------------------------------------------
    # 4. PM06 — 180 Valid Service Tickets (incl. 10 Child Tickets)
    # ------------------------------------------------------------------
    pm06_headers = [
        "ticket_id", "unit_id", "amc_contract_id", "parent_ticket_id",
        "reported_at", "first_response_at", "resolved_at", "ticket_type",
        "failure_mode", "severity", "ticket_status", "is_warranty_claim",
        "downtime_hours", "first_time_fix_flag", "repeat_visit_flag",
        "travel_cost_inr", "labour_cost_inr", "parts_cost_inr",
        "engineer_id", "resolution_summary", "target_entity",
    ]
    ttypes = ["Breakdown", "Preventive_Maintenance", "Installation", "Calibration", "Warranty"]
    fmodes = ["Gasket", "Valve", "Vacuum_Pump", "Sensor", "PLC", "Heater", "Mechanical"]
    sevs = ["Critical", "High", "Medium", "Low"]
    pm06_rows: List[List[Any]] = []
    for t in range(1, 181):
        tid = f"TKT_SYN_{t:04d}"
        uid = f"EQ_SYN_{((t - 1) % 120) + 1:04d}"
        amc_ref = amc_by_unit.get(uid, "")
        parent_tid = f"TKT_SYN_{t - 100:04d}" if t > 170 else ""
        rep_dt = dt.datetime(2026, 1 + ((t - 1) % 10), ((t - 1) % 27) + 1, 9, 30, tzinfo=dt.timezone(dt.timedelta(hours=5, minutes=30)))
        resp_dt = rep_dt + dt.timedelta(hours=rng.randint(1, 12))
        open_ticket = (t % 15 == 0)
        res_dt_str = "" if open_ticket else (resp_dt + dt.timedelta(hours=rng.randint(2, 72))).isoformat()
        t_status = "Open" if open_ticket else "Closed"
        ttype = ttypes[rng.randrange(len(ttypes))]
        fmode = "UNCLASSIFIED" if ttype in ("Preventive_Maintenance", "Calibration") else fmodes[rng.randrange(len(fmodes))]
        sev = sevs[rng.randrange(len(sevs))]
        is_war = (ttype == "Warranty")
        dtime = round(rng.uniform(1.5, 48.0), 2) if not open_ticket else ""
        ftf = False if parent_tid else (not open_ticket and (t % 4 != 0))
        rep_flag = bool(parent_tid)
        tr_c = round(rng.uniform(400.0, 3500.0), 2)
        lb_c = round(rng.uniform(800.0, 5000.0), 2)
        pt_c = 0.0 if ttype in ("Preventive_Maintenance", "Calibration") else round(rng.uniform(500.0, 12000.0), 2)
        eng_id = f"ENG_{((t - 1) % 12) + 1:04d}"
        summary = f"Synthetic APE service action completed for component {fmode} on {uid}; calibrated and verified within nominal envelope."
        pm06_rows.append([
            tid, uid, amc_ref, parent_tid, rep_dt.isoformat(), resp_dt.isoformat(),
            res_dt_str, ttype, fmode, sev, t_status, is_war, dtime, ftf, rep_flag,
            f"{tr_c:.2f}", f"{lb_c:.2f}", f"{pt_c:.2f}", eng_id, summary, "APE",
        ])

    pm06_csv = rows_to_csv_bytes(pm06_headers, pm06_rows)
    pm06_xlsx = rows_to_xlsx_bytes(pm06_headers, pm06_rows, "PM06_Service_Tickets")
    inventory.append(write_bundle_pair(
        ROOT / "01_Source_Files" / "PM06" / "PM06_SYNTHETIC_VALID.csv",
        ROOT / "02_Valid_Datasets" / "PM06_SYNTHETIC_VALID.csv",
        batches["PM06_CSV"], "PM06", "csv", pm06_csv, tags["PM06"], mc06_ref, "180 valid service tickets incl. 10 child tickets and inline ENG_xxxx",
    ))
    inventory.append(write_bundle_pair(
        ROOT / "01_Source_Files" / "PM06" / "PM06_SYNTHETIC_VALID.xlsx",
        ROOT / "02_Valid_Datasets" / "PM06_SYNTHETIC_VALID.xlsx",
        batches["PM06_XLSX"], "PM06", "xlsx", pm06_xlsx, tags["PM06"], mc06_ref, "180 valid service tickets XLSX",
    ))

    # ------------------------------------------------------------------
    # 5. Adversarial Datasets (DEF-001..DEF-036)
    # ------------------------------------------------------------------
    adv_dir = ROOT / "03_Adversarial_Datasets"
    defects: List[Dict[str, Any]] = []

    def add_adv_file(
        defect_id: str, pm: str, record_id: str, field: str, category: str,
        filename: str, payload: bytes, expected_layer: str, expected_outcome: str,
        dataset_override: str | None = None, ext_override: str | None = None
    ) -> None:
        fpath = adv_dir / filename
        fpath.write_bytes(payload)
        defects.append({
            "defect_id": defect_id,
            "pm_source": pm,
            "record_id": record_id,
            "field": field,
            "defect_category": category,
            "file": str(fpath.relative_to(ROOT)).replace("\\", "/"),
            "dataset_scan_id": dataset_override or pm,
            "ext": (ext_override or fpath.suffix.lstrip(".")).lower(),
            "sha256": sha256_bytes(payload),
            "expected_layer": expected_layer,
            "expected_outcome": expected_outcome,
            "actual_outcome": "PENDING_EXECUTION",
            "result": "PENDING",
        })

    # Helper single-row bases
    p01_base_h = pm01_headers
    p01_ok = list(pm01_rows[0])
    p05_base_h = pm05_headers
    p05_ok = list(pm05_rows[0])
    p06_base_h = pm06_headers
    p06_ok = list(pm06_rows[0])

    # DEF-001: Missing mandatory surrogate column customer_id in PM01
    idx_cid = p01_base_h.index("customer_id")
    add_adv_file("DEF-001", "PM01", "HEADER", "customer_id", "Missing mandatory columns",
                 "PM01_SYNTHETIC_DEF001_missing_customer_id.csv",
                 rows_to_csv_bytes(p01_base_h[:idx_cid] + p01_base_h[idx_cid+1:], [p01_ok[:idx_cid] + p01_ok[idx_cid+1:]]),
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (ANON-01: MISSING_REQUIRED_SURROGATE_COLUMN)")

    # DEF-002: Forbidden PII headers (customer_name, phone_number) + unexpected column
    add_adv_file("DEF-002", "PM01", "HEADER", "customer_name,phone_number", "Unexpected / forbidden PII columns",
                 "PM01_SYNTHETIC_DEF002_forbidden_pii_headers.csv",
                 rows_to_csv_bytes(p01_base_h + ["customer_name", "phone_number"], [p01_ok + ["Synthetic Corp", "9000000001"]]),
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (ANON-02: FORBIDDEN_PII_COLUMN)")

    # DEF-003: Blank & duplicate column headers + unexpected extra col in PM05
    add_adv_file("DEF-003", "PM05", "HEADER", "renewal_status,<blank>,unexpected_note", "Blank/duplicate headers & unexpected column",
                 "PM05_SYNTHETIC_DEF003_bad_headers.csv",
                 rows_to_csv_bytes(p05_base_h + ["", "renewal_status", "unexpected_note"], [p05_ok + ["val", "Active", "extra"]]),
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (CP-02: BLANK_COLUMN_HEADER & DUPLICATE_COLUMN_HEADER)")

    # DEF-004: Null/empty mandatory fields & whitespace-only values
    r_null_uid = list(p01_ok); r_null_uid[0] = ""
    r_ws_reg = list(p01_ok); r_ws_reg[0] = "EQ_SYN_BAD_004"; r_ws_reg[7] = "   "
    r_null_model = list(p01_ok); r_null_model[0] = "EQ_SYN_BAD_004B"; r_null_model[1] = ""
    add_adv_file("DEF-004", "PM01", "EQ_SYN_BAD_004*", "unit_id,model_type,region", "Null/empty mandatory fields & whitespace-only values",
                 "PM01_SYNTHETIC_DEF004_null_and_whitespace.csv",
                 rows_to_csv_bytes(p01_base_h, [r_null_uid, r_ws_reg, r_null_model]),
                 "PG_STAGE_ETL", "QUARANTINED (3 rows: blank unit_id, blank model_type, whitespace region)")

    # DEF-005: Duplicate PKs (exact & case/whitespace alias CF-08)
    r_dup1 = list(p01_ok); r_dup1[0] = "EQ_SYN_0001"
    r_dup2 = list(p01_ok); r_dup2[0] = " eq_syn_0002 "
    add_adv_file("DEF-005", "PM01", "EQ_SYN_0001 / eq_syn_0002", "unit_id", "Duplicate primary keys (exact + case/space CF-08)",
                 "PM01_SYNTHETIC_DEF005_duplicate_pks.csv",
                 rows_to_csv_bytes(p01_base_h, [r_dup1, r_dup2]),
                 "PG_STAGE_ETL", "QUARANTINED (2 duplicate PK rows incl. TRIM(UPPER) alias eq_syn_0002)")

    # DEF-006: Duplicate AMC & Ticket PKs
    r_amc_dup = list(p05_ok); r_amc_dup[0] = "AMC_SYN_0001"
    r_tkt_dup = list(p06_ok); r_tkt_dup[0] = "TKT_SYN_0001"
    add_adv_file("DEF-006", "PM05/PM06", "AMC_SYN_0001 / TKT_SYN_0001", "amc_contract_id,ticket_id", "Duplicate primary keys",
                 "PM05_SYNTHETIC_DEF006_duplicate_amc.csv", rows_to_csv_bytes(p05_base_h, [r_amc_dup]),
                 "PG_STAGE_ETL", "QUARANTINED (duplicate AMC PK AMC_SYN_0001)")
    add_adv_file("DEF-006B", "PM06", "TKT_SYN_0001", "ticket_id", "Duplicate primary keys",
                 "PM06_SYNTHETIC_DEF006B_duplicate_ticket.csv", rows_to_csv_bytes(p06_base_h, [r_tkt_dup]),
                 "PG_STAGE_ETL", "QUARANTINED (duplicate Ticket PK TKT_SYN_0001)")

    # DEF-007: Orphan FKs in PM01 (unknown customer + unknown warranty policy)
    r_o_cust = list(p01_ok); r_o_cust[0] = "EQ_SYN_BAD_007A"; r_o_cust[11] = "WPOL_SYN_99"
    add_adv_file("DEF-007", "PM01", "EQ_SYN_BAD_007A", "warranty_policy_id", "Orphan foreign keys",
                 "PM01_SYNTHETIC_DEF007_orphan_warranty_fk.csv", rows_to_csv_bytes(p01_base_h, [r_o_cust]),
                 "PG_STAGE_ETL", "QUARANTINED (SQLSTATE 23503 FK warranty_policy_id WPOL_SYN_99 missing)")

    # DEF-008: Orphan FKs in PM05 (unknown unit_id & unknown customer_id)
    r_amc_ou = list(p05_ok); r_amc_ou[0] = "AMC_SYN_BAD_008A"; r_amc_ou[1] = "EQ_SYN_9999"
    r_amc_oc = list(p05_ok); r_amc_oc[0] = "AMC_SYN_BAD_008B"; r_amc_oc[2] = "CUST_9999"
    add_adv_file("DEF-008", "PM05", "AMC_SYN_BAD_008*", "unit_id,customer_id", "Orphan foreign keys",
                 "PM05_SYNTHETIC_DEF008_orphan_fks.csv", rows_to_csv_bytes(p05_base_h, [r_amc_ou, r_amc_oc]),
                 "PG_STAGE_ETL", "QUARANTINED (2 rows: orphan unit_id & orphan customer_id 23503)")

    # DEF-009: Orphan FKs + self-parent in PM06
    r_tk_ou = list(p06_ok); r_tk_ou[0] = "TKT_SYN_BAD_009A"; r_tk_ou[1] = "EQ_SYN_ORPHAN"
    r_tk_oa = list(p06_ok); r_tk_oa[0] = "TKT_SYN_BAD_009B"; r_tk_oa[2] = "AMC_SYN_MISSING"
    r_tk_op = list(p06_ok); r_tk_op[0] = "TKT_SYN_BAD_009C"; r_tk_op[3] = "TKT_SYN_MISSING"
    r_tk_sp = list(p06_ok); r_tk_sp[0] = "TKT_SYN_BAD_009D"; r_tk_sp[3] = "TKT_SYN_BAD_009D"
    add_adv_file("DEF-009", "PM06", "TKT_SYN_BAD_009A..D", "unit_id,amc_contract_id,parent_ticket_id", "Orphan foreign keys & self-parent CHECK",
                 "PM06_SYNTHETIC_DEF009_orphan_and_selfparent.csv", rows_to_csv_bytes(p06_base_h, [r_tk_ou, r_tk_oa, r_tk_op, r_tk_sp]),
                 "PG_STAGE_ETL", "QUARANTINED (4 rows: 3 FK orphans + 1 chk_no_self_parent)")

    # DEF-010: Invalid & inverted dates in PM01
    r_d1 = list(p01_ok); r_d1[0] = "EQ_SYN_BAD_010A"; r_d1[13] = "32/13/2026"
    r_d2 = list(p01_ok); r_d2[0] = "EQ_SYN_BAD_010B"; r_d2[13] = "2025-05-10"; r_d2[14] = "2025-04-01"
    r_d3 = list(p01_ok); r_d3[0] = "EQ_SYN_BAD_010C"; r_d3[14] = "2025-05-10"; r_d3[15] = "2025-05-01"
    r_d4 = list(p01_ok); r_d4[0] = "EQ_SYN_BAD_010D"; r_d4[16] = "2025-05-10"; r_d4[17] = "2025-01-01"
    add_adv_file("DEF-010", "PM01", "EQ_SYN_BAD_010A..D", "dispatch_date,install_date,sat_date,warranty_end_date", "Invalid date format & inverted date sequences",
                 "PM01_SYNTHETIC_DEF010_bad_dates.csv", rows_to_csv_bytes(p01_base_h, [r_d1, r_d2, r_d3, r_d4]),
                 "PG_STAGE_ETL", "QUARANTINED (4 rows: unparseable date & 3 DDL date-sequence CHECK violations)")

    # DEF-011: Inverted AMC dates in PM05
    r_amc_dt = list(p05_ok); r_amc_dt[0] = "AMC_SYN_BAD_011"; r_amc_dt[4] = "2026-10-01"; r_amc_dt[5] = "2026-01-01"
    add_adv_file("DEF-011", "PM05", "AMC_SYN_BAD_011", "start_date,end_date", "Inverted AMC period",
                 "PM05_SYNTHETIC_DEF011_inverted_dates.csv", rows_to_csv_bytes(p05_base_h, [r_amc_dt]),
                 "PG_STAGE_ETL", "QUARANTINED (chk_amc_dates end_date < start_date)")

    # DEF-012: Inverted ticket timestamps in PM06
    r_tk_d1 = list(p06_ok); r_tk_d1[0] = "TKT_SYN_BAD_012A"; r_tk_d1[6] = "2025-01-01T00:00:00+05:30"
    r_tk_d2 = list(p06_ok); r_tk_d2[0] = "TKT_SYN_BAD_012B"; r_tk_d2[5] = "2025-01-01T00:00:00+05:30"
    add_adv_file("DEF-012", "PM06", "TKT_SYN_BAD_012A..B", "resolved_at,first_response_at", "Inverted ticket timestamps",
                 "PM06_SYNTHETIC_DEF012_inverted_timestamps.csv", rows_to_csv_bytes(p06_base_h, [r_tk_d1, r_tk_d2]),
                 "PG_STAGE_ETL", "QUARANTINED (2 rows: chk_ticket_dates & chk_first_resp_dates)")

    # DEF-013: PM04 warranty rule bounds (>120 months & inverted effective_to)
    w_bad1 = ["WPOL_SYN_BAD1", "Horizontal Autoclave", 180, True, True, False, True, "Over max 120m", "2025-01-01", "2026-01-01", True]
    w_bad2 = ["WPOL_SYN_BAD2", "Vertical Autoclave", 12, True, True, False, True, "Inverted window", "2026-06-01", "2026-01-01", True]
    add_adv_file("DEF-013", "PM04", "WPOL_SYN_BAD1..2", "standard_warranty_months,effective_to", "Out-of-range warranty months & inverted effective window",
                 "PM04_SYNTHETIC_DEF013_invalid_warranty_rules.csv", rows_to_csv_bytes(pm04_extracted_headers, [w_bad1, w_bad2]),
                 "PG_STAGE_ETL", "QUARANTINED (2 rows: chk_warranty_months & chk_warranty_eff_dates)")

    # DEF-014: Negative/non-numeric capacity & out-of-range mfg year in PM01
    r_n1 = list(p01_ok); r_n1[0] = "EQ_SYN_BAD_014A"; r_n1[3] = -250
    r_n2 = list(p01_ok); r_n2[0] = "EQ_SYN_BAD_014B"; r_n2[3] = "500L"
    r_n3 = list(p01_ok); r_n3[0] = "EQ_SYN_BAD_014C"; r_n3[12] = 1980
    add_adv_file("DEF-014", "PM01", "EQ_SYN_BAD_014A..C", "chamber_capacity_liters,manufacturing_year", "Negative/non-numeric integers & range violation",
                 "PM01_SYNTHETIC_DEF014_bad_numerics.csv", rows_to_csv_bytes(p01_base_h, [r_n1, r_n2, r_n3]),
                 "PG_STAGE_ETL", "QUARANTINED (3 rows: negative capacity, non-numeric, year < 1995)")

    # DEF-015: Negative/non-numeric AMC fee & visits in PM05
    r_f1 = list(p05_ok); r_f1[0] = "AMC_SYN_BAD_015A"; r_f1[6] = "-15000.00"
    r_f2 = list(p05_ok); r_f2[0] = "AMC_SYN_BAD_015B"; r_f2[6] = "INR_BAD"
    r_f3 = list(p05_ok); r_f3[0] = "AMC_SYN_BAD_015C"; r_f3[7] = -2
    add_adv_file("DEF-015", "PM05", "AMC_SYN_BAD_015A..C", "annual_fee_inr,entitled_pm_visits", "Negative/non-numeric AMC fee & visits",
                 "PM05_SYNTHETIC_DEF015_bad_numerics.csv", rows_to_csv_bytes(p05_base_h, [r_f1, r_f2, r_f3]),
                 "PG_STAGE_ETL", "QUARANTINED (3 rows: chk_amc_fee_nonneg, parse fail, chk_amc_pm_visits)")

    # DEF-016: Negative downtime & ticket costs in PM06
    r_c1 = list(p06_ok); r_c1[0] = "TKT_SYN_BAD_016A"; r_c1[12] = "-5.50"
    r_c2 = list(p06_ok); r_c2[0] = "TKT_SYN_BAD_016B"; r_c2[15] = "-100.00"
    r_c3 = list(p06_ok); r_c3[0] = "TKT_SYN_BAD_016C"; r_c3[17] = "COST_BAD"
    add_adv_file("DEF-016", "PM06", "TKT_SYN_BAD_016A..C", "downtime_hours,travel_cost_inr,parts_cost_inr", "Negative/non-numeric costs & downtime",
                 "PM06_SYNTHETIC_DEF016_bad_numerics.csv", rows_to_csv_bytes(p06_base_h, [r_c1, r_c2, r_c3]),
                 "PG_STAGE_ETL", "QUARANTINED (3 rows: negative downtime, negative travel cost, parse fail)")

    # DEF-017: Extreme >720h downtime warning in PM06 (loaded + WARNING quarantine log!)
    r_warn = list(p06_ok); r_warn[0] = "TKT_SYN_WARN_017"; r_warn[12] = "850.00"
    add_adv_file("DEF-017", "PM06", "TKT_SYN_WARN_017", "downtime_hours", "Outlier > 720h warning threshold",
                 "PM06_SYNTHETIC_DEF017_extreme_downtime_warn.csv", rows_to_csv_bytes(p06_base_h, [r_warn]),
                 "PG_STAGE_ETL", "ACCEPTED + WARNING IN staging.dq_quarantine (>720h threshold)")

    # DEF-018: Excessive string length (CF-01 customer_id >20, CF-03 wpol >20, unit_id >30)
    r_len1 = list(p01_ok); r_len1[0] = "EQ_SYN_BAD_018A"; r_len1[5] = "CUST_SYNTHETIC_LONG_00001"
    r_len2 = list(p01_ok); r_len2[0] = "EQ_SYNTHETIC_UNIT_IDENTIFIER_EXCEEDS_30"
    add_adv_file("DEF-018", "PM01", "EQ_SYN_BAD_018A..B", "customer_id,unit_id", "Excessive string length (CF-01 VARCHAR(20) / VARCHAR(30))",
                 "PM01_SYNTHETIC_DEF018_excess_length.csv", rows_to_csv_bytes(p01_base_h, [r_len1, r_len2]),
                 "PG_STAGE_ETL", "QUARANTINED (2 rows: exceeds DDL VARCHAR(20) & VARCHAR(30) limits)")

    # DEF-019: Unmapped category / enum values -> logged WARNING & mapped 'UNCLASSIFIED' cleanly
    r_unm_p01 = list(p01_ok); r_unm_p01[0] = "EQ_SYN_UNM_019"; r_unm_p01[5] = "CUST_0039"; r_unm_p01[6] = "Semiconductor_Unmapped"
    r_unm_p06 = list(p06_ok); r_unm_p06[0] = "TKT_SYN_UNM_019"; r_unm_p06[7] = "Audit_Call_Unmapped"; r_unm_p06[8] = "Chiller_Unmapped"
    add_adv_file("DEF-019", "PM01", "EQ_SYN_UNM_019", "client_segment", "Unmapped enum category fallback",
                 "PM01_SYNTHETIC_DEF019_unmapped_segment.csv", rows_to_csv_bytes(p01_base_h, [r_unm_p01]),
                 "PG_STAGE_ETL", "UNMAPPED LOGGED (WARNING in dq_quarantine; mapped to UNCLASSIFIED or rejected in strict mode)")
    add_adv_file("DEF-019B", "PM06", "TKT_SYN_UNM_019", "ticket_type,failure_mode", "Unmapped enum category fallback",
                 "PM06_SYNTHETIC_DEF019B_unmapped_enums.csv", rows_to_csv_bytes(p06_base_h, [r_unm_p06]),
                 "PG_STAGE_ETL", "UNMAPPED LOGGED (WARNING in dq_quarantine; mapped to UNCLASSIFIED)")

    # DEF-020: Invalid non-UTF-8 bytes & NUL byte CSV
    add_adv_file("DEF-020", "PM01", "FILE", "raw_bytes", "Encoding corruption (non-UTF-8 & NUL byte)",
                 "PM01_SYNTHETIC_DEF020_bad_encoding.csv", b"\xff\xfe\x80\x81unit_id,customer_id\n",
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (CP-02: UNREADABLE_OR_MALFORMED_FILE)")
    add_adv_file("DEF-020B", "PM01", "FILE", "raw_bytes", "NUL byte inside CSV",
                 "PM01_SYNTHETIC_DEF020B_nul_byte.csv", b"unit_id,customer_id\nEQ_SYN_1,CUST_0001\x00\n",
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (CP-02: MALFORMED_CSV_NUL_BYTE)")

    # DEF-021: Jagged CSV with unmapped extra cells
    bad_jagged = rows_to_csv_bytes(p06_base_h, [p06_ok]).decode("utf-8").rstrip("\n") + ",unexpected_extra_cell\n"
    add_adv_file("DEF-021", "PM06", "ROW_2", "extra_cells", "Delimiter / jagged extra column values",
                 "PM06_SYNTHETIC_DEF021_jagged_extra_cells.csv", bad_jagged.encode("utf-8"),
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (CP-02: UNMAPPED_EXTRA_CELLS)")

    # DEF-022: Corrupted XLSX archive
    add_adv_file("DEF-022", "PM05", "FILE", "xlsx_zip", "Corrupted Excel XML/ZIP archive",
                 "PM05_SYNTHETIC_DEF022_corrupt_archive.xlsx", b"NOT_A_VALID_XLSX_ZIP_PAYLOAD",
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (CP-02: CORRUPTED_XLSX_ARCHIVE)")

    # DEF-023: Duplicate case-colliding ZIP entry inside XLSX
    bio23 = io.BytesIO()
    with zipfile.ZipFile(bio23, "w") as zout:
        with zipfile.ZipFile(io.BytesIO(pm05_xlsx), "r") as zin:
            for item in zin.infolist():
                zout.writestr(item, zin.read(item.filename))
        zout.writestr("xl/worksheets/SHEET1.xml", b"<worksheet/>")
    add_adv_file("DEF-023", "PM05", "ZIP_ENTRY", "xl/worksheets/SHEET1.xml", "Duplicate XLSX ZIP entry",
                 "PM05_SYNTHETIC_DEF023_duplicate_zip_entry.xlsx", bio23.getvalue(),
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (CP-02: DUPLICATE_OR_AMBIGUOUS_ZIP_ENTRY)")

    # DEF-024: XLSX VBA macro part
    bio24 = io.BytesIO()
    with zipfile.ZipFile(bio24, "w") as zout:
        with zipfile.ZipFile(io.BytesIO(pm05_xlsx), "r") as zin:
            for item in zin.infolist():
                zout.writestr(item, zin.read(item.filename))
        zout.writestr("xl/vbaProject.bin", b"SYNTHETIC_MACRO_BINARY_PLACEHOLDER")
    add_adv_file("DEF-024", "PM05", "ZIP_ENTRY", "xl/vbaProject.bin", "Unsafe XLSX macro payload",
                 "PM05_SYNTHETIC_DEF024_macro_vba.xlsx", bio24.getvalue(),
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (CP-02: UNSUPPORTED_XLSX_MACRO_OR_EMBEDDED_CONTENT)")

    # DEF-025: Artificial email & mobile in PM06 resolution_summary
    r_p1 = list(p06_ok); r_p1[0] = "TKT_SYN_PII_025"; r_p1[19] = "Call synthetic.user@example.invalid or +91-9000000001 for site pass."
    add_adv_file("DEF-025", "PM06", "TKT_SYN_PII_025", "resolution_summary", "Synthetic PII email & mobile",
                 "PM06_SYNTHETIC_DEF025_email_mobile_pii.csv", rows_to_csv_bytes(p06_base_h, [r_p1]),
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (ANON-04 EMBEDDED_EMAIL + ANON-02 EMBEDDED_INDIAN_MOBILE)")

    # DEF-026: Artificial PAN, GSTIN, Aadhaar, IFSC in PM06 resolution_summary
    r_p2 = list(p06_ok); r_p2[0] = "TKT_SYN_PII_026"; r_p2[19] = "Ref PAN ABCDE1234F GSTIN 27ABCDE1234F1Z5 Aadhaar 2345 6789 0123 IFSC HDFC0001234"
    add_adv_file("DEF-026", "PM06", "TKT_SYN_PII_026", "resolution_summary", "Synthetic PII PAN/GSTIN/Aadhaar/IFSC",
                 "PM06_SYNTHETIC_DEF026_ids_pii.csv", rows_to_csv_bytes(p06_base_h, [r_p2]),
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (ANON-02 PAN, GSTIN, AADHAAR, IFSC)")

    # DEF-027: Geo PIN code + unmasked customer_id
    r_p3 = list(p01_ok); r_p3[0] = "EQ_SYN_PII_027"; r_p3[5] = "ACME_UNMASKED_01"; r_p3[8] = "Maharashtra 422011"
    add_adv_file("DEF-027", "PM01", "EQ_SYN_PII_027", "customer_id,state_or_country", "Unmasked customer surrogate & embedded PIN",
                 "PM01_SYNTHETIC_DEF027_bad_cust_and_pin.csv", rows_to_csv_bytes(p01_base_h, [r_p3]),
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (ANON-01 INVALID_CUSTOMER_SURROGATE + ANON-02 EMBEDDED_PINCODE)")

    # DEF-028: Invalid inline engineer_id surrogate in PM06 (CF-05)
    r_eng = list(p06_ok); r_eng[0] = "TKT_SYN_PII_028"; r_eng[18] = "EMP_RAW_404"
    add_adv_file("DEF-028", "PM06", "TKT_SYN_PII_028", "engineer_id", "Unmasked inline engineer surrogate (ANON-03 / CF-05)",
                 "PM06_SYNTHETIC_DEF028_bad_engineer_id.csv", rows_to_csv_bytes(p06_base_h, [r_eng]),
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (ANON-03: INVALID_ENGINEER_SURROGATE)")

    # DEF-029: Non-APE entity tokens (APT & Aureole Pharma Tech)
    r_ent = list(p01_ok); r_ent[0] = "EQ_SYN_ENT_029"; r_ent[-1] = "APT"; r_ent[7] = "Aureole Pharma Tech West"
    add_adv_file("DEF-029", "PM01", "EQ_SYN_ENT_029", "target_entity,region", "Non-APE entity contamination (ANON-05)",
                 "PM01_SYNTHETIC_DEF029_non_ape_entity.csv", rows_to_csv_bytes(p01_base_h, [r_ent]),
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (ANON-05: NON_APE_ENTITY_CODE & NON_APE_ENTITY_REFERENCE)")

    # DEF-030: Encrypted PDF
    add_adv_file("DEF-030", "PM04", "DOC_DEF030", "pdf_trailer", "Encrypted PDF documentary file",
                 "PM04_SYNTHETIC_DEF030_encrypted.pdf", build_pdf_bytes(["SYNTHETIC TEST DOCUMENT - ENCRYPTED"], encrypted=True),
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (CP-02: UNSCANNABLE_OR_ENCRYPTED_PDF)")

    # DEF-031: Unsupported PDF filter LZWDecode
    add_adv_file("DEF-031", "PM04", "DOC_DEF031", "pdf_filter", "Unsupported PDF LZWDecode filter",
                 "PM04_SYNTHETIC_DEF031_lzw_filter.pdf", build_pdf_bytes([], lzw_filter=True),
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (CP-02: UNSUPPORTED_PDF_FILTER)")

    # DEF-032: Empty PDF & hex-encoded PII PDF
    add_adv_file("DEF-032", "PM04", "DOC_DEF032", "pdf_text", "Empty unreadable PDF (fail-closed)",
                 "PM04_SYNTHETIC_DEF032_empty.pdf", build_pdf_bytes([], empty_text=True),
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (CP-02: NO_EXTRACTABLE_PDF_TEXT_FAIL_CLOSED)")
    add_adv_file("DEF-032B", "PM04", "DOC_DEF032B", "pdf_hex", "Hex-encoded synthetic email PII inside PDF",
                 "PM04_SYNTHETIC_DEF032B_hex_pii.pdf", build_pdf_hex_email_bytes("SYNTHETIC TEST DOCUMENT leak@example.invalid"),
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (ANON-04: EMBEDDED_EMAIL)")

    # DEF-033: PM04 TXT NUL byte & PII leak
    add_adv_file("DEF-033", "PM04", "DOC_DEF033", "txt_bytes", "Corrupted TXT with NUL byte",
                 "PM04_SYNTHETIC_DEF033_nul.txt", b"SYNTHETIC TEST DOCUMENT\x00\n",
                 "SLICE3_GATEKEEPER", "FAIL_PII_REJECTED (CP-02: MALFORMED_TEXT_NUL_BYTE)")

    # DEF-034: Unapproved PM11 & PM12 scope enforcement (even with SCR token)
    add_adv_file("DEF-034", "PM11", "SCOPE_PM11", "dataset_id", "Unapproved PM11 scope violation",
                 "PM11_SYNTHETIC_DEF034_unapproved_pm11.csv", b"ticket_id,engineer_id\nTKT_SYN_0001,ENG_0001\n",
                 "SLICE3_SCOPE", "REJECTED_CONTRACT (CP-01: UNAPPROVED_DATASET_SCOPE)", dataset_override="PM11")
    add_adv_file("DEF-034B", "PM12", "SCOPE_PM12", "dataset_id", "Unapproved PM12 scope violation (even with SCR)",
                 "PM12_SYNTHETIC_DEF034B_unapproved_pm12.csv", b"ticket_id,part_sku\nTKT_SYN_0001,SKU_01\n",
                 "SLICE3_SCOPE", "REJECTED_CONTRACT (CP-01: UNAPPROVED_DATASET_SCOPE)", dataset_override="PM12")

    # DEF-035: Containment / checksum negative manifest
    bad_manifest = {
        "batch_id": "BATCH_20261205_999",
        "dataset_id": "PM01",
        "file_format": "CSV",
        "original_filename": "PM01_SYNTHETIC_VALID.csv",
        "file_relpath": "02_Valid_Datasets/PM01_SYNTHETIC_VALID.csv",
        "raw_storage_relpath": "data/raw/BATCH_20261205_999/PM01_SYNTHETIC_VALID.csv",
        "sha256_checksum": "0" * 64,
        "file_size_bytes": len(pm01_csv),
        "target_entity_code": "APE",
        "source_system_tag": "SYNTH_TEST",
        "mc06_release_ref": mc06_ref,
        "received_date": "2026-12-05",
        "data_classification": "SYNTHETIC_FIXTURE",
    }
    bad_man_path = adv_dir / "PM01_SYNTHETIC_DEF035_bad_manifest.json"
    bad_man_path.write_text(json.dumps(bad_manifest, indent=2), encoding="utf-8")
    defects.append({
        "defect_id": "DEF-035",
        "pm_source": "PM01",
        "record_id": "MANIFEST",
        "field": "base_dir/sha256",
        "defect_category": "External base_dir containment & checksum tamper",
        "file": str(bad_man_path.relative_to(ROOT)).replace("\\", "/"),
        "dataset_scan_id": "PM01",
        "ext": "json",
        "sha256": sha256_bytes(bad_man_path.read_bytes()),
        "expected_layer": "SLICE3_CLI_CONTAINMENT",
        "expected_outcome": "EXIT 3 REJECTED_CONTRACT_OR_RECEIPT (PATH_SECURITY_REJECTED)",
        "actual_outcome": "PENDING_EXECUTION",
        "result": "PENDING",
    })

    # DEF-036: SQL staging mass-balance, delete immutability & RBAC check
    defects.append({
        "defect_id": "DEF-036",
        "pm_source": "STAGING/RBAC",
        "record_id": "PG_CONSTRAINTS",
        "field": "mass_balance / DELETE / ape_bi_reader",
        "defect_category": "SQL mass-balance, audit DELETE lock & RBAC privilege boundary",
        "file": "03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql",
        "dataset_scan_id": "SQL",
        "ext": "sql",
        "sha256": "N/A_DB_CONSTRAINT",
        "expected_layer": "PG_STAGING_RBAC",
        "expected_outcome": "REJECTED (chk_stg_batch_mass_balance, trg_90_quar_prevent_delete, 42501 permission denied)",
        "actual_outcome": "PENDING_EXECUTION",
        "result": "PENDING",
    })

    # Write inventory & defect register & expected results
    (ROOT / "05_Expected_Results" / "Dataset_Inventory.json").write_text(
        json.dumps(inventory, indent=2), encoding="utf-8"
    )
    (ROOT / "05_Expected_Results" / "Expected_Outcomes.json").write_text(
        json.dumps({
            "classification": "WORKSTREAM A - SYNTHETIC STAGE 3B DRY RUN",
            "valid_row_targets": {
                "customer_reference": 40,
                "warranty_reference": 18,
                "equipment_master": 120,
                "equipment_null_install_date": 20,
                "amc_contracts": 64,
                "amc_active_overlap_units": 2,
                "service_tickets": 180,
                "service_ticket_child_rows": 10,
                "service_ticket_open_rows": 12,
                "pm04_documentary_files": 18,
            },
            "defect_count": len(defects),
        }, indent=2),
        encoding="utf-8",
    )

    reg_csv = ROOT / "04_Defect_Register" / "Defect_Register.csv"
    with reg_csv.open("w", newline="", encoding="utf-8") as fh:
        cols = [
            "defect_id", "pm_source", "record_id", "field", "defect_category",
            "expected_layer", "expected_outcome", "actual_outcome", "result",
            "file", "dataset_scan_id", "ext", "sha256",
        ]
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(defects)

    md_lines = [
        "# Workstream A — Synthetic Stage 3B Defect Register",
        "",
        "**Classification:** `WORKSTREAM A — SYNTHETIC STAGE 3B DRY RUN`",
        f"**Total Registered Test Defects:** `{len(defects)}`",
        "",
        "| Defect ID | PM Source | Record ID | Field | Defect Category | Expected Outcome | Actual Outcome | Result |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for d in defects:
        md_lines.append(
            f"| `{d['defect_id']}` | `{d['pm_source']}` | `{d['record_id']}` | `{d['field']}` | {d['defect_category']} | {d['expected_outcome']} | {d['actual_outcome']} | `{d['result']}` |"
        )
    (ROOT / "04_Defect_Register" / "Defect_Register.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"GENERATED {len(inventory)} valid bundle artifacts, 18 PM04 documentary files, {len(defects)} defect cases.")


if __name__ == "__main__":
    main()
