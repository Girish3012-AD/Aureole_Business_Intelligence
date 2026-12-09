"""
Repeatable Read-Only QA Validation Suite for AureoleBI Batch 3 Remediation (M-01 to M-06).

Strictly read-only: never modifies workbooks, upstream baselines, DDL scripts, or reports.
Exits with non-zero status (1) if any structural, formula, parity, evidence, OOXML,
or governance invariant fails.
"""

from __future__ import annotations

import hashlib
import math
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Set, Tuple

import openpyxl

ROOT = Path(__file__).resolve().parents[2]
WB06 = ROOT / "03_Data_Requirements" / "06_Enterprise_Data_Source_Inventory.xlsx"
WB07 = ROOT / "03_Data_Requirements" / "07_Field_Level_Data_Requirements.xlsx"
WB05 = ROOT / "02_Business_Problems_and_Requirements" / "05_Comprehensive_Business_Requirements_Catalogue.xlsx"
SQL_PATH = ROOT / "03_Database_Architecture" / "SQL" / "Database_Schema.sql"
DD_PATH = ROOT / "03_Database_Architecture" / "Data_Dictionary" / "Data_Dictionary.xlsx"
AUDIT_REPORT = ROOT / "03_Data_Requirements" / "Batch3_Independent_Audit_Report.md"

ALLOWED_REL_EVIDENCE = {
    "Actual (E1/E2)",
    "Inferred (E3)",
    "Simulated (E4)",
    "Unknown (E5)",
}

ALLOWED_FIELD_EVIDENCE = {"E1", "E2", "E3", "E4", "E5"}

ALLOWED_DVR_CATEGORIES = {
    "SQL CHECK constraint",
    "Primary-key constraint",
    "Foreign-key constraint",
    "Unique constraint",
    "NOT NULL constraint",
    "Trigger-enforced rule",
    "Business-level validation rule",
    "Proposed staging validation rule",
    "Derived or analytical validation rule",
}

ALLOWED_IMPL_STATUSES = {
    "EXISTING_DDL_V2_PROPOSED",
    "EXISTING_VIEW_V2_PROPOSED",
    "PROPOSED_SCHEMA_EXTENSION",
    "DEFERRED",
    "UNKNOWN_REQUIRES_CONFIRMATION",
}

IMMUTABLE_SHA256 = {
    ROOT / "01_Requirements_and_Stakeholders" / "01_Company_Research_and_Evidence_Report.md":
        "b006f1595ac5147a5adf1753efd002749c7dfba1fbc0927962ad35459a9f7407",
    ROOT / "01_Requirements_and_Stakeholders" / "16_Executive_Requirements_Summary.md":
        "6612fef7976b46d07343b5188fd041b6c61313cf17edafef78cf4b9533439644",
    ROOT / "02_Business_Problems_and_Requirements" / "04_Business_Problem_and_Opportunity_Register.xlsx":
        "88ac864be1a21e4caed62390f7a6e1f7f3d7ad317e80164965019b7da544e843",
    WB05:
        "da2bf298a7fa136a72553ffb584892b0c8f2af3cc03615f89aedf268f26f3efb",
    SQL_PATH:
        "75f157612e691ed7628110b46ecc6573f39184f077b0804162c634c6f543bf82",
    DD_PATH:
        "c0f4f1350672560a3bfeef67dc975d11f685ee407336beaf84f1473275c73b66",
    ROOT / "03_Database_Architecture" / "ERD" / "Database_ERD.mmd":
        "8bd4fb8ef445ad0fbbcfbf1077ca87710157e5584c0e2fb7972c58447aae2826",
    AUDIT_REPORT:
        "d882d44088176106f69ee6c67f3c8e1356316e0ef8c4bb98f770ed4669069a13",
}

EXPECTED_WB06_SHEETS = [
    "Inventory_Summary",
    "Source_Inventory",
    "Source_to_Requirement_Mapping",
    "Source_Availability_Readiness",
    "Extraction_Integration_Reqs",
    "Data_Ownership_Responsibility",
    "Source_Quality_Assessment",
    "Dependencies_and_Constraints",
    "Open_Questions_Validation",
]

EXPECTED_WB07_SHEETS = [
    "Field_Catalogue_Summary",
    "Field_Requirements",
    "Source_to_Target_Mapping",
    "Data_Dictionary_Alignment",
    "Data_Validation_Rules",
    "Data_Quality_Dimensions",
    "Transformation_Requirements",
    "Sensitive_Data_Classification",
    "Requirement_Traceability",
    "Proposed_Schema_Extensions",
    "Open_Questions",
]

EXCEL_ERROR_TOKENS = {"#REF!", "#NAME?", "#VALUE!", "#N/A", "#DIV/0!", "#NUM!", "#NULL!"}
OOXML_NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


