"""
Repeatable Read-Only Automated QA Validator for AureoleBI Batch 4, Slice 4 (DEC-023).

Verifies structural, schema, RBAC, traceability, and governance compliance across:
- 03_Database_Architecture/Documentation/Batch4_Slice4_KPI_Spec_Registry.json
- 03_Database_Architecture/Documentation/Batch4_Slice4_PreValidation_KPI_Specification.md
- 03_Database_Architecture/SQL/03_PreValidation_KPI_Reconciliation_Contracts.sql

Strictly read-only on repository baselines; exits non-zero (1) on any failure with
actionable diagnostic messages. Run `--self-test` to execute synthetic negative
mutation tests verifying every governance/schema failure guard fires accurately.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple

import openpyxl

ROOT = Path(__file__).resolve().parents[2]
SPEC_MD = ROOT / "03_Database_Architecture" / "Documentation" / "Batch4_Slice4_PreValidation_KPI_Specification.md"
SPEC_JSON = ROOT / "03_Database_Architecture" / "Documentation" / "Batch4_Slice4_KPI_Spec_Registry.json"
SQL_CONTRACTS = ROOT / "03_Database_Architecture" / "SQL" / "03_PreValidation_KPI_Reconciliation_Contracts.sql"

DDL_V2_SQL = ROOT / "03_Database_Architecture" / "SQL" / "Database_Schema.sql"
SLICE2_SQL = ROOT / "03_Database_Architecture" / "SQL" / "02_Staging_and_RBAC_Extensions.sql"
SLICE3_CONTRACTS_PY = ROOT / "scripts" / "ingestion" / "contracts.py"
WB05 = ROOT / "02_Business_Problems_and_Requirements" / "05_Comprehensive_Business_Requirements_Catalogue.xlsx"
WB06 = ROOT / "03_Data_Requirements" / "06_Enterprise_Data_Source_Inventory.xlsx"
WB07 = ROOT / "03_Data_Requirements" / "07_Field_Level_Data_Requirements.xlsx"
DD_XLSX = ROOT / "03_Database_Architecture" / "Data_Dictionary" / "Data_Dictionary.xlsx"

PROTECTED_BASELINES: Dict[Path, str] = {
    ROOT / "01_Requirements_and_Stakeholders" / "01_Company_Research_and_Evidence_Report.md":
        "b006f1595ac5147a5adf1753efd002749c7dfba1fbc0927962ad35459a9f7407",
    ROOT / "01_Requirements_and_Stakeholders" / "02_Simulated_Stakeholder_Personas.md":
        "1f14347ddb849d02dc2bf1b54aeb3e3cfa40e9596fcf3523456d0bbb7ec34711",
    ROOT / "01_Requirements_and_Stakeholders" / "03_Simulated_Stakeholder_Consultation_Records.md":
        "09f55ee9752ed7805e172724da09a472de9050614351e0e21771874fb31d37d0",
    ROOT / "01_Requirements_and_Stakeholders" / "16_Executive_Requirements_Summary.md":
        "6612fef7976b46d07343b5188fd041b6c61313cf17edafef78cf4b9533439644",
    ROOT / "02_Business_Problems_and_Requirements" / "04_Business_Problem_and_Opportunity_Register.xlsx":
        "88ac864be1a21e4caed62390f7a6e1f7f3d7ad317e80164965019b7da544e843",
    WB05:
        "da2bf298a7fa136a72553ffb584892b0c8f2af3cc03615f89aedf268f26f3efb",
    WB06:
        "e2eb1bef76a45e1495af0fe53120be5593502f1a054b13e70ccb986c7c8984bb",
    WB07:
        "8f392ac577e91d39ad2e5090979920b29b96704ff0810b3c2462a5730da9043d",
    DDL_V2_SQL:
        "75f157612e691ed7628110b46ecc6573f39184f077b0804162c634c6f543bf82",
    DD_XLSX:
        "c0f4f1350672560a3bfeef67dc975d11f685ee407336beaf84f1473275c73b66",
}

SLICE2_EXPECTED_SHA256 = "798fceccec5f785a34023cd2a2d462f0b2bde42275e7a9bdf3893866b5fedd09"

EXPECTED_KPI_IDS = [f"REQ-KPI-{i:02d}" for i in range(1, 10)]
EXPECTED_EPISTEMIC_STATUSES = {
    "REQ-KPI-01": "PROPOSED — TECHNICAL SPEC ONLY",
    "REQ-KPI-02": "PROPOSED — TECHNICAL SPEC ONLY",
    "REQ-KPI-03": "BLOCKED — PENDING DEFINITION",
    "REQ-KPI-04": "PROPOSED — TECHNICAL SPEC ONLY",
    "REQ-KPI-05": "PROPOSED — TECHNICAL SPEC ONLY",
    "REQ-KPI-06": "PROPOSED — TECHNICAL SPEC ONLY",
    "REQ-KPI-07": "PROPOSED — TECHNICAL SPEC ONLY",
    "REQ-KPI-08": "PROPOSED — TECHNICAL SPEC ONLY",
    "REQ-KPI-09": "CONDITIONAL TIER 2",
}

FORBIDDEN_SQL_UNIMPLEMENTED_OBJECTS = {
    "plc_cycle_logs",
    "amc_master_agreements",
    "attribution_group",
    "is_external_utility",
    "assignment_count",
    "parts_line_count",
    "first_response_hours",
    "resolution_hours_mttr",
    "v_equipment_coverage",
    "aureole_synth",
}


class QARunner:
    """Collects actionable pass/fail assertions without aborting early."""

    def __init__(self) -> None:
        self.passes: List[str] = []
        self.failures: List[str] = []

    def check(self, cond: bool, name: str, detail: str = "") -> None:
        if cond:
            self.passes.append(f"[PASS] {name}" + (f": {detail}" if detail else ""))
        else:
            self.failures.append(f"[FAIL] {name}" + (f": {detail}" if detail else ""))

    def report(self, quiet: bool = False) -> int:
        if not quiet:
            for ln in self.passes:
                print(ln)
            if self.failures:
                print("\n--- FAILURES ---")
                for ln in self.failures:
                    print(ln)
            print(f"\nSUMMARY: passed={len(self.passes)}, failed={len(self.failures)}")
        return 1 if self.failures else 0


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_ddl_v2_and_slice2(ddl_text: str, slice2_text: str) -> Dict[str, Any]:
    """Extracts authoritative table/view columns and Slice 2 ape_bi_reader SELECT grants."""
    objects: Dict[str, Set[str]] = {}

    # Parse CREATE TABLE ape_service.* (14 tables)
    for m in re.finditer(r"CREATE TABLE(?:\s+IF NOT EXISTS)?\s+(ape_service\.[a-z_]+)\s*\((.*?)\n\);", ddl_text, re.DOTALL):
        fqname = m.group(1)
        cols: Set[str] = set()
        for raw_ln in m.group(2).splitlines():
            s = re.sub(r"--.*", "", raw_ln).strip()
            if not s or re.match(r"^(CONSTRAINT|PRIMARY\s+KEY|FOREIGN\s+KEY|UNIQUE|CHECK|REFERENCES|\))", s, re.I):
                continue
            cm = re.match(
                r"^([a-z_][a-z0-9_]*)\s+(?:VARCHAR|SMALLINT|INTEGER|BIGINT|BIGSERIAL|BOOLEAN|DATE|TIMESTAMPTZ|TEXT|NUMERIC)\b",
                s,
                re.I,
            )
            if cm:
                cols.add(cm.group(1))
        objects[fqname] = cols

    # Parse CREATE OR REPLACE VIEW ape_service.* (2 views)
    for m in re.finditer(
        r"CREATE OR REPLACE VIEW\s+(ape_service\.[a-z_]+)\s+AS\s+WITH.*?\)\s*SELECT\s+(.*?)\s+FROM\s+",
        ddl_text,
        re.DOTALL | re.I,
    ):
        fqname = m.group(1)
        sel = m.group(2)
        items: List[str] = []
        depth = 0
        buf: List[str] = []
        for ch in sel:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            if ch == "," and depth == 0:
                items.append(re.sub(r"--.*", "", "".join(buf)).strip())
                buf = []
            else:
                buf.append(ch)
        if buf:
            items.append(re.sub(r"--.*", "", "".join(buf)).strip())
        vcols: Set[str] = set()
        for it in items:
            am = re.search(r"\bAS\s+([a-z_][a-z0-9_]*)\s*$", it, re.I)
            if am:
                vcols.add(am.group(1))
            else:
                cm = re.search(r"([a-z_][a-z0-9_]*)\s*$", it, re.I)
                if cm:
                    vcols.add(cm.group(1))
        objects[fqname] = vcols

    # Parse Slice 2 staging tables from CREATE TABLE blocks (exact columns)
    for tname in ("staging.ingestion_batch_log", "staging.dq_quarantine"):
        m_tbl = re.search(
            rf"CREATE TABLE\s+{re.escape(tname)}\s*\((.*?)\n\s*\)\s*\n\s*\$ddl\$;",
            slice2_text,
            re.DOTALL,
        )
        cols: Set[str] = set()
        if m_tbl:
            for raw_ln in m_tbl.group(1).splitlines():
                s = re.sub(r"--.*", "", raw_ln).strip()
                if not s or re.match(r"^(CONSTRAINT|PRIMARY|UNIQUE|FOREIGN|CHECK)", s, re.I):
                    continue
                cm = re.match(
                    r"^([a-z_][a-z0-9_]*)\s+(?:VARCHAR|CHAR|INTEGER|BIGINT|BIGSERIAL|BOOLEAN|JSONB|TIMESTAMPTZ|TEXT)\b",
                    s,
                    re.I,
                )
                if cm:
                    cols.add(cm.group(1))
        objects[tname] = cols

    # Parse exact ape_bi_reader SELECT grants from Slice 2 (never cross preceding TO ape_etl_writer block)
    bi_section_idx = slice2_text.find("GRANT USAGE ON SCHEMA ape_service TO ape_bi_reader;")
    bi_grant_match = (
        re.search(
            r"GRANT SELECT ON TABLE\s+(.*?)\s+TO ape_bi_reader;",
            slice2_text[bi_section_idx:],
            re.DOTALL,
        )
        if bi_section_idx != -1
        else None
    )
    bi_reader_objects: Set[str] = set()
    if bi_grant_match:
        for tok in re.findall(r"(ape_service\.[a-z_]+|staging\.[a-z_]+)", bi_grant_match.group(1)):
            bi_reader_objects.add(tok)

    etl_writer_objects = set(objects.keys())
    return {
        "objects": objects,
        "bi_reader_objects": bi_reader_objects,
        "etl_writer_objects": etl_writer_objects,
    }


def load_workbook_catalog() -> Dict[str, Any]:
    """Loads ground-truth IDs and metadata from protected Batch 2/3 workbooks."""
    wb05 = openpyxl.load_workbook(WB05, data_only=True)
    kpi_rows: Dict[str, Dict[str, str]] = {}
    ws_kpi = wb05["KPI_Requirements"]
    for r in range(6, ws_kpi.max_row + 1):
        kid = ws_kpi.cell(r, 1).value
        if kid:
            kpi_rows[str(kid).strip()] = {
                "priority": str(ws_kpi.cell(r, 10).value or "").strip(),
                "evidence_class": str(ws_kpi.cell(r, 7).value or "").strip(),
                "approval": str(ws_kpi.cell(r, 16).value or "").strip(),
                "statement": str(ws_kpi.cell(r, 2).value or "").strip(),
                "acceptance": str(ws_kpi.cell(r, 11).value or "").strip(),
            }

    all_reqs: Set[str] = set()
    for sn in (
        "Functional_Requirements",
        "Non_Functional_Requirements",
        "Business_Requirements",
        "Data_Requirements",
        "KPI_Requirements",
        "Security_and_Governance",
    ):
        ws = wb05[sn]
        for r in range(6, ws.max_row + 1):
            val = ws.cell(r, 1).value
            if val and str(val).startswith("REQ-"):
                all_reqs.add(str(val).strip())

    # Batch 1 simulated REQ-SIM-* preserved inside Acceptance_Criteria
    ws_ac = wb05["Acceptance_Criteria"]
    for r in range(6, ws_ac.max_row + 1):
        val = ws_ac.cell(r, 2).value
        if val and str(val).startswith("REQ-"):
            all_reqs.add(str(val).strip())

    oq_ids: Set[str] = set()
    ws_oq = wb05["Open_Questions"]
    for r in range(6, ws_oq.max_row + 1):
        val = ws_oq.cell(r, 1).value
        if val and str(val).startswith("OQ-"):
            oq_ids.add(str(val).strip())

    wb06 = openpyxl.load_workbook(WB06, data_only=True)
    src_ids: Set[str] = set()
    ws_src = wb06["Source_Inventory"]
    for r in range(6, ws_src.max_row + 1):
        val = ws_src.cell(r, 1).value
        if val and str(val).startswith("SRC-"):
            src_ids.add(str(val).strip())

    active_smap_ids: Set[str] = set()
    ws_smap = wb06["Source_to_Requirement_Mapping"]
    for r in range(6, ws_smap.max_row + 1):
        sid = str(ws_smap.cell(r, 1).value or "").strip()
        if sid.startswith("SMAP-"):
            if sid in ("SMAP-123", "SMAP-125"):
                continue
            active_smap_ids.add(sid)

    wb07 = openpyxl.load_workbook(WB07, data_only=True)
    fld_ids: Set[str] = set()
    ws_fld = wb07["Field_Requirements"]
    for r in range(6, ws_fld.max_row + 1):
        fid = ws_fld.cell(r, 1).value
        if fid and str(fid).startswith("FLD-"):
            fld_ids.add(str(fid).strip())

    vr_ids: Set[str] = set()
    ws_vr = wb07["Data_Validation_Rules"]
    for r in range(6, ws_vr.max_row + 1):
        vid = ws_vr.cell(r, 1).value
        if vid and str(vid).startswith("VR-"):
            vr_ids.add(str(vid).strip())

    ext_info: Dict[str, str] = {}
    ws_ext = wb07["Proposed_Schema_Extensions"]
    for r in range(6, ws_ext.max_row + 1):
        eid = ws_ext.cell(r, 1).value
        if eid and str(eid).startswith("EXT-"):
            ext_info[str(eid).strip()] = str(ws_ext.cell(r, 6).value or "").strip()

    return {
        "kpi_rows": kpi_rows,
        "all_reqs": all_reqs,
        "oq_ids": oq_ids,
        "src_ids": src_ids,
        "active_smap_ids": active_smap_ids,
        "fld_ids": fld_ids,
        "vr_ids": vr_ids,
        "ext_info": ext_info,
    }


def strip_sql_comments_and_strings(sql_text: str) -> Tuple[str, str]:
    """Returns (sql_without_comments, sql_without_comments_or_literals)."""
    no_block = re.sub(r"/\*.*?\*/", " ", sql_text, flags=re.DOTALL)
    no_comments = "\n".join(re.sub(r"--.*", "", ln) for ln in no_block.splitlines())
    no_literals = re.sub(r"'(?:''|[^'])*'", "''", no_comments)
    return no_comments, no_literals


def split_sql_contracts(sql_text: str) -> List[Dict[str, str]]:
    """Splits 03_PreValidation_KPI_Reconciliation_Contracts.sql by `-- CONTRACT:` blocks."""
    lines = sql_text.splitlines()
    blocks: List[Dict[str, str]] = []
    current_header: List[str] = []
    current_body: List[str] = []
    current_id: Optional[str] = None
    in_header = False

    def flush() -> None:
        if current_id is not None:
            blocks.append(
                {
                    "contract_id": current_id,
                    "header": "\n".join(current_header),
                    "body": "\n".join(current_body),
                }
            )

    for ln in lines:
        m = re.match(r"^--\s*CONTRACT:\s*(.+?)\s*$", ln)
        if m:
            flush()
            current_id = m.group(1)
            current_header = [ln]
            current_body = []
            in_header = True
            continue
        if current_id is None:
            continue
        if in_header:
            if ln.startswith("--"):
                current_header.append(ln)
                if re.match(r"^--\s*-{10,}", ln) and len(current_header) > 1:
                    in_header = False
            else:
                in_header = False
                current_body.append(ln)
        else:
            # Skip dashed separator above next contract
            if re.match(r"^--\s*-{10,}\s*$", ln):
                continue
            current_body.append(ln)

    flush()
    return blocks


def extract_sql_statements(body: str) -> List[str]:
    """Extracts semicolon-terminated SQL statements ignoring pure comments."""
    no_comments, _ = strip_sql_comments_and_strings(body)
    stmts = [s.strip() for s in no_comments.split(";") if s.strip()]
    return stmts


def validate_sql_contract_block(
    stmt: str,
    ddl_objects: Dict[str, Set[str]],
) -> Tuple[List[str], Set[str]]:
    """Checks table/view existence, qualified alias.column validity, and returns referenced schema objects."""
    errors: List[str] = []
    referenced_objects: Set[str] = set()
    _, clean_stmt = strip_sql_comments_and_strings(stmt)

    # Identify CTE names defined in WITH ... so alias lookups ignore CTE names
    cte_names: Set[str] = {
        m.group(1).lower()
        for m in re.finditer(r"(?:\bWITH|,)\s*([a-z_][a-z0-9_]*)\s+AS\s*\(", clean_stmt, re.I)
    }

    # Build alias -> schema.table mapping
    alias_to_obj: Dict[str, str] = {}
    for m in re.finditer(
        r"\b(?:FROM|JOIN)\s+((?:ape_service|staging)\.[a-z_][a-z0-9_]*)(?:\s+(?:AS\s+)?([a-z_][a-z0-9_]*))?\b",
        clean_stmt,
        re.I,
    ):
        fqname = m.group(1).lower()
        alias = m.group(2).lower() if m.group(2) else None
        referenced_objects.add(fqname)
        if fqname not in ddl_objects:
            errors.append(f"Unknown table/view '{fqname}' (not in Database_Schema.sql v2.0 or Slice 2 SQL)")
            continue
        if alias and alias.upper() not in {
            "ON", "WHERE", "GROUP", "ORDER", "LEFT", "RIGHT", "INNER", "FULL", "CROSS", "JOIN", "UNION", "LIMIT",
        }:
            alias_to_obj[alias] = fqname
        else:
            alias_to_obj[fqname.split(".")[1]] = fqname

    # Also catch unqualified schemas or CTE-only / wrong schemas
    for m in re.finditer(r"\b(?:FROM|JOIN)\s+([a-z_][a-z0-9_]*\.[a-z_][a-z0-9_]*)\b", clean_stmt, re.I):
        fqname = m.group(1).lower()
        if not (fqname.startswith("ape_service.") or fqname.startswith("staging.")):
            errors.append(f"Disallowed schema reference '{fqname}' (Track 1 permits ape_service.* and Slice 2 staging.* only)")
        elif fqname not in ddl_objects:
            errors.append(f"Unknown schema object '{fqname}'")

    # Validate every <alias>.<column> reference where <alias> maps to an authoritative table/view
    for m in re.finditer(r"\b([a-z_][a-z0-9_]*)\.([a-z_][a-z0-9_]*)\b", clean_stmt):
        left, right = m.group(1).lower(), m.group(2).lower()
        if left in ("ape_service", "staging"):
            continue  # schema.object already validated
        if left in cte_names:
            continue
        if left in alias_to_obj:
            fqname = alias_to_obj[left]
            if fqname in ddl_objects and right not in ddl_objects[fqname]:
                errors.append(f"Invented/non-existent column '{left}.{right}' -> resolved '{fqname}' has columns {sorted(ddl_objects[fqname])}")

    return errors, referenced_objects


def run_validation(
    runner: QARunner,
    registry: Dict[str, Any],
    spec_md_text: str,
    sql_text: str,
    schema_info: Dict[str, Any],
    wb_catalog: Dict[str, Any],
    check_files_and_hashes: bool = True,
) -> None:
    """Executes all Slice 4 validation checks against parsed artifacts."""
    if check_files_and_hashes:
        for p in (SPEC_MD, SPEC_JSON, SQL_CONTRACTS):
            runner.check(p.exists(), f"Slice 4 artifact exists: {p.relative_to(ROOT)}")
        runner.check(not (ROOT / "04_Batch_4").exists(), "No prohibited 04_Batch_4/ directory exists")
        for path, expected_hash in PROTECTED_BASELINES.items():
            actual = sha256_file(path)
            runner.check(
                actual == expected_hash,
                f"Protected baseline untouched: {path.relative_to(ROOT)}",
                f"expected={expected_hash[:16]}..., actual={actual[:16]}...",
            )
        runner.check(
            sha256_file(SLICE2_SQL) == SLICE2_EXPECTED_SHA256,
            "Slice 2 staging/RBAC SQL remains untouched",
            f"sha256={sha256_file(SLICE2_SQL)[:16]}...",
        )
        contracts_py_txt = SLICE3_CONTRACTS_PY.read_text(encoding="utf-8")
        runner.check(
            "SCR_AUTHORIZATION_ENABLED: bool = False" in contracts_py_txt
            and "PM12" in contracts_py_txt,
            "Slice 3 gatekeeper maintains SCR_AUTHORIZATION_ENABLED = False",
        )

    ddl_objects: Dict[str, Set[str]] = schema_info["objects"]
    bi_reader_objects: Set[str] = schema_info["bi_reader_objects"]
    runner.check(
        len([k for k in ddl_objects if k.startswith("ape_service.")]) == 16
        and len(ddl_objects.get("ape_service.v_ticket_cost_summary", set())) == 22
        and len(ddl_objects.get("ape_service.v_equipment_amc_status", set())) == 17
        and len(ddl_objects.get("staging.ingestion_batch_log", set())) == 21
        and len(ddl_objects.get("staging.dq_quarantine", set())) == 14,
        "Parsed base schema (14 tables + 2 views [22/17 cols]) and Slice 2 staging (21/14 cols)",
    )

    # 1. Registry metadata & zero approved KPIs
    meta = registry.get("metadata", {})
    runner.check(meta.get("management_approved_kpis") == 0, "Registry records management_approved_kpis == 0", f"actual={meta.get('management_approved_kpis')}")
    runner.check(meta.get("total_kpis") == 9, "Registry records total_kpis == 9", f"actual={meta.get('total_kpis')}")
    runner.check(
        set(meta.get("retired_smap_ids_excluded", [])) == {"SMAP-123", "SMAP-125"},
        "Registry explicitly marks SMAP-123 and SMAP-125 retired/excluded",
    )

    # 2. Check all 9 KPIs present & parity with 05!KPI_Requirements
    kpis: List[Dict[str, Any]] = registry.get("kpis", [])
    actual_ids = [k.get("kpi_id") for k in kpis]
    runner.check(actual_ids == EXPECTED_KPI_IDS, "Exactly 9 KPIs present in exact order REQ-KPI-01..REQ-KPI-09", f"actual={actual_ids}")

    kpi_map: Dict[str, Dict[str, Any]] = {k["kpi_id"]: k for k in kpis if "kpi_id" in k}
    wb05_kpis = wb_catalog["kpi_rows"]
    for kid in EXPECTED_KPI_IDS:
        entry = kpi_map.get(kid, {})
        wb_entry = wb05_kpis.get(kid, {})
        runner.check(
            entry.get("priority") == wb_entry.get("priority")
            and entry.get("evidence_class") == wb_entry.get("evidence_class")
            and "PENDING" in wb_entry.get("approval", ""),
            f"{kid} matches 05!KPI_Requirements priority, evidence class & 0 approval",
            f"prio={entry.get('priority')}, ev={entry.get('evidence_class')}",
        )
        exp_st = EXPECTED_EPISTEMIC_STATUSES[kid]
        act_st = entry.get("epistemic_status")
        runner.check(
            act_st == exp_st and act_st != "MANAGEMENT APPROVED",
            f"{kid} preserves required epistemic status '{exp_st}'",
            f"actual={act_st!r}",
        )
        # Validate Markdown section exists for this KPI with its exact status
        md_heading_ok = bool(re.search(rf"^###\s+4\.\d\s+`?{re.escape(kid)}`?\b", spec_md_text, re.M))
        runner.check(md_heading_ok and exp_st in spec_md_text, f"Markdown Spec documents {kid} section & epistemic status")

        # Validate every declared table & column dependency against parsed DDL / Slice 2
        deps = entry.get("dependencies", {})
        bad_deps: List[str] = []
        for obj_name, cols in deps.items():
            if obj_name not in ddl_objects:
                bad_deps.append(f"unknown object '{obj_name}'")
                continue
            for col in cols:
                if col not in ddl_objects[obj_name]:
                    bad_deps.append(f"unknown column '{obj_name}.{col}'")
        runner.check(not bad_deps, f"{kid} declared dependencies exist in DDL v2.0 / Slice 2 SQL", f"errors={bad_deps}")

        # Validate FLD, VR, REQ, SMAP, SRC traceability IDs
        tr = entry.get("traceability", {})
        bad_flds = [f for f in tr.get("fld_ids", []) if f not in wb_catalog["fld_ids"]]
        bad_vrs = [v for v in tr.get("vr_ids", []) if v not in wb_catalog["vr_ids"]]
        bad_reqs = [r for r in tr.get("upstream_reqs", []) if r not in wb_catalog["all_reqs"]]
        bad_srcs = [s for s in tr.get("source_ids", []) if s not in wb_catalog["src_ids"]]
        retired_hit = [s for s in tr.get("smap_ids", []) if s in ("SMAP-123", "SMAP-125")]
        bad_smaps = [s for s in tr.get("smap_ids", []) if s not in wb_catalog["active_smap_ids"]]
        runner.check(
            bool(tr.get("fld_ids")) and not bad_flds,
            f"{kid} FLD-* references valid ({len(tr.get('fld_ids', []))} fields)",
            f"invalid={bad_flds}",
        )
        runner.check(
            bool(tr.get("vr_ids")) and not bad_vrs,
            f"{kid} VR-* references valid ({len(tr.get('vr_ids', []))} rules)",
            f"invalid={bad_vrs}",
        )
        runner.check(
            bool(tr.get("upstream_reqs")) and not bad_reqs,
            f"{kid} REQ-* traceability valid",
            f"invalid={bad_reqs}",
        )
        runner.check(
            bool(tr.get("smap_ids")) and not retired_hit and not bad_smaps and not bad_srcs,
            f"{kid} SRC/SMAP traceability valid & SMAP-123/125 excluded",
            f"retired={retired_hit}, bad_smap={bad_smaps}, bad_src={bad_srcs}",
        )

    # 3. Governance Safeguards: REQ-KPI-03 MTBF zero SQL & no formula
    k03 = kpi_map.get("REQ-KPI-03", {})
    runner.check(
        k03.get("sql_contracts") == [] and k03.get("formula_coded_in_sql") is False,
        "REQ-KPI-03 (MTBF) has zero SQL contracts and formula_coded_in_sql=False",
    )

    # 4. Governance Safeguards: REQ-KPI-09 retains quantity & line_cost_inr (DEC-023) while CONDITIONAL TIER 2
    k09 = kpi_map.get("REQ-KPI-09", {})
    spu_cols_k09 = set(k09.get("dependencies", {}).get("ape_service.spare_parts_usage", []))
    tcs_cols_k09 = set(k09.get("dependencies", {}).get("ape_service.v_ticket_cost_summary", []))
    k09_flds = set(k09.get("traceability", {}).get("fld_ids", []))
    runner.check(
        {"quantity", "unit_cost_inr", "line_cost_inr"}.issubset(spu_cols_k09)
        and "child_parts_cost_inr" in tcs_cols_k09
        and {"FLD-124", "FLD-125", "FLD-126", "FLD-141"}.issubset(k09_flds),
        "REQ-KPI-09 explicitly retains quantity (FLD-124), unit_cost_inr (FLD-125), line_cost_inr (FLD-126), and child_parts_cost_inr per DEC-023",
    )

    # 5. EXT-01..EXT-10 non-promotion checks
    ext_disp = registry.get("extension_disposition", {})
    runner.check(
        set(ext_disp.keys()) == set(wb_catalog["ext_info"].keys()),
        "Extension disposition covers exact EXT-01..EXT-10 from 07_Field_Level_Data_Requirements.xlsx",
    )
    promoted_exts = [eid for eid, info in ext_disp.items() if info.get("promoted_to_base_ddl_v2") is not False]
    runner.check(
        not promoted_exts,
        "EXT-01..EXT-10 never promoted into base DDL v2.0",
        f"promoted={promoted_exts}",
    )

    # 6. Discrepancy register coverage (D-01..D-07)
    disc_ids = [d.get("id") for d in registry.get("discrepancies", [])]
    runner.check(
        disc_ids == [f"D-0{i}" for i in range(1, 8)],
        "Source-to-KPI Discrepancy Register covers D-01 through D-07",
        f"actual={disc_ids}",
    )

    # 7. Parse & validate SQL Reconciliation Contracts (03_PreValidation_KPI_Reconciliation_Contracts.sql)
    no_comments_all, no_lit_all = strip_sql_comments_and_strings(sql_text)
    mutating_hits = re.findall(
        r"\b(CREATE|ALTER|DROP|INSERT|UPDATE|DELETE|TRUNCATE|MERGE|GRANT|REVOKE|COPY|CALL|EXECUTE)\b",
        no_lit_all,
        re.I,
    )
    runner.check(
        not mutating_hits,
        "SQL Contracts contain zero mutating DDL/DML/privilege statements",
        f"found={mutating_hits}",
    )

    forbidden_sql_hits = [
        tok for tok in sorted(FORBIDDEN_SQL_UNIMPLEMENTED_OBJECTS)
        if re.search(rf"\b{re.escape(tok)}\b", no_lit_all, re.I)
    ]
    runner.check(
        not forbidden_sql_hits and not re.search(r"\bMTBF\b", no_lit_all, re.I),
        "Executable SQL contains zero unimplemented EXT-03..10 objects, Track 2 views, or MTBF expressions",
        f"forbidden_hits={forbidden_sql_hits}",
    )

    blocks = split_sql_contracts(sql_text)
    block_map = {b["contract_id"]: b for b in blocks}
    expected_contract_ids = [
        "Q-KPI-01-A (REQ-KPI-01)",
        "Q-KPI-01-B (REQ-KPI-01)",
        "Q-KPI-02-A (REQ-KPI-02)",
        "REQ-KPI-03 (MTBF) — HARD GOVERNANCE HOLD (EXT-09 / FLD-172 / VR-KPI-01)",
        "Q-KPI-04-A (REQ-KPI-04)",
        "Q-KPI-05-A (REQ-KPI-05)",
        "Q-KPI-06-A (REQ-KPI-06)",
        "Q-KPI-06-B (REQ-KPI-06)",
        "Q-KPI-07-A (REQ-KPI-07)",
        "Q-KPI-07-B (REQ-KPI-07)",
        "Q-KPI-08-A (REQ-KPI-08)",
        "Q-KPI-08-B (REQ-KPI-08)",
        "Q-KPI-09-A (REQ-KPI-09)",
        "Q-KPI-09-B (REQ-KPI-09)",
    ]
    runner.check(
        [b["contract_id"] for b in blocks] == expected_contract_ids,
        "SQL Contract file defines all expected KPI query contracts and REQ-KPI-03 hold block",
        f"actual={[b['contract_id'] for b in blocks]}",
    )

    required_hdr_tags = ("STATUS:", "EXECUTION_ROLE:", "GRAIN:", "JOIN_ASSUMPTIONS:", "DENOMINATOR:", "NULL_TREATMENT:", "VALIDATION_EXPECTATION:")
    for blk in blocks:
        cid = blk["contract_id"]
        stmts = extract_sql_statements(blk["body"])
        if cid.startswith("REQ-KPI-03"):
            runner.check(not stmts, "REQ-KPI-03 SQL contract contains ZERO executable SQL statements", f"stmts={len(stmts)}")
            continue

        missing_tags = [t for t in required_hdr_tags if t not in blk["header"]]
        runner.check(not missing_tags and len(stmts) >= 1, f"{cid} has complete metadata headers & SELECT statement(s)", f"missing={missing_tags}, stmts={len(stmts)}")

        exec_role_m = re.search(r"EXECUTION_ROLE:\s*([^\n]+)", blk["header"])
        declares_bi_reader = bool(exec_role_m and exec_role_m.group(1).strip().startswith("ape_bi_reader"))

        all_sql_errs: List[str] = []
        all_refs: Set[str] = set()
        for stmt in stmts:
            if not re.match(r"^(?:WITH|SELECT)\b", stmt, re.I):
                all_sql_errs.append(f"Statement must start with WITH or SELECT, got: {stmt[:40]!r}")
            errs, refs = validate_sql_contract_block(stmt, ddl_objects)
            all_sql_errs.extend(errs)
            all_refs.update(refs)

        runner.check(not all_sql_errs, f"{cid} SQL table/view/column checks pass cleanly", f"errors={all_sql_errs}")

        if declares_bi_reader:
            disallowed_bi_refs = sorted(all_refs - bi_reader_objects)
            runner.check(
                not disallowed_bi_refs,
                f"{cid} EXECUTION_ROLE ape_bi_reader respects Slice 2 SELECT grants",
                f"ungranted={disallowed_bi_refs}",
            )

    # Anti-fan-out check on REQ-KPI-06 contracts (never join both raw child tables)
    for k06_cid in ("Q-KPI-06-A (REQ-KPI-06)", "Q-KPI-06-B (REQ-KPI-06)"):
        b = block_map.get(k06_cid, {"body": ""})
        b_clean, _ = strip_sql_comments_and_strings(b["body"])
        runner.check(
            "v_ticket_cost_summary" in b_clean
            and "service_assignments" not in b_clean
            and "spare_parts_usage" not in b_clean,
            f"{k06_cid} avoids Cartesian join against raw child tables by querying v_ticket_cost_summary",
        )

    # REQ-KPI-09 SQL must retain quantity, line_cost_inr, and child_parts_cost_inr
    k09_sql_body = "\n".join(block_map.get(cid, {"body": ""})["body"] for cid in ("Q-KPI-09-A (REQ-KPI-09)", "Q-KPI-09-B (REQ-KPI-09)"))
    k09_clean, _ = strip_sql_comments_and_strings(k09_sql_body)
    runner.check(
        all(tok in k09_clean for tok in ("quantity", "unit_cost_inr", "line_cost_inr", "child_parts_cost_inr")),
        "REQ-KPI-09 SQL contracts retain quantity, unit_cost_inr, line_cost_inr, and child_parts_cost_inr",
    )

    # 8. Dual-track isolation & SMAP-123/125 exclusion across Markdown + Registry text
    combined_txt = spec_md_text + "\n" + json.dumps(registry, ensure_ascii=False)
    for t2_tok in ("AureoleBI_Project_Handover", "aureole_synth"):
        for m in re.finditer(re.escape(t2_tok), combined_txt, re.I):
            ctx = combined_txt[max(0, m.start() - 80):m.end() + 80]
            ok_excl = bool(re.search(r"exclu|never|isolat|prohibit", ctx, re.I))
            runner.check(ok_excl, f"Track 2 token '{t2_tok}' cited strictly as excluded/prohibited", f"ctx={ctx!r}")

    for smap_id in ("SMAP-123", "SMAP-125"):
        for m in re.finditer(re.escape(smap_id), combined_txt):
            ctx = combined_txt[max(0, m.start() - 60):m.end() + 80]
            ok_ret = bool(re.search(r"retire|exclu", ctx, re.I))
            runner.check(ok_ret, f"Retired mapping '{smap_id}' cited strictly as retired/excluded", f"ctx={ctx!r}")

    # 9. Verify Markdown internal file:/// links point cleanly to existing files
    links = re.findall(r"file:///([^)#\s]+)", spec_md_text)
    broken = [lk for lk in links if not Path(lk).exists()]
    runner.check(not broken, "Markdown internal file:// links resolve cleanly", f"total={len(links)}, broken={broken}")


def run_negative_self_tests() -> int:
    """Runs synthetic in-memory failure-mode probes proving every validator guard fails loudly."""
    import copy

    schema_info = parse_ddl_v2_and_slice2(
        DDL_V2_SQL.read_text(encoding="utf-8"),
        SLICE2_SQL.read_text(encoding="utf-8"),
    )
    wb_catalog = load_workbook_catalog()
    base_reg = json.loads(SPEC_JSON.read_text(encoding="utf-8"))
    base_md = SPEC_MD.read_text(encoding="utf-8")
    base_sql = SQL_CONTRACTS.read_text(encoding="utf-8")

    scenarios: List[Tuple[str, Dict[str, Any], str, str, str]] = []

    # Probe 1: Drop REQ-KPI-09
    r1 = copy.deepcopy(base_reg)
    r1["kpis"] = [k for k in r1["kpis"] if k["kpi_id"] != "REQ-KPI-09"]
    scenarios.append(("Probe1_Missing_KPI", r1, base_md, base_sql, "REQ-KPI-09"))

    # Probe 2: Invented column in Registry dependency & SQL
    r2 = copy.deepcopy(base_reg)
    r2["kpis"][0]["dependencies"]["ape_service.equipment_master"].append("fake_invented_col")
    s2 = base_sql.replace("em.control_type,", "em.fake_invented_col,")
    scenarios.append(("Probe2_Invented_Column", r2, base_md, s2, "fake_invented_col"))

    # Probe 3: REQ-KPI-03 MTBF executable SQL query injected
    r3 = copy.deepcopy(base_reg)
    r3["kpis"][2]["sql_contracts"] = ["Q-KPI-03-BAD"]
    s3 = base_sql.replace(
        "-- PERMISSION: ZERO EXECUTABLE SQL AUTHORISED.",
        "-- PERMISSION: BAD\nSELECT COUNT(*) AS mtbf_hours FROM ape_service.service_tickets;",
    )
    scenarios.append(("Probe3_MTBF_SQL_Injected", r3, base_md, s3, "REQ-KPI-03"))

    # Probe 4: Drop quantity and line_cost_inr from REQ-KPI-09 (DEC-023 violation)
    r4 = copy.deepcopy(base_reg)
    r4["kpis"][8]["dependencies"]["ape_service.spare_parts_usage"] = ["usage_id", "ticket_id", "part_sku", "unit_cost_inr"]
    s4 = re.sub(r"\bquantity\b", "usage_id", base_sql)
    scenarios.append(("Probe4_K09_Drop_Quantity_LineCost", r4, base_md, s4, "REQ-KPI-09"))

    # Probe 5: Raw child Cartesian join injected into Q-KPI-06-A
    s5 = base_sql.replace(
        "INNER JOIN ape_service.equipment_master em\n    ON em.unit_id = tcs.unit_id",
        "INNER JOIN ape_service.equipment_master em ON em.unit_id = tcs.unit_id\nLEFT JOIN ape_service.service_assignments sa ON sa.ticket_id = tcs.ticket_id",
    )
    scenarios.append(("Probe5_K06_Cartesian_Child_Join", base_reg, base_md, s5, "Q-KPI-06-A"))

    # Probe 6: Mark KPI as MANAGEMENT APPROVED prematurely
    r6 = copy.deepcopy(base_reg)
    r6["metadata"]["management_approved_kpis"] = 1
    r6["kpis"][0]["epistemic_status"] = "MANAGEMENT APPROVED"
    scenarios.append(("Probe6_Premature_Approval", r6, base_md, base_sql, "MANAGEMENT APPROVED"))

    # Probe 7: Inject ungranted table query under ape_bi_reader EXECUTION_ROLE
    s7 = base_sql.replace(
        "-- EXECUTION_ROLE: ape_etl_writer or ape_ddl_owner (ape_bi_reader lacks SELECT on service_tickets in Slice 2)",
        "-- EXECUTION_ROLE: ape_bi_reader",
    )
    scenarios.append(("Probe7_BI_Reader_RBAC_Violation", base_reg, base_md, s7, "ape_bi_reader"))

    # Probe 8: Inject retired SMAP-123 into REQ-KPI-01 smap_ids
    r8 = copy.deepcopy(base_reg)
    r8["kpis"][0]["traceability"]["smap_ids"].append("SMAP-123")
    scenarios.append(("Probe8_Retired_SMAP123", r8, base_md, base_sql, "SMAP-123"))

    # Probe 9: Inject mutating DML/DDL into SQL Contracts
    s9 = base_sql + "\nDROP TABLE ape_service.equipment_master;\n"
    scenarios.append(("Probe9_Mutating_SQL_DROP", base_reg, base_md, s9, "mutating DDL/DML"))

    # Probe 10: Inject SQL-only invented column on service_assignments (EXT-07 labour_cost_inr)
    s10 = base_sql.replace("COUNT(sa.assignment_id)", "SUM(sa.labour_cost_inr)")
    scenarios.append(("Probe10_SQL_Only_EXT07_Invented_Col", base_reg, base_md, s10, "labour_cost_inr"))

    # Probe 11: Inject Track 2 aureole_synth reference as an active source
    m11 = base_md + "\n- KPI source pulled directly from `aureole_synth` table `v_equipment_coverage`.\n"
    scenarios.append(("Probe11_Track2_Positive_Leak", base_reg, m11, base_sql, "Track 2 token 'aureole_synth'"))

    runner_check_bi = len(schema_info["bi_reader_objects"])
    if runner_check_bi != 9:
        print(f"[SELF-TEST FAIL] Expected 9 ape_bi_reader objects, got {runner_check_bi}: {sorted(schema_info['bi_reader_objects'])}")
        return 1

    failures = 0
    for name, reg, md, sql, expected_substr in scenarios:
        probe_runner = QARunner()
        run_validation(probe_runner, reg, md, sql, schema_info, wb_catalog, check_files_and_hashes=False)
        matched = any(expected_substr.lower() in f.lower() for f in probe_runner.failures)
        if probe_runner.failures and matched:
            print(f"[SELF-TEST PASS] {name}: rejected as expected ({len(probe_runner.failures)} failures; first={probe_runner.failures[0]})")
        else:
            print(f"[SELF-TEST FAIL] {name}: did NOT catch expected '{expected_substr}'! failures={probe_runner.failures}")
            failures += 1

    print(f"\nSELF-TEST SUMMARY: passed={len(scenarios) - failures}, failed={failures}")
    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Batch 4 Slice 4 pre-validation KPI spec & SQL contracts.")
    parser.add_argument("--self-test", action="store_true", help="Run negative mutation self-tests against validator rules.")
    args = parser.parse_args()

    if args.self_test:
        return run_negative_self_tests()

    runner = QARunner()
    for p in (SPEC_MD, SPEC_JSON, SQL_CONTRACTS, DDL_V2_SQL, SLICE2_SQL, WB05, WB06, WB07):
        if not p.exists():
            runner.check(False, f"Required file exists: {p}")
            return runner.report()

    schema_info = parse_ddl_v2_and_slice2(
        DDL_V2_SQL.read_text(encoding="utf-8"),
        SLICE2_SQL.read_text(encoding="utf-8"),
    )
    wb_catalog = load_workbook_catalog()
    registry = json.loads(SPEC_JSON.read_text(encoding="utf-8"))
    spec_md_text = SPEC_MD.read_text(encoding="utf-8")
    sql_text = SQL_CONTRACTS.read_text(encoding="utf-8")

    run_validation(runner, registry, spec_md_text, sql_text, schema_info, wb_catalog, check_files_and_hashes=True)
    return runner.report()


if __name__ == "__main__":
    sys.exit(main())