class ValidationRunner:
    """Collects pass/fail assertions without aborting early, then fails if any check fails."""

    def __init__(self) -> None:
        self.failures: List[str] = []
        self.passes: List[str] = []

    def check(self, cond: bool, name: str, detail: str = "") -> None:
        if cond:
            self.passes.append(f"[PASS] {name}" + (f": {detail}" if detail else ""))
        else:
            self.failures.append(f"[FAIL] {name}" + (f": {detail}" if detail else ""))

    def print_summary(self) -> int:
        for line in self.passes:
            print(line)
        if self.failures:
            print("\n--- FAILURES ---")
            for line in self.failures:
                print(line)
        print(f"\nSUMMARY: passed={len(self.passes)}, failed={len(self.failures)}")
        return 1 if self.failures else 0


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_sql_schema(sql_text: str) -> Dict[str, object]:
    """Extracts authoritative PostgreSQL v2.0 object counts and constraint names from Database_Schema.sql."""
    table_blocks = re.findall(
        r"CREATE TABLE(?:\s+IF NOT EXISTS)?\s+ape_service\.([a-z0-9_]+)\s*\((.*?)\n\);",
        sql_text,
        flags=re.DOTALL | re.IGNORECASE,
    )
    table_names = [t[0] for t in table_blocks]
    base_col_set: Set[Tuple[str, str]] = set()
    col_def_re = re.compile(
        r"^([a-z_][a-z0-9_]*)\s+(?:VARCHAR|TEXT|SMALLINT|INT|INTEGER|BIGINT|BIGSERIAL|SMALLSERIAL|SERIAL|NUMERIC|DECIMAL|BOOLEAN|DATE|TIMESTAMPTZ|TIMESTAMP|CHAR)\b",
        re.IGNORECASE,
    )
    for tbl, body in table_blocks:
        for raw_line in body.splitlines():
            line = raw_line.strip()
            if not line or line.startswith("--"):
                continue
            upper = line.upper()
            if upper.startswith(("CONSTRAINT ", "PRIMARY KEY", "FOREIGN KEY", "UNIQUE ", "CHECK ")):
                continue
            m_col = col_def_re.match(line)
            if m_col:
                base_col_set.add((tbl, m_col.group(1).lower()))

    views = re.findall(
        r"CREATE(?:\s+OR\s+REPLACE)?\s+VIEW\s+ape_service\.([a-z0-9_]+)\s+AS",
        sql_text,
        flags=re.IGNORECASE,
    )
    pks = re.findall(r"PRIMARY KEY", sql_text, flags=re.IGNORECASE)
    fks = re.findall(r"REFERENCES\s+ape_service\.[a-z0-9_]+\s*\(", sql_text, flags=re.IGNORECASE)
    uqs = re.findall(r"CONSTRAINT\s+(uq_[a-z0-9_]+)\s+UNIQUE", sql_text, flags=re.IGNORECASE)
    chks = re.findall(r"CONSTRAINT\s+(chk_[a-z0-9_]+)\s+CHECK", sql_text, flags=re.IGNORECASE)
    triggers = re.findall(
        r"CREATE TRIGGER\s+([a-z0-9_]+)\s+BEFORE UPDATE ON\s+ape_service\.[a-z0-9_]+\s+FOR EACH ROW EXECUTE FUNCTION\s+(ape_service\.fn_set_updated_at\(\))",
        sql_text,
        flags=re.IGNORECASE,
    )
    return {
        "tables": table_names,
        "base_cols": len(base_col_set),
        "base_col_set": base_col_set,
        "views": views,
        "pk_count": len(pks),
        "fk_count": len(fks),
        "unique_names": uqs,
        "check_names": chks,
        "triggers": triggers,
    }


def check_workbook_ooxml_and_formulas(
    runner: ValidationRunner, path: Path, expected_sheets: List[str]
) -> Tuple[openpyxl.Workbook, openpyxl.Workbook]:
    """Validates sheet list, cached formula integrity, OOXML column widths, clipping, and DataValidations."""
    wb_f = openpyxl.load_workbook(path, data_only=False)
    wb_v = openpyxl.load_workbook(path, data_only=True)
    bn = path.name
    runner.check(wb_f.sheetnames == expected_sheets, f"{bn} sheets", f"actual={wb_f.sheetnames}")

    total_formulas = 0
    uncached: List[Tuple[str, int, int, str]] = []
    formula_errors: List[Tuple[str, int, int, object]] = []
    grouped_cols: List[Tuple[str, int, int]] = []
    missing_widths: List[Tuple[str, int]] = []
    fallback_13_cols: List[Tuple[str, int]] = []
    hidden_rows: List[Tuple[str, int]] = []
    hidden_cols: List[Tuple[str, int]] = []
    unwrapped: List[Tuple[str, int, int]] = []
    clips: List[Tuple[str, int, float, int]] = []
    dv_errors: List[Tuple[str, object]] = []

    with zipfile.ZipFile(path, "r") as zf:
        wb_xml = ET.fromstring(zf.read("xl/workbook.xml"))
        rels_xml = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
        r2t = {
            rel.attrib["Id"]: (
                "xl/" + rel.attrib["Target"].lstrip("/")
                if not rel.attrib["Target"].startswith("xl/")
                else rel.attrib["Target"]
            )
            for rel in rels_xml
        }
        sheet_xml_map = {
            sh.attrib["name"]: r2t[
                sh.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
            ]
            for sh in wb_xml.findall(".//m:sheet", OOXML_NS)
        }

        for sn in wb_f.sheetnames:
            ws_f, ws_v = wb_f[sn], wb_v[sn]
            sxml = ET.fromstring(zf.read(sheet_xml_map[sn]))
            wmap: Dict[int, float] = {}
            for ce in sxml.findall(".//m:cols/m:col", OOXML_NS):
                a = int(ce.attrib["min"])
                b = int(ce.attrib["max"])
                w = float(ce.attrib.get("width", 0))
                if a != b:
                    grouped_cols.append((sn, a, b))
                for ci in range(a, b + 1):
                    wmap[ci] = w
                    if ce.attrib.get("hidden") in ("1", "true", "True"):
                        hidden_cols.append((sn, ci))

            for c in range(1, ws_f.max_column + 1):
                if c not in wmap:
                    missing_widths.append((sn, c))
                elif abs(wmap[c] - 13.0) < 0.05:
                    fallback_13_cols.append((sn, c))

            mw = {
                (mr.min_row, mr.min_col): sum(wmap.get(c, 15.0) for c in range(mr.min_col, mr.max_col + 1))
                for mr in ws_f.merged_cells.ranges
            }

            for r in range(1, ws_f.max_row + 1):
                if ws_f.row_dimensions[r].hidden:
                    hidden_rows.append((sn, r))
                rh = ws_f.row_dimensions[r].height or 15.0
                max_lines = 1
                for c in range(1, ws_f.max_column + 1):
                    vf = ws_f.cell(r, c).value
                    vv = ws_v.cell(r, c).value
                    if isinstance(vf, str) and vf.startswith("="):
                        total_formulas += 1
                        if vv is None:
                            uncached.append((sn, r, c, vf))
                    if isinstance(vv, str) and vv.strip() in EXCEL_ERROR_TOKENS:
                        formula_errors.append((sn, r, c, vv))
                    elif isinstance(vv, int) and vv < -2000000000:
                        formula_errors.append((sn, r, c, vv))

                    txt = str(vv if vv is not None else (vf if vf is not None else ""))
                    if txt:
                        al = ws_f.cell(r, c).alignment
                        if not (al and al.wrap_text):
                            unwrapped.append((sn, r, c))
                        eff_w = mw.get((r, c), wmap.get(c, 15.0))
                        chars_per_line = max(int((eff_w - 2.0) * 0.95), 8)
                        est = sum(max(1, math.ceil(len(par) / chars_per_line)) for par in txt.split("\n"))
                        max_lines = max(max_lines, est)
                if rh + 2.0 < (max_lines * 13.5 + 4) and max_lines > 1:
                    clips.append((sn, r, rh, max_lines))

            for dv in ws_f.data_validations.dataValidation:
                f1 = str(dv.formula1 or "")
                if dv.type == "list" and f1.startswith('"') and f1.endswith('"'):
                    inner = f1[1:-1]
                    items = [x.strip() for x in inner.split(",")]
                    if len(inner) > 255:
                        dv_errors.append((sn, f"OVER_255({len(inner)})"))
                    for rng in dv.sqref.ranges:
                        for rr in range(rng.min_row, rng.max_row + 1):
                            for cc in range(rng.min_col, rng.max_col + 1):
                                cv = str(ws_v.cell(rr, cc).value or "").strip()
                                if cv and cv not in items:
                                    dv_errors.append((sn, (rr, cc, cv)))

    runner.check(total_formulas > 0, f"{bn} formula presence", f"formulas={total_formulas}")
    runner.check(len(uncached) == 0, f"{bn} cached formula values", f"uncached={uncached[:5]}")
    runner.check(len(formula_errors) == 0, f"{bn} zero formula errors", f"errors={formula_errors[:5]}")
    runner.check(len(grouped_cols) == 0, f"{bn} zero grouped cols", f"grouped={grouped_cols[:5]}")
    runner.check(len(missing_widths) == 0, f"{bn} explicit col widths", f"missing={missing_widths[:5]}")
    runner.check(len(fallback_13_cols) == 0, f"{bn} no 13.0 fallback widths", f"fallback13={fallback_13_cols[:5]}")
    runner.check(len(hidden_rows) == 0 and len(hidden_cols) == 0, f"{bn} no hidden rows/cols", f"hidR={hidden_rows[:3]}, hidC={hidden_cols[:3]}")
    runner.check(len(unwrapped) == 0, f"{bn} all text cells wrap_text=True", f"unwrapped={unwrapped[:5]}")
    runner.check(len(clips) == 0, f"{bn} zero clipped rows", f"clips={clips[:5]}")
    runner.check(len(dv_errors) == 0, f"{bn} valid DataValidation lists", f"dv_errors={dv_errors[:5]}")
    return wb_f, wb_v


def main() -> int:
    runner = ValidationRunner()

    # 1. File existence & immutable upstream baseline hashes
    for p in [WB06, WB07, WB05, SQL_PATH, DD_PATH, AUDIT_REPORT]:
        runner.check(p.exists(), f"File exists: {p.relative_to(ROOT)}")

    for path, expected_hash in IMMUTABLE_SHA256.items():
        actual_hash = sha256_file(path)
        runner.check(
            actual_hash == expected_hash,
            f"Immutable baseline unchanged: {path.name}",
            f"sha256={actual_hash[:16]}...",
        )

    # 2. Parse SQL schema & Data Dictionary parity targets
    sql_info = parse_sql_schema(SQL_PATH.read_text(encoding="utf-8"))
    runner.check(len(sql_info["tables"]) == 14, "SQL DDL base table count", f"tables={len(sql_info['tables'])}")
    runner.check(sql_info["base_cols"] == 130, "SQL DDL base column count", f"cols={sql_info['base_cols']}")
    runner.check(len(sql_info["views"]) == 2, "SQL DDL view count", f"views={sql_info['views']}")
    runner.check(sql_info["pk_count"] == 14, "SQL DDL PK count", f"pks={sql_info['pk_count']}")
    runner.check(sql_info["fk_count"] == 16, "SQL DDL FK count", f"fks={sql_info['fk_count']}")
    runner.check(len(sql_info["unique_names"]) == 1, "SQL DDL UNIQUE count", f"unique={sql_info['unique_names']}")
    runner.check(len(sql_info["check_names"]) == 38, "SQL DDL CHECK count", f"checks={len(sql_info['check_names'])}")
    runner.check(len(sql_info["triggers"]) == 4, "SQL DDL trigger count", f"triggers={len(sql_info['triggers'])}")

    wb_dd = openpyxl.load_workbook(DD_PATH, data_only=True)
    dd_ws = wb_dd["Column_Dictionary"]
    dd_base_cols = {
        (str(dd_ws.cell(r, 1).value).strip(), str(dd_ws.cell(r, 2).value).strip())
        for r in range(2, dd_ws.max_row + 1)
        if dd_ws.cell(r, 1).value
    }
    runner.check(len(dd_base_cols) == 130, "Data_Dictionary Column_Dictionary parity", f"rows={len(dd_base_cols)}")

    # 3. Batch 2 requirements reference set (52 REQs)
    wb05 = openpyxl.load_workbook(WB05, data_only=True)
    b2_reqs = {
        str(wb05[sn].cell(r, 1).value).strip()
        for sn in [
            "Functional_Requirements",
            "Non_Functional_Requirements",
            "Business_Requirements",
            "Data_Requirements",
            "KPI_Requirements",
            "Security_and_Governance",
        ]
        for r in range(6, wb05[sn].max_row + 1)
        if str(wb05[sn].cell(r, 1).value or "").startswith("REQ-")
    }
    runner.check(len(b2_reqs) == 52, "Batch 2 requirement count", f"reqs={len(b2_reqs)}")

    # 4. OOXML, width, wrap, clip, formula cache checks on 06 & 07
    wb06_f, wb06_v = check_workbook_ooxml_and_formulas(runner, WB06, EXPECTED_WB06_SHEETS)
    wb07_f, wb07_v = check_workbook_ooxml_and_formulas(runner, WB07, EXPECTED_WB07_SHEETS)

    # 5. M-01 / M-02 / M-04 / M-05 / M-06 checks on WB06
    ws06_si = wb06_v["Source_Inventory"]
    si_ids = [str(ws06_si.cell(r, 1).value).strip() for r in range(6, ws06_si.max_row + 1) if ws06_si.cell(r, 1).value]
    runner.check(si_ids == [f"SRC-{i:02d}" for i in range(1, 31)], "06 Source_Inventory 30 sequential sources", f"count={len(si_ids)}")

    # Check PM04 & PM11/PM12 + SRC-28/29/30 governance accuracy in 06!Source_Inventory
    si_notes = {
        str(ws06_si.cell(r, 1).value).strip(): " | ".join(str(ws06_si.cell(r, c).value or "") for c in range(1, 21))
        for r in range(6, 36)
    }
    runner.check(
        "PM04" in si_notes["SRC-04"] and "checklist" in si_notes["SRC-04"].lower() and "0 policy docs received" in si_notes["SRC-04"].lower(),
        "06 Source_Inventory SRC-04 (PM04) documentary checklist & 0-docs status accurate",
    )
    runner.check(
        "STAGE3B_OPTIONAL_TIER2" in si_notes["SRC-11"] and "Optional Tier 2" in si_notes["SRC-11"]
        and "STAGE3B_OPTIONAL_TIER2" in si_notes["SRC-12"] and "Optional Tier 2" in si_notes["SRC-12"],
        "06 Source_Inventory SRC-11/12 (PM11/PM12) Tier 2 optional status accurate",
    )
    runner.check(
        "OUT_OF_PILOT_EXCLUDED" in si_notes["SRC-28"]
        and "PUBLIC_RESEARCH_OR_DEMO" in si_notes["SRC-29"]
        and "DEMO_ONLY_NON_AUTHORITATIVE" in si_notes["SRC-30"],
        "06 Source_Inventory SRC-28/29/30 non-pilot/public/benchmark isolation accurate",
    )

    ws06_smap = wb06_v["Source_to_Requirement_Mapping"]
    smap_rows: List[Tuple[str, str, str, str, str]] = []
    smap_pairs: Set[Tuple[str, str]] = set()
    smap_by_req: Dict[str, Set[str]] = defaultdict(set)
    smap_by_src: Dict[str, List[str]] = defaultdict(list)
    smap_rel_counts: Counter = Counter()

    for r in range(6, ws06_smap.max_row + 1):
        mid = str(ws06_smap.cell(r, 1).value or "").strip()
        if not mid:
            continue
        sid = str(ws06_smap.cell(r, 2).value or "").strip()
        rid = str(ws06_smap.cell(r, 6).value or "").strip()
        rel_ev = str(ws06_smap.cell(r, 12).value or "").strip()
        rel_rat = str(ws06_smap.cell(r, 13).value or "").strip()
        smap_rows.append((mid, sid, rid, rel_ev, rel_rat))
        smap_pairs.add((sid, rid))
        smap_by_req[rid].add(sid)
        smap_by_src[sid].append(rid)
        smap_rel_counts[rel_ev] += 1

    expected_preserved = [f"SMAP-{i:03d}" for i in range(1, 131) if i not in (123, 125)]
    expected_new = [f"SMAP-{i:03d}" for i in range(131, 198)]
    actual_mids = [x[0] for x in smap_rows]
    runner.check(
        actual_mids == expected_preserved + expected_new,
        "06 SMAP strict ID preservation (128 original kept verbatim + 67 appended SMAP-131..197, SMAP-123/125 retired)",
        f"total={len(actual_mids)}, first={actual_mids[:3]}, gap_check={'SMAP-123' not in actual_mids and 'SMAP-125' not in actual_mids}, last={actual_mids[-3:]}",
    )
    runner.check(len(smap_pairs) == 195 and len(smap_rows) == 195, "06 SMAP zero duplicate (SRC, REQ) pairs", f"unique={len(smap_pairs)}")
    runner.check(
        ("SRC-28", "REQ-SIM-21") not in smap_pairs and ("SRC-28", "REQ-SEC-01") not in smap_pairs,
        "06 SMAP unsupported SRC-28 mappings removed",
    )
    runner.check(set(smap_by_req.keys()) == b2_reqs, "06 SMAP covers 52/52 Batch 2 REQs", f"covered={len(smap_by_req)}")
    runner.check(set(smap_by_src.keys()) == set(si_ids), "06 SMAP covers 30/30 sources", f"covered={len(smap_by_src)}")
    runner.check(
        set(smap_rel_counts.keys()).issubset(ALLOWED_REL_EVIDENCE) and all(x[4] for x in smap_rows),
        "06 SMAP relationship evidence classes & rationales populated",
        f"counts={dict(smap_rel_counts)}",
    )

    # Check 06!Source_Inventory Col P agrees 100% with SMAP
    si_req_mismatch = []
    for r in range(6, 36):
        sid = str(ws06_si.cell(r, 1).value).strip()
        col_p_reqs = set(re.findall(r"REQ-[A-Z]+-\d+", str(ws06_si.cell(r, 16).value or "")))
        if col_p_reqs != set(smap_by_src[sid]):
            si_req_mismatch.append((sid, col_p_reqs ^ set(smap_by_src[sid])))
    runner.check(len(si_req_mismatch) == 0, "06 Source_Inventory Col P synced to SMAP", f"mismatches={si_req_mismatch}")

    # M-04 06!Inventory_Summary Sec 5 reconciliation
    ws06_sum = wb06_v["Inventory_Summary"]
    s5_total = sum(int(ws06_sum.cell(r, 2).value or 0) for r in range(41, 45))
    runner.check(
        ws06_sum.cell(9, 2).value == 195 and ws06_sum.cell(45, 2).value == 195 and s5_total == 195,
        "06 Inventory_Summary counts reconcile to 195 SMAP rows",
        f"B9={ws06_sum.cell(9,2).value}, B45={ws06_sum.cell(45,2).value}",
    )

    # M-02 Ownership & OQ-11 checks
    ws06_do = wb06_v["Data_Ownership_Responsibility"]
    do_forbidden = ("PARTIAL", "READY", "ACTIVE IN PILOT")
    for r_chk, expected_src in [(19, "SRC-14"), (20, "SRC-15"), (22, "SRC-17")]:
        row_txt = " | ".join(str(ws06_do.cell(r_chk, c).value or "") for c in range(1, 10))
        runner.check(expected_src in row_txt, f"06 Ownership R{r_chk} matches {expected_src}")
        runner.check(
            not any(tok in row_txt.upper() for tok in do_forbidden),
            f"06 Ownership R{r_chk} ({expected_src}) free of PARTIAL/READY/ACTIVE status",
        )
    r19_compliance = str(ws06_do.cell(19, 7).value or "")
    runner.check(
        "does NOT assert compliance certification" in r19_compliance and "21 CFR Part 11" in r19_compliance,
        "06 Ownership R19 (SRC-14) clarifies 21 CFR Part 11 NDA scoping caveat without asserting certification",
    )
    runner.check(
        wb06_v["Open_Questions_Validation"].cell(16, 6).value == "E5",
        "06 Open_Questions_Validation F16 OQ-11 classified E5",
        f"actual={wb06_v['Open_Questions_Validation'].cell(16, 6).value!r}",
    )

    # 6. M-01 / M-03 / M-04 / M-06 checks on WB07
    ws07_fr = wb07_v["Field_Requirements"]
    fr_fids: List[str] = []
    fr_pairs: Set[Tuple[str, str]] = set()
    fr_reqs_set: Set[str] = set()
    fr_impl_counts: Counter = Counter()
    fr_ev_bad = []
    fr_ddl_cols: Set[Tuple[str, str]] = set()

    for r in range(6, 180):
        fid = str(ws07_fr.cell(r, 1).value or "").strip()
        fr_fids.append(fid)
        ev = str(ws07_fr.cell(r, 18).value or "").strip()
        if ev not in ALLOWED_FIELD_EVIDENCE:
            fr_ev_bad.append((r, fid, ev))
        impl = str(ws07_fr.cell(r, 21).value or "").strip()
        fr_impl_counts[impl] += 1
        if impl == "EXISTING_DDL_V2_PROPOSED":
            tgt = str(ws07_fr.cell(r, 8).value or "").strip()
            if tgt.startswith("ape_service."):
                tgt = tgt[len("ape_service."):]
            if "." in tgt:
                tbl, col = tgt.split(".", 1)
                fr_ddl_cols.add((tbl.strip(), col.strip()))
        srcs_r = re.findall(r"SRC-\d+", str(ws07_fr.cell(r, 2).value or ""))
        reqs_r = re.findall(r"REQ-[A-Z]+-\d+", str(ws07_fr.cell(r, 19).value or ""))
        for rq in reqs_r:
            fr_reqs_set.add(rq)
        for s in srcs_r:
            for rq in reqs_r:
                fr_pairs.add((s, rq))

    runner.check(fr_fids == [f"FLD-{i:03d}" for i in range(1, 175)], "07 Field_Requirements 174 sequential fields")
    runner.check(len(fr_ev_bad) == 0, "07 Field_Requirements valid E1-E5 tags", f"bad={fr_ev_bad}")
    runner.check(set(fr_impl_counts.keys()).issubset(ALLOWED_IMPL_STATUSES), "07 Field_Requirements valid impl statuses", f"counts={dict(fr_impl_counts)}")
    runner.check(
        fr_ddl_cols == dd_base_cols and fr_ddl_cols == sql_info["base_col_set"],
        "07 Field_Requirements 130 DDL columns 3-way parity with Data_Dictionary & SQL",
        f"diff_dd={fr_ddl_cols ^ dd_base_cols}, diff_sql={fr_ddl_cols ^ sql_info['base_col_set']}",
    )
    expected_nonfield_reqs = {
        "REQ-NFR-01",
        "REQ-SIM-01",
        "REQ-SIM-02",
        "REQ-SIM-03",
        "REQ-BUS-01",
        "REQ-SIM-24",
        "REQ-SEC-01",
        "REQ-SEC-03",
    }
    runner.check(
        fr_reqs_set == (b2_reqs - expected_nonfield_reqs),
        "07 Field_Requirements covers all 44 data-bearing Batch 2 REQs (with 8 non-field governance/NFR REQs tracked in 07!RT with COUNTIF=0)",
        f"covered={len(fr_reqs_set)}, diff={fr_reqs_set ^ (b2_reqs - expected_nonfield_reqs)}",
    )
    runner.check(fr_pairs.issubset(smap_pairs), "07 Field_Requirements (SRC, REQ) pairs 100% backed by 06 SMAP", f"orphans={fr_pairs - smap_pairs}")

    # Requirement Traceability 52/52 checks
    ws07_rt_v = wb07_v["Requirement_Traceability"]
    ws07_rt_f = wb07_f["Requirement_Traceability"]
    rt_static, rt_drift, rt_shorthand = [], [], []
    for r in range(6, 58):
        rid = str(ws07_rt_v.cell(r, 1).value or "").strip()
        raw_f = ws07_rt_f.cell(r, 6).value
        if not (isinstance(raw_f, str) and raw_f.startswith("=")):
            rt_static.append((r, rid, raw_f))
        col_i_val = str(ws07_rt_v.cell(r, 9).value or "")
        if ".." in col_i_val:
            rt_shorthand.append((r, rid, col_i_val))
        col_i_srcs = set(re.findall(r"SRC-\d+", col_i_val))
        if col_i_srcs != smap_by_req[rid]:
            rt_drift.append((r, rid, col_i_srcs ^ smap_by_req[rid]))
    runner.check(len(rt_static) == 0, "07 Requirement_Traceability Col F 52/52 formulas", f"static={rt_static}")
    runner.check(len(rt_shorthand) == 0, "07 Requirement_Traceability Col I zero range shorthands", f"shorthand={rt_shorthand}")
    runner.check(len(rt_drift) == 0, "07 Requirement_Traceability Col I zero drift vs 06 SMAP", f"drift={rt_drift}")

    # M-04 07!Source_to_Target_Mapping & Summary Sec 6
    ws07_stm = wb07_v["Source_to_Target_Mapping"]
    stm_counts: Counter = Counter()
    stm_empty_rat = []
    for r in range(6, 180):
        ev_c = str(ws07_stm.cell(r, 11).value or "").strip()
        rat_c = str(ws07_stm.cell(r, 12).value or "").strip()
        stm_counts[ev_c] += 1
        if not rat_c:
            stm_empty_rat.append(r)
    runner.check(
        set(stm_counts.keys()).issubset(ALLOWED_REL_EVIDENCE) and sum(stm_counts.values()) == 174 and not stm_empty_rat,
        "07 Source_to_Target_Mapping relationship evidence complete (174 rows)",
        f"counts={dict(stm_counts)}",
    )
    ws07_sum = wb07_v["Field_Catalogue_Summary"]
    s6_total = sum(int(ws07_sum.cell(r, 2).value or 0) for r in range(55, 59))
    runner.check(
        ws07_sum.cell(59, 2).value == 174 and s6_total == 174,
        "07 Field_Catalogue_Summary Sec 6 reconciles to 174 rows",
        f"B59={ws07_sum.cell(59,2).value}",
    )
    runner.check(
        ws07_sum.cell(49, 1).value == "Total Fields Covered in DQ Dimensions Sum",
        "07 Field_Catalogue_Summary!A49 typo fixed",
        f"actual={ws07_sum.cell(49, 1).value!r}",
    )

    # M-03 Pure 9-Category Data_Validation_Rules & complete SQL constraint parity
    ws07_vr = wb07_v["Data_Validation_Rules"]
    vr_ids: List[str] = []
    vr_cat_counts: Counter = Counter()
    vr_by_cat: Dict[str, List[Tuple[str, str, str]]] = defaultdict(list)
    vr_all_text = []

    for r in range(6, ws07_vr.max_row + 1):
        v_id = str(ws07_vr.cell(r, 1).value or "").strip()
        if not v_id:
            continue
        v_cat = str(ws07_vr.cell(r, 2).value or "").strip()
        v_obj = str(ws07_vr.cell(r, 3).value or "").strip()
        v_expr = str(ws07_vr.cell(r, 4).value or "").strip()
        vr_ids.append(v_id)
        vr_cat_counts[v_cat] += 1
        vr_by_cat[v_cat].append((v_id, v_obj, v_expr))
        vr_all_text.append(v_expr)

    vr_blob = "\n".join(vr_all_text)
    runner.check(len(vr_ids) == len(set(vr_ids)) == 48, "07 Data_Validation_Rules 48 unique rule IDs", f"count={len(vr_ids)}")
    runner.check(
        set(vr_cat_counts.keys()) == ALLOWED_DVR_CATEGORIES,
        "07 Data_Validation_Rules uses strictly all 9 pure categories",
        f"counts={dict(vr_cat_counts)}",
    )
    runner.check(ws07_sum.cell(48, 2).value == len(vr_ids), "07 Field_Catalogue_Summary!B48 matches Data_Validation_Rules count", f"B48={ws07_sum.cell(48,2).value}")

    # Purity checks: ensure categories are unmixed!
    check_blob = "\n".join(x[2] for x in vr_by_cat["SQL CHECK constraint"])
    missing_chks = [c for c in sql_info["check_names"] if c not in check_blob]
    runner.check(len(missing_chks) == 0, "All 38 SQL CHECK constraints covered inside 'SQL CHECK constraint' rows", f"missing={missing_chks}")

    mixed_pk_chk = [x[0] for x in vr_by_cat["SQL CHECK constraint"] if "PRIMARY KEY" in x[2] or "FOREIGN KEY" in x[2]]
    runner.check(len(mixed_pk_chk) == 0, "SQL CHECK constraint rows do not mix PK/FK declarations", f"mixed={mixed_pk_chk}")

    pk_blob = "\n".join(x[1] + " " + x[2] for x in vr_by_cat["Primary-key constraint"])
    missing_pk_tables = [t for t in sql_info["tables"] if (t not in pk_blob and not t.startswith("ref_"))]
    runner.check(
        not missing_pk_tables and "5 `ref_*`" in pk_blob,
        "All 14 base tables covered under 'Primary-key constraint'",
        f"missing={missing_pk_tables}",
    )

    fk_blob = "\n".join(x[2] for x in vr_by_cat["Foreign-key constraint"])
    expected_fk_targets = [
        "ref_client_segments",
        "customer_reference(customer_id)",
        "warranty_reference(warranty_policy_id)",
        "equipment_master(unit_id)",
        "ref_amc_contract_types",
        "amc_contracts(amc_contract_id)",
        "ref_ticket_types",
        "ref_failure_modes",
        "service_tickets(ticket_id)",
        "engineer_reference(engineer_id)",
        "ref_part_categories",
        "spare_parts_master(part_sku)",
    ]
    missing_fk_targets = [t for t in expected_fk_targets if t not in fk_blob]
    runner.check(not missing_fk_targets, "All Foreign-key targets covered under 'Foreign-key constraint'", f"missing={missing_fk_targets}")

    uq_blob = "\n".join(x[2] for x in vr_by_cat["Unique constraint"])
    runner.check("uq_ticket_visit_engineer" in uq_blob, "SQL UNIQUE constraint covered under 'Unique constraint'")

    nn_blob = "\n".join(x[2] for x in vr_by_cat["NOT NULL constraint"])
    runner.check(
        "GENERATED ALWAYS AS" in nn_blob and "NOT NULL" in nn_blob and "install_date" in nn_blob,
        "NOT NULL + GENERATED STORED + DEC-009 documented under 'NOT NULL constraint'",
    )

    trg_blob = "\n".join(x[2] for x in vr_by_cat["Trigger-enforced rule"])
    missing_trgs = [t_name for t_name, _ in sql_info["triggers"] if t_name not in trg_blob]
    runner.check(
        not missing_trgs and "fn_set_updated_at" in trg_blob,
        "All 4 BEFORE UPDATE triggers covered under 'Trigger-enforced rule'",
        f"missing={missing_trgs}",
    )

    stg_blob = "\n".join(x[1] + " " + x[2] for x in vr_by_cat["Proposed staging validation rule"])
    runner.check(
        "PROPOSED" in stg_blob and "dq_quarantine" in stg_blob and "ingestion_batch_log" in stg_blob,
        "Proposed staging validation rules clearly tagged non-DDL",
    )

    drv_blob = "\n".join(x[1] for x in vr_by_cat["Derived or analytical validation rule"])
    runner.check(
        "v_equipment_amc_status" in drv_blob and "v_ticket_cost_summary" in drv_blob,
        "Both PostgreSQL analytical views covered under 'Derived or analytical validation rule'",
    )

    # Check zero uncategorized 'DDL CHECK' / legacy mixed category tokens remain
    runner.check("DDL CHECK" not in vr_cat_counts and "DDL Primary Key" not in vr_cat_counts, "No legacy mixed DVR category labels remain")

    return runner.print_summary()


if __name__ == "__main__":
    sys.exit(main())
