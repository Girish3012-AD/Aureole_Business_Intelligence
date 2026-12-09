"""
Read-Only Project Management & Governance Consistency Validator (Batch 4, Slices 1–4 / DEC-024–DEC-025).

Inspects the four authorised management records under 00_Project_Management/ alongside
upstream evidence without modifying any repository file. Exits non-zero (1) on any failure.
"""

from __future__ import annotations

import argparse
import hashlib
import math
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import openpyxl

ROOT = Path(__file__).resolve().parents[2]
PM_DIR = ROOT / "00_Project_Management"

ROADMAP_XLSX = PM_DIR / "Master_Roadmap.xlsx"
STATUS_MD = PM_DIR / "Project_Status.md"
REMAINING_MD = PM_DIR / "Remaining_Work_Register.md"
DECISION_MD = PM_DIR / "Decision_Log.md"
TRACKER_XLSX = ROOT / "02_Data_Readiness" / "Data_Collection_Tracker.xlsx"

REQUIRED_FILES = [ROADMAP_XLSX, STATUS_MD, REMAINING_MD, DECISION_MD]
EXPECTED_ROADMAP_SHEETS = ["Master_Roadmap", "Dual_Track_Boundary"]
EXPECTED_STAGES = [
    "Stage 1",
    "Stage 2",
    "Stage 3A",
    "Stage 3B",
    "Stage 4",
    "Stage 5",
    "Stage 6",
    "Stage 7",
    "Stage 8",
    "Stage 9",
]
EXCEL_ERRORS = {"#REF!", "#NAME?", "#VALUE!", "#N/A", "#DIV/0!", "#NUM!", "#NULL!"}
OOXML_NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
EXPECTED_ROADMAP_FORMULAS: List[Tuple[str, int, int, str, int]] = [
    ("B25", 25, 2, "=COUNTA(A2:A11)", 10),
    ("B26", 26, 2, '=COUNTIF(D2:D11,"COMPLETE*")', 3),
    ("B27", 27, 2, '=COUNTIF(D2:D11,"BLOCKED")', 1),
    ("B28", 28, 2, '=COUNTIF(D2:D11,"NOT STARTED")', 6),
    ("B29", 29, 2, '=COUNTIF(D15:D17,"COMPLETE*")', 3),
    ("B30", 30, 2, "=COUNTA(A18:A21)", 4),
]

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
    ROOT / "02_Business_Problems_and_Requirements" / "05_Comprehensive_Business_Requirements_Catalogue.xlsx":
        "da2bf298a7fa136a72553ffb584892b0c8f2af3cc03615f89aedf268f26f3efb",
    ROOT / "03_Data_Requirements" / "06_Enterprise_Data_Source_Inventory.xlsx":
        "e2eb1bef76a45e1495af0fe53120be5593502f1a054b13e70ccb986c7c8984bb",
    ROOT / "03_Data_Requirements" / "07_Field_Level_Data_Requirements.xlsx":
        "8f392ac577e91d39ad2e5090979920b29b96704ff0810b3c2462a5730da9043d",
    ROOT / "03_Database_Architecture" / "SQL" / "Database_Schema.sql":
        "75f157612e691ed7628110b46ecc6573f39184f077b0804162c634c6f543bf82",
    ROOT / "03_Database_Architecture" / "Data_Dictionary" / "Data_Dictionary.xlsx":
        "c0f4f1350672560a3bfeef67dc975d11f685ee407336beaf84f1473275c73b66",
}


class QARunner:
    """Collects deterministic check results without early exit."""

    def __init__(self) -> None:
        self.passes: List[str] = []
        self.failures: List[str] = []

    def check(self, cond: bool, name: str, detail: str = "") -> None:
        if cond:
            self.passes.append(f"[PASS] {name}" + (f": {detail}" if detail else ""))
        else:
            self.failures.append(f"[FAIL] {name}" + (f": {detail}" if detail else ""))

    def summary(self) -> int:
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


def extract_workbook_text(path: Path) -> Dict[str, List[List[str]]]:
    """Reads all visible cell strings sheet-by-sheet in read-only mode (prefers evaluated value)."""
    wb_v = openpyxl.load_workbook(path, data_only=True)
    wb_f = openpyxl.load_workbook(path, data_only=False)
    out: Dict[str, List[List[str]]] = {}
    for sn in wb_v.sheetnames:
        ws_v, ws_f = wb_v[sn], wb_f[sn]
        rows: List[List[str]] = []
        for r in range(1, ws_v.max_row + 1):
            row_vals: List[str] = []
            for c in range(1, ws_v.max_column + 1):
                vv = ws_v.cell(r, c).value
                vf = ws_f.cell(r, c).value
                row_vals.append(str(vv if vv is not None else (vf if vf is not None else "")))
            rows.append(row_vals)
        out[sn] = rows
    return out


def check_excel_com_recalc(path: Path) -> Tuple[bool, str]:
    """Runs read-only Excel COM recalculation check without saving or modifying the file."""
    try:
        import win32com.client  # type: ignore
    except ImportError:
        return True, "pywin32 unavailable; COM check skipped (OOXML cache verified)"

    excel = None
    try:
        excel = win32com.client.DispatchEx("Excel.Application")
        excel.Visible = False
        excel.DisplayAlerts = False
        wb = excel.Workbooks.Open(str(path), UpdateLinks=0, ReadOnly=True)
        excel.CalculateFullRebuild()
        formula_count = 0
        errs: List[Tuple[str, int, int, object]] = []
        for ws in wb.Worksheets:
            ur = ws.UsedRange
            vals = ur.Value
            forms = ur.Formula
            if not isinstance(vals, tuple):
                vals = ((vals,),)
            elif vals and not isinstance(vals[0], tuple):
                vals = (vals,)
            if not isinstance(forms, tuple):
                forms = ((forms,),)
            elif forms and not isinstance(forms[0], tuple):
                forms = (forms,)
            for ri in range(len(vals)):
                for ci in range(len(vals[ri])):
                    f, v = forms[ri][ci], vals[ri][ci]
                    if isinstance(f, str) and f.startswith("="):
                        formula_count += 1
                    if isinstance(v, int) and v < -2000000000:
                        errs.append((ws.Name, ri + 1, ci + 1, v))
                    elif isinstance(v, str) and v.strip() in EXCEL_ERRORS:
                        errs.append((ws.Name, ri + 1, ci + 1, v))
        version = str(excel.Version)
        com_formula_mismatches: List[str] = []
        ws_mr = wb.Worksheets("Master_Roadmap")
        for cell_ref, row_idx, col_idx, exp_formula, exp_val in EXPECTED_ROADMAP_FORMULAS:
            act_formula = str(ws_mr.Cells(row_idx, col_idx).Formula or "")
            act_val = ws_mr.Cells(row_idx, col_idx).Value
            if act_formula != exp_formula:
                com_formula_mismatches.append(f"{cell_ref} formula expected={exp_formula!r} actual={act_formula!r}")
            val_ok = isinstance(act_val, (int, float)) and not isinstance(act_val, bool) and int(act_val) == exp_val and act_val == exp_val
            if not val_ok:
                com_formula_mismatches.append(f"{cell_ref} COM value expected={exp_val!r} actual={act_val!r}")
        wb.Close(SaveChanges=False)
        ok = formula_count == len(EXPECTED_ROADMAP_FORMULAS) and len(errs) == 0 and len(com_formula_mismatches) == 0
        return ok, f"Excel COM v{version}: formulas={formula_count}, errors={errs}, b25_b30_mismatches={com_formula_mismatches}"
    except Exception as exc:  # pragma: no cover - environment COM safety
        return False, f"Excel COM invocation failed: {exc}"
    finally:
        if excel is not None:
            try:
                excel.Quit()
            except Exception:
                pass


def validate_master_roadmap(runner: QARunner, run_com: bool) -> Dict[str, List[List[str]]]:
    """Verifies Master_Roadmap.xlsx structure, stage hierarchy, OOXML hygiene, formulas, and Batch 4 slice status."""
    wb_f = openpyxl.load_workbook(ROADMAP_XLSX, data_only=False)
    wb_v = openpyxl.load_workbook(ROADMAP_XLSX, data_only=True)
    runner.check(wb_f.sheetnames == EXPECTED_ROADMAP_SHEETS, "Master_Roadmap.xlsx sheet names & order", f"actual={wb_f.sheetnames}")

    hidden_sheets = [sn for sn in wb_f.sheetnames if wb_f[sn].sheet_state != "visible"]
    runner.check(not hidden_sheets, "Master_Roadmap.xlsx all worksheets visible", f"hidden={hidden_sheets}")

    formulas, uncached, errs = 0, [], []
    formula_cells: List[Tuple[str, int, int]] = []
    grouped_cols, miss_w, col13, hidden_rc, unwrapped, clips = [], [], [], [], [], []
    with zipfile.ZipFile(ROADMAP_XLSX, "r") as zf:
        wb_xml = ET.fromstring(zf.read("xl/workbook.xml"))
        rels_xml = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
        r2t = {
            rel.attrib["Id"]: ("xl/" + rel.attrib["Target"].lstrip("/") if not rel.attrib["Target"].startswith("xl/") else rel.attrib["Target"])
            for rel in rels_xml
        }
        st_map = {
            sh.attrib["name"]: r2t[sh.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]]
            for sh in wb_xml.findall(".//m:sheet", OOXML_NS)
        }
        for sn in wb_f.sheetnames:
            ws_f, ws_v = wb_f[sn], wb_v[sn]
            sxml = ET.fromstring(zf.read(st_map[sn]))
            wmap: Dict[int, float] = {}
            for ce in sxml.findall(".//m:cols/m:col", OOXML_NS):
                a, b = int(ce.attrib["min"]), int(ce.attrib["max"])
                w = float(ce.attrib.get("width", 0))
                if a != b:
                    grouped_cols.append((sn, a, b))
                for ci in range(a, b + 1):
                    wmap[ci] = w
                    if ce.attrib.get("hidden") in ("1", "true", "True"):
                        hidden_rc.append((sn, f"C{ci}"))
            for c in range(1, ws_f.max_column + 1):
                if c not in wmap:
                    miss_w.append((sn, c))
                elif abs(wmap[c] - 13.0) < 0.05:
                    col13.append((sn, c))

            mw = {(mr.min_row, mr.min_col): sum(wmap.get(c, 15.0) for c in range(mr.min_col, mr.max_col + 1)) for mr in ws_f.merged_cells.ranges}
            for r in range(1, ws_f.max_row + 1):
                if ws_f.row_dimensions[r].hidden:
                    hidden_rc.append((sn, f"R{r}"))
                rh = ws_f.row_dimensions[r].height or 15.0
                max_lines = 1
                for c in range(1, ws_f.max_column + 1):
                    vf, vv = ws_f.cell(r, c).value, ws_v.cell(r, c).value
                    if isinstance(vf, str) and vf.startswith("="):
                        formulas += 1
                        formula_cells.append((sn, r, c))
                        if vv is None:
                            uncached.append((sn, r, c, vf))
                    if isinstance(vv, str) and vv.strip() in EXCEL_ERRORS:
                        errs.append((sn, r, c, vv))
                    elif isinstance(vv, int) and vv < -2000000000:
                        errs.append((sn, r, c, vv))
                    txt = str(vv if vv is not None else (vf if vf is not None else ""))
                    if txt:
                        al = ws_f.cell(r, c).alignment
                        if not (al and al.wrap_text):
                            unwrapped.append((sn, r, c))
                        eff_w = mw.get((r, c), wmap.get(c, 15.0))
                        cpl = max(int((eff_w - 2.0) * 0.92), 8)
                        est = sum(max(1, math.ceil(len(par) / cpl)) for par in txt.split("\n"))
                        max_lines = max(max_lines, est)
                if rh + 2.0 < (max_lines * 13.5 + 4) and max_lines > 1:
                    clips.append((sn, r, rh, max_lines))

    runner.check(formulas == len(EXPECTED_ROADMAP_FORMULAS), "Master_Roadmap.xlsx exact 6 live formulas present", f"expected={len(EXPECTED_ROADMAP_FORMULAS)}, actual={formulas}")
    expected_positions = [("Master_Roadmap", r, c) for _, r, c, _, _ in EXPECTED_ROADMAP_FORMULAS]
    runner.check(
        formula_cells == expected_positions,
        "Master_Roadmap!B25:B30 formulas located strictly in expected cells without relocation or extras",
        f"expected={expected_positions}, actual={formula_cells}",
    )
    ws_mr_f, ws_mr_v = wb_f["Master_Roadmap"], wb_v["Master_Roadmap"]
    for cell_ref, row_idx, col_idx, exp_formula, exp_val in EXPECTED_ROADMAP_FORMULAS:
        act_formula = ws_mr_f.cell(row_idx, col_idx).value
        act_cached = ws_mr_v.cell(row_idx, col_idx).value
        runner.check(
            act_formula == exp_formula,
            f"Master_Roadmap!{cell_ref} exact formula expression",
            f"expected={exp_formula!r}, actual={act_formula!r}",
        )
        cached_ok = (
            act_cached is not None
            and isinstance(act_cached, (int, float))
            and not isinstance(act_cached, bool)
            and act_cached == exp_val
        )
        runner.check(
            cached_ok,
            f"Master_Roadmap!{cell_ref} cached calculated result",
            f"expected={exp_val!r}, actual={act_cached!r}",
        )
    runner.check(not uncached and not errs, "Master_Roadmap.xlsx cached formula values & zero errors", f"uncached={uncached}, errs={errs}")
    runner.check(not grouped_cols and not miss_w and not col13, "Master_Roadmap.xlsx clean OOXML widths", f"grp={grouped_cols}, miss={miss_w}, col13={col13}")
    runner.check(not hidden_rc and not unwrapped and not clips, "Master_Roadmap.xlsx visible wrapped unclipped rows", f"hid={hidden_rc}, unwrap={unwrapped}, clips={clips}")

    if run_com:
        com_ok, com_msg = check_excel_com_recalc(ROADMAP_XLSX)
        runner.check(com_ok, "Master_Roadmap.xlsx read-only Excel COM recalculation", com_msg)

    rm_data = extract_workbook_text(ROADMAP_XLSX)
    mr_rows = rm_data["Master_Roadmap"]
    stages_found = [row[0].strip() for row in mr_rows[1:11]]
    runner.check(stages_found == EXPECTED_STAGES, "Master_Roadmap!A2:A11 preserves Stage 1..Stage 9 hierarchy", f"actual={stages_found}")

    stage_status_map = {row[0].strip(): row[3].strip().upper() for row in mr_rows[1:11]}
    runner.check(stage_status_map.get("Stage 1") == "COMPLETE", "Master_Roadmap Stage 1 COMPLETE")
    runner.check(stage_status_map.get("Stage 2") == "COMPLETE", "Master_Roadmap Stage 2 COMPLETE")
    runner.check("COMPLETE" in stage_status_map.get("Stage 3A", "") and "16.14" in stage_status_map.get("Stage 3A", ""), "Master_Roadmap Stage 3A Technical PG 16.14 PASS")
    runner.check(stage_status_map.get("Stage 3B") == "BLOCKED", "Master_Roadmap Stage 3B BLOCKED")
    for s_late in ["Stage 4", "Stage 5", "Stage 6", "Stage 7", "Stage 8", "Stage 9"]:
        runner.check(stage_status_map.get(s_late) == "NOT STARTED", f"Master_Roadmap {s_late} NOT STARTED", f"actual={stage_status_map.get(s_late)}")

    # Verify Batch 4 Slices 1..4 appear sequentially and none claim complete
    slice_rows: Dict[str, Tuple[int, str]] = {}
    for idx, row in enumerate(mr_rows, 1):
        label = row[0].strip()
        m = re.match(r"Batch 4\s*[-—–]\s*(Slice [1-4])", label, re.I)
        if m:
            slice_rows[m.group(1)] = (idx, row[3].strip().upper())
    runner.check(
        list(slice_rows.keys()) == ["Slice 1", "Slice 2", "Slice 3", "Slice 4"]
        and [slice_rows[f"Slice {i}"][0] for i in range(1, 5)] == sorted(slice_rows[f"Slice {i}"][0] for i in range(1, 5)),
        "Master_Roadmap Batch 4 Slices 1-4 in sequential order",
        f"slices={slice_rows}",
    )
    s1_st = slice_rows.get("Slice 1", (0, ""))[1]
    s2_st = slice_rows.get("Slice 2", (0, ""))[1]
    s3_st = slice_rows.get("Slice 3", (0, ""))[1]
    s4_st = slice_rows.get("Slice 4", (0, ""))[1]
    runner.check(
        "COMPLETE" not in s1_st and ("ACCEPTED" in s1_st or "CLOSED" in s1_st) and "139/139" in s1_st,
        "Master_Roadmap Batch 4 Slice 1 remains ACCEPTED & CLOSED (139/139)",
        f"actual={s1_st}",
    )
    runner.check(
        "COMPLETE" not in s2_st and "ACCEPTED" in s2_st and "CLOSED" in s2_st and "DEC-022" in s2_st,
        "Master_Roadmap Batch 4 Slice 2 reflects ACCEPTED & CLOSED (DEC-022)",
        f"actual={s2_st}",
    )
    runner.check(
        "COMPLETE" not in s3_st and "ACCEPTED" in s3_st and "CLOSED" in s3_st and "DEC-023" in s3_st,
        "Master_Roadmap Batch 4 Slice 3 reflects ACCEPTED & CLOSED (DEC-023)",
        f"actual={s3_st}",
    )
    runner.check(
        "COMPLETE" not in s4_st and "ACCEPTED" in s4_st and "CLOSED" in s4_st and "DEC-024" in s4_st,
        "Master_Roadmap Batch 4 Slice 4 reflects ACCEPTED & CLOSED (DEC-024)",
        f"actual={s4_st}",
    )

    dt_text = "\n".join(" ".join(r) for r in rm_data["Dual_Track_Boundary"])
    runner.check(
        "Track 1" in dt_text and "Track 2" in dt_text and "ape_service" in dt_text and "AureoleBI_Project_Handover" in dt_text and "aureole_synth" in dt_text,
        "Dual_Track_Boundary preserves Track 1 & Track 2 isolation",
    )
    return rm_data


def normalize_md(txt: str) -> str:
    """Strips Markdown inline backticks and bold/italic asterisks while preserving underscores in identifiers."""
    return re.sub(r"[`*]", "", txt)


def semantic_governance_checks(
    runner: QARunner, texts: Dict[str, str], rm_data: Dict[str, List[List[str]]]
) -> None:
    """Checks MC-01..06, Stage 3B blocked, data receipt = 0, retired SMAPs, Slice order, errata deferral, and PG isolation."""
    wb_trk = openpyxl.load_workbook(TRACKER_XLSX, data_only=True)
    ws_mc = wb_trk["Management_Confirmations"]
    tracker_mc_statuses = {
        str(ws_mc.cell(r, 1).value).strip(): str(ws_mc.cell(r, 7).value).strip().upper()
        for r in range(2, ws_mc.max_row + 1)
        if ws_mc.cell(r, 1).value
    }
    ws_dr = wb_trk["Data_Request_Tracker"]
    tracker_received_dates = [str(ws_dr.cell(r, 7).value or "").strip() for r in range(2, ws_dr.max_row + 1)]
    runner.check(
        len(tracker_mc_statuses) == 6 and all("PENDING" in v for v in tracker_mc_statuses.values()),
        "Upstream Data_Collection_Tracker confirms all 6 MCs remain PENDING",
        f"statuses={tracker_mc_statuses}",
    )
    runner.check(
        all(not d or "PENDING" in d.upper() for d in tracker_received_dates),
        "Upstream Data_Collection_Tracker confirms 0 company files received",
        f"dates={tracker_received_dates}",
    )

    for doc_name, txt in texts.items():
        clean = normalize_md(txt)

        # MC-01..MC-06 representation
        missing_mcs = [f"MC-{i:02d}" for i in range(1, 7) if not re.search(rf"MC-0?{i}\b", clean)]
        if doc_name == "Master_Roadmap.xlsx":
            has_mcs = ("MC-01" in clean and "MC-06" in clean and "PENDING" in clean.upper())
            runner.check(has_mcs, f"{doc_name} covers MC-01..MC-06 pending gates")
        else:
            runner.check(not missing_mcs, f"{doc_name} explicitly lists MC-01 through MC-06", f"missing={missing_mcs}")

        # Verify MCs are not declared currently confirmed/approved (distinguishing future Stage 9 prerequisite 'MC-01 confirmed')
        false_mc_hits = []
        for m in re.finditer(r"MC-0[1-6][^.\n;]{0,60}\b(?:CONFIRMED|SIGNED OFF|APPROVED BY MANAGEMENT)\b", clean, re.I):
            ctx = clean[max(0, m.start() - 35):m.end() + 20]
            if not re.search(r"PENDING|NOT\s+|NEVER|APE\s+Pilot\s+approved\s*\+\s*MC-01\s+confirmed|until|unless", ctx, re.I):
                false_mc_hits.append(ctx)
        runner.check(not false_mc_hits, f"{doc_name} does not misrepresent MC-01..06 as approved", f"hits={false_mc_hits}")

        runner.check("Stage 3B" in clean and "BLOCKED" in clean.upper(), f"{doc_name} explicitly maintains Stage 3B BLOCKED status")
        false_s3b = [
            m.group(0)
            for m in re.finditer(r"Stage 3B[^.\n]{0,40}\b(?:READY FOR EXECUTION|IS READY|UNBLOCKED|PASSED)\b", clean, re.I)
            if not re.search(r"NOT\s+unblock|without\s+unblock|until|BLOCKED", clean[max(0, m.start() - 35):m.end() + 20], re.I)
        ]
        runner.check(not false_s3b, f"{doc_name} has zero false Stage 3B unblocked claims", f"hits={false_s3b}")

        # Real data receipt & ingestion must not be marked complete
        false_ingest = re.search(r"(?:real[- ]data ingestion|PM01|PM06|PM05|PM04)[^.\n]{0,45}\b(?:RECEIVED|INGESTED|COMPLETE)\b", clean, re.I)
        if false_ingest:
            context = clean[max(0, false_ingest.start() - 30):false_ingest.end() + 30]
            is_bad = not re.search(r"\b0\b|zero|NOT|pending|unreceived|no\s+|without", context, re.I)
            runner.check(not is_bad, f"{doc_name} does not report company files received or ingestion complete", f"context={context!r}")
        else:
            runner.check(True, f"{doc_name} does not report company files received or ingestion complete")

        # Track 1 and Track 2 separation
        runner.check(
            "Track 1" in clean and "Track 2" in clean and ("AureoleBI_Project_Handover" in clean or "aureole_synth" in clean),
            f"{doc_name} maintains Track 1 vs Track 2 distinction",
        )

        # Retired SMAP-123 / SMAP-125 check
        for smap_id in ("SMAP-123", "SMAP-125"):
            for m in re.finditer(re.escape(smap_id), clean):
                ctx = clean[max(0, m.start() - 40):m.end() + 70]
                ok_ret = bool(re.search(r"retire|excl|never|remove|not\s+reus|not\s+used|no\s+reuse", ctx, re.I))
                runner.check(ok_ret, f"{doc_name} mentions retired {smap_id} strictly as retired/excluded", f"ctx={ctx!r}")
        runner.check("SMAP-123" in clean and "SMAP-125" in clean, f"{doc_name} explicitly preserves SMAP-123/SMAP-125 retirement rule")

        # Batch 4 Slices 1..4 sequential presence checked cleanly on dedicated lines/rows (ignoring summary headers like 'Slices 1-4')
        if doc_name == "Master_Roadmap.xlsx":
            slice_labels = [
                row[0].strip()
                for row in rm_data["Master_Roadmap"]
                if re.match(r"Batch 4\s*[-—–]\s*Slice [1-4]$", row[0].strip(), re.I)
            ]
            runner.check(
                slice_labels == ["Batch 4 - Slice 1", "Batch 4 - Slice 2", "Batch 4 - Slice 3", "Batch 4 - Slice 4"],
                f"{doc_name} lists Batch 4 Slices 1-4 sequentially",
                f"rows={slice_labels}",
            )
        elif doc_name in ("Project_Status.md", "Remaining_Work_Register.md"):
            slice_lines = re.findall(r"(?m)^(?:[1-4]\.\s+Slice [1-4]\b|\|\s*B4-SLICE-[1-4]\s*\(Slice [1-4]\)).*", clean)
            seq = [re.search(r"\b(Slice [1-4])\b", ln).group(1) for ln in slice_lines]
            runner.check(
                seq == ["Slice 1", "Slice 2", "Slice 3", "Slice 4"],
                f"{doc_name} lists Batch 4 Slices 1-4 sequentially",
                f"found={seq}",
            )
        else:
            pos = [clean.find(s) for s in ("Slice 1", "Slice 2", "Slice 3", "Slice 4")]
            runner.check(all(p >= 0 for p in pos) and pos == sorted(pos), f"{doc_name} lists Batch 4 Slices 1-4 sequentially", f"positions={pos}")

        # Upstream errata deferred & isolated PG 16.14 testing
        runner.check(bool(re.search(r"errata|REM-TECH-02", clean, re.I)) and bool(re.search(r"defer", clean, re.I)), f"{doc_name} marks upstream errata deferred")
        runner.check("16.14" in clean and bool(re.search(r"isolated", clean, re.I)), f"{doc_name} restricts PostgreSQL execution to isolated PG 16.14")


def check_decision_log_dec020(runner: QARunner, dec_text: str) -> None:
    """Verifies DEC-001..DEC-025 preservation, DEC-020 guards, DEC-021..DEC-024 history, and DEC-025 documentation errata."""
    missing_decs = [f"DEC-{i:03d}" for i in range(1, 26) if f"DEC-{i:03d}" not in dec_text]
    runner.check(not missing_decs, "Decision_Log.md contains sequential DEC-001 through DEC-025", f"missing={missing_decs}")

    for dec_id, needle, label in [
        ("DEC-005", "Validated on PostgreSQL 16.14 only; 15 not tested; still pending MC-03.", "DEC-005 clarifies PG 16.14 validation & MC-03 pending"),
        ("DEC-007", "SUPERSEDED (technical issues closed; ISS-3A-03 closed PASS per DEC-018)", "DEC-007 marked SUPERSEDED by DEC-018"),
        ("DEC-013", "status line superseded by DEC-018", "DEC-013 status line marked superseded by DEC-018"),
        ("DEC-014", "ISS-3A-03 \"remains OPEN\" superseded by DEC-018", "DEC-014 OPEN status marked superseded by DEC-018"),
        ("DEC-015", "SUPERSEDED by DEC-018 (NOT EXECUTED result replaced by 17/17 PASS on PG 16.14)", "DEC-015 marked SUPERSEDED by DEC-018"),
        ("DEC-017", "\"keep ISS-3A-03 OPEN\" superseded by DEC-018", "DEC-017 OPEN clause marked superseded by DEC-018"),
    ]:
        dm = re.search(rf"{dec_id}.*?(?=\n\| \*\*DEC-|\Z)", dec_text, re.DOTALL)
        dclean = normalize_md(dm.group(0)) if dm else ""
        runner.check(needle in dclean, label)

    dec20_match = re.search(r"DEC-020.*?(?=\n\| \*\*DEC-|\Z)", dec_text, re.DOTALL)
    dec20 = dec20_match.group(0) if dec20_match else ""
    checks = [
        ("approved scope (`4` slices)" in dec20.lower() or ("four-slice" in dec20.lower() or "4" in dec20 and "slice" in dec20.lower()), "DEC-020 records 4-slice scope approval"),
        ("existing" in dec20.lower() and "director" in dec20.lower() and "04_batch_4" in dec20.lower(), "DEC-020 records existing-folder convention / no 04_Batch_4"),
        ("management" in dec20.lower() and "00_Project_Management" in dec20, "DEC-020 records approved management registry updates"),
        ("errata" in dec20.lower() and "defer" in dec20.lower(), "DEC-020 records upstream errata deferred"),
        ("isolated" in dec20.lower() and "16.14" in dec20, "DEC-020 records isolated PostgreSQL 16.14 testing rule"),
        ("sequential" in dec20.lower() and "review" in dec20.lower(), "DEC-020 enforces sequential execution & per-slice review"),
        ("0/52" in dec20 or ("not" in dec20.lower() and "business requirement" in dec20.lower()), "DEC-020 clarifies scope approval does not approve business requirements"),
        ("not" in dec20.lower() and "unblock stage 3b" in dec20.lower(), "DEC-020 clarifies Stage 3B remains blocked"),
        ("production" in dec20.lower() and "git push" in dec20.lower() and ("no" in dec20.lower() or "not" in dec20.lower()), "DEC-020 prohibits prod deploy, real-data ingestion, and Git push"),
        ("2026-" in dec20, "DEC-020 records verified execution date"),
    ]
    for cond, label in checks:
        runner.check(cond, label)

    dec21_match = re.search(r"DEC-021.*?(?=\n\| \*\*DEC-|\Z)", dec_text, re.DOTALL)
    dec21 = dec21_match.group(0) if dec21_match else ""
    runner.check(
        "124/124" in dec21 and "139/139" in dec21 and "ACCEPTED & CLOSED" in dec21,
        "DEC-021 preserves Slice 1 historical 124/124 & reconciled 139/139 acceptance",
    )

    dec22_match = re.search(r"DEC-022.*?(?=\n\| \*\*DEC-|\Z)", dec_text, re.DOTALL)
    dec22 = dec22_match.group(0) if dec22_match else ""
    dec22_clean = normalize_md(dec22)
    dec22_checks = [
        ("b161c69092d2ee690fa6ad2414ea6407af5449bb" in dec22_clean and "ACCEPTED & CLOSED" in dec22_clean, "DEC-022 preserves Slice 2 ACCEPTED & CLOSED with commit b161c69..."),
        ("a8e39d2b92b265b7bde9b4d6719b4616656a8d25" in dec22_clean, "DEC-022 preserves Track 1 onboarding package commit a8e39d2..."),
        ("APPROVED SCOPE" in dec22_clean and "IN PROGRESS" in dec22_clean and "Slice 3" in dec22_clean, "DEC-022 preserves historical Slice 3 APPROVED SCOPE — IN PROGRESS"),
        ("PM01" in dec22_clean and "PM04" in dec22_clean and "PM05" in dec22_clean and "PM06" in dec22_clean and "PM11" in dec22_clean and "PM12" in dec22_clean and "SCR" in dec22_clean, "DEC-022 restricts Slice 3 to PM01/PM04/PM05/PM06 & rejects PM11/PM12 absent SCR"),
        ("synthetic" in dec22_clean.lower() and "Slice 4" in dec22_clean and "NOT STARTED" in dec22_clean, "DEC-022 preserves historical synthetic-only Slice 3 and Slice 4 NOT STARTED"),
    ]
    for cond, label in dec22_checks:
        runner.check(cond, label)

    dec23_match = re.search(r"DEC-023.*?(?=\n\| \*\*DEC-|\Z)", dec_text, re.DOTALL)
    dec23 = dec23_match.group(0) if dec23_match else ""
    dec23_clean = normalize_md(dec23)
    dec23_checks = [
        ("6709d34858d861657f34b28e308bf9898e5af4fb" in dec23_clean and "61473e064caa525ba4104a6246913602302635fe" in dec23_clean and "ACCEPTED & CLOSED" in dec23_clean, "DEC-023 preserves Slice 3 ACCEPTED & CLOSED with commits 61473e0... & 6709d34..."),
        ("AUTHORIZED TO START" in dec23_clean and "Slice 4" in dec23_clean, "DEC-023 preserves historical Slice 4 AUTHORIZED TO START"),
        ("REQ-KPI-09" in dec23_clean and "quantity" in dec23_clean and "line_cost_inr" in dec23_clean, "DEC-023 preserves quantity & line_cost_inr source fields for REQ-KPI-09"),
        ("0/9" in dec23_clean and "pre-validation" in dec23_clean.lower() and "dashboard" in dec23_clean.lower(), "DEC-023 keeps Slice 4 restricted to pre-validation KPI spec & prohibits dashboards"),
    ]
    for cond, label in dec23_checks:
        runner.check(cond, label)

    dec24_match = re.search(r"DEC-024.*?(?=\n\| \*\*DEC-|\Z)", dec_text, re.DOTALL)
    dec24 = dec24_match.group(0) if dec24_match else ""
    dec24_clean = normalize_md(dec24)
    dec24_checks = [
        ("10d5d9c155a86996035458ea1429e4c46554454b" in dec24_clean and "42cf4942b908edb7f8244053cd0d057330ed8da0" in dec24_clean and "ACCEPTED & CLOSED" in dec24_clean, "DEC-024 records Slice 4 ACCEPTED & CLOSED with commit 10d5d9c... & parent 42cf494..."),
        ("148/148" in dec24_clean and "11/11" in dec24_clean and "155/155" in dec24_clean and "91/91" in dec24_clean and "62/62" in dec24_clean and "10/10" in dec24_clean, "DEC-024 records Slice 4 post-commit QA & baseline evidence"),
        ("PROPOSED — TECHNICAL SPEC ONLY" in dec24_clean and "BLOCKED — PENDING DEFINITION" in dec24_clean and "REQ-KPI-03" in dec24_clean and "zero executable SQL" in dec24_clean, "DEC-024 preserves proposed specs and MTBF zero-SQL hard hold"),
        ("REQ-KPI-09" in dec24_clean and "CONDITIONAL TIER 2" in dec24_clean and "PM12" in dec24_clean and "SCR" in dec24_clean and "quantity" in dec24_clean and "line_cost_inr" in dec24_clean, "DEC-024 preserves REQ-KPI-09 CONDITIONAL TIER 2 disabled status and retained source fields"),
        ("does NOT constitute management approval of any KPI" in dec24_clean and "0/9" in dec24_clean and "0/52" in dec24_clean, "DEC-024 clarifies closure does not approve any KPI (0/9) or requirement (0/52)"),
        ("Stage 3B" in dec24_clean and "BLOCKED" in dec24_clean and "Stage 5" in dec24_clean and "NOT STARTED" in dec24_clean and "Next Authorized Scope" in dec24_clean and "KPI promotion" in dec24_clean and "dashboard development" in dec24_clean.lower(), "DEC-024 preserves Stage 3B BLOCKED, Stage 5 NOT STARTED, and narrow next authorized scope"),
    ]
    for cond, label in dec24_checks:
        runner.check(cond, label)

    dec25_match = re.search(r"DEC-025.*?(?=\n\| \*\*DEC-|\Z)", dec_text, re.DOTALL)
    dec25 = dec25_match.group(0) if dec25_match else ""
    dec25_clean = normalize_md(dec25)
    dec25_checks = [
        ("APPROVED (Documentation Only)" in dec25_clean and "G-02–G-06" in dec25_clean and "S-01–S-03" in dec25_clean, "DEC-025 records approved documentation-only governance errata (G-02..G-06, S-01..S-03)"),
        ("0/52" in dec25_clean and "0/9" in dec25_clean and "Stage 3B (BLOCKED)" in dec25_clean and "Stage 5 (NOT STARTED)" in dec25_clean and "10/10" in dec25_clean, "DEC-025 preserves unchanged MC/REQ/KPI/Stage/baseline statuses"),
        ("not archived in" in dec25_clean and "verify_stage3a_v2.py" in dec25_clean and "build_data_dictionary.py" in dec25_clean, "DEC-025 documents external audit & scratch script provenance accurately"),
    ]
    for cond, label in dec25_checks:
        runner.check(cond, label)


def check_links_and_cross_consistency(runner: QARunner, texts: Dict[str, str]) -> None:
    """Verifies internal file:// links in PM markdown records and cross-record metric consistency."""
    for fn, path in [("Project_Status.md", STATUS_MD), ("Remaining_Work_Register.md", REMAINING_MD), ("Decision_Log.md", DECISION_MD)]:
        txt = texts[fn]
        links = re.findall(r"file:///([^)#\s]+)", txt)
        broken = []
        for lk in links:
            norm_lk = lk.replace("\\", "/")
            if norm_lk.lower().startswith("d:/aureolebi/"):
                cand = ROOT / norm_lk[len("d:/aureolebi/"):]
            else:
                cand = Path(lk)
            if not cand.exists():
                broken.append(lk)
        runner.check(not broken, f"{fn} internal file:// links valid", f"total={len(links)}, broken={broken}")

    # Cross-check exact numbers from Batch 2 & 3 evidence files (ignoring Markdown backticks)
    all_pm = normalize_md("\n".join(texts.values()))
    for pattern, desc in [
        (r"\b14\s+(?:base\s+)?tables\b", "Schema 14 tables reflected"),
        (r"\b130\s+(?:cols|columns)\b", "Schema 130 columns reflected"),
        (r"\b16\s+(?:FKs|foreign keys)\b", "Schema 16 FKs reflected"),
        (r"\b15\s+(?:idx_\*|reporting\s+)?indexes\b", "Schema 15 reporting indexes reflected"),
        (r"\b2\s+views\b", "Schema 2 views reflected"),
        (r"\b4\s+triggers\b", "Schema 4 triggers reflected"),
        (r"\b17/17\b", "PG 16.14 17/17 test groups reflected"),
        (r"\b52\b", "Batch 2 52 requirements reflected"),
        (r"\b195\b", "Batch 3 195 active SMAP rows reflected"),
        (r"\b174\b", "Batch 3 174 field requirements reflected"),
        (r"\b91/91\b", "Batch 3 91/91 QA history reflected"),
    ]:
        runner.check(bool(re.search(pattern, all_pm, re.I)), desc)

    # Verify DEC-022, DEC-023, & DEC-024 synchronization across Project_Status.md and Remaining_Work_Register.md
    for doc_fn in ("Project_Status.md", "Remaining_Work_Register.md"):
        doc_clean = normalize_md(texts[doc_fn])
        runner.check(
            "DEC-022" in doc_clean
            and "DEC-023" in doc_clean
            and "DEC-024" in doc_clean
            and "b161c69092d2ee690fa6ad2414ea6407af5449bb" in doc_clean
            and "a8e39d2b92b265b7bde9b4d6719b4616656a8d25" in doc_clean
            and "61473e064caa525ba4104a6246913602302635fe" in doc_clean
            and "6709d34858d861657f34b28e308bf9898e5af4fb" in doc_clean
            and "42cf4942b908edb7f8244053cd0d057330ed8da0" in doc_clean
            and "10d5d9c155a86996035458ea1429e4c46554454b" in doc_clean
            and "ACCEPTED & CLOSED" in doc_clean
            and "0/9" in doc_clean
            and "PROPOSED — TECHNICAL SPEC ONLY" in doc_clean
            and "BLOCKED — PENDING DEFINITION" in doc_clean
            and "CONDITIONAL TIER 2" in doc_clean
            and "REQ-KPI-03" in doc_clean
            and "REQ-KPI-09" in doc_clean
            and "quantity" in doc_clean
            and "line_cost_inr" in doc_clean
            and "PM12" in doc_clean
            and "SCR" in doc_clean
            and "Stage 5" in doc_clean
            and "NOT STARTED" in doc_clean
            and "124/124" in doc_clean
            and "139/139" in doc_clean
            and "148/148" in doc_clean
            and "11/11" in doc_clean,
            f"{doc_fn} synchronized with DEC-022..DEC-024, commit hashes, Slice 1-4 closures, KPI statuses, and 0/9 guard",
        )

    # Verify Track 2 historical caveats remain marked unresolved in Remaining_Work_Register & Project_Status
    rem_txt = texts["Remaining_Work_Register.md"]
    runner.check("julianday" in rem_txt and "unexecuted" in rem_txt.lower() and "browser" in rem_txt.lower() and "manifest" in rem_txt.lower(), "Remaining_Work_Register.md documents unresolved Track 2 historical caveats")
    for rem_id in ("REM-TECH-01", "REM-TECH-02", "REM-DOC-01", "REM-DOC-02"):
        runner.check(rem_id in rem_txt, f"Remaining_Work_Register.md preserves {rem_id}")

    # Verify Project_Charter.md §5 Track 1 alignment & 2026-12-02 snapshot headers (DEC-025)
    charter_txt = (PM_DIR / "Project_Charter.md").read_text(encoding="utf-8")
    charter_dirs = [
        "00_Project_Management/",
        "01_Requirements_and_Stakeholders/",
        "02_Business_Problems_and_Requirements/",
        "02_Data_Readiness/",
        "03_Database_Architecture/",
        "03_Data_Requirements/",
        "docs/",
        "source_docs/",
        "scripts/",
    ]
    runner.check(
        all(d in charter_txt for d in charter_dirs)
        and "PostgreSQL `16.14` (`ISS-3A-03` closed)" in charter_txt
        and "Stage 3B remains `BLOCKED`" in charter_txt,
        "Project_Charter.md §5 Track 1 aligns 9 root directories & PG 16.14 PASS (DEC-025)",
    )
    snapshot_files = [
        "Immediate_Execution_Summary.md",
        "Workspace_Inspection_Report.md",
        "Management_Walkthrough_Guide.md",
        "Management_Meeting_Agenda.md",
        "Stakeholder_Responsibility_Matrix.md",
    ]
    for sf in snapshot_files:
        first_line = (PM_DIR / sf).read_text(encoding="utf-8").splitlines()[0].strip()
        runner.check(
            first_line == "> Snapshot as of 2026-12-02. Current state: see Project_Status.md.",
            f"{sf} starts with 2026-12-02 snapshot notice (DEC-025)",
            f"actual={first_line!r}",
        )

    # Verify no prohibited 04_Batch_4 dir created and all protected baselines unchanged
    runner.check(not (ROOT / "04_Batch_4").exists(), "No prohibited 04_Batch_4 directory created")
    for path, exp_hash in PROTECTED_BASELINES.items():
        actual = sha256_file(path)
        runner.check(actual == exp_hash, f"Protected baseline untouched: {path.relative_to(ROOT)}", f"sha256={actual[:16]}...")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Batch 4 Slice 1 PM & governance consistency (read-only).")
    parser.add_argument("--no-com", action="store_true", help="Skip Excel COM read-only recalculation check.")
    args = parser.parse_args()

    runner = QARunner()
    for p in REQUIRED_FILES:
        runner.check(p.exists(), f"Management record exists: {p.relative_to(ROOT)}")

    if not all(p.exists() for p in REQUIRED_FILES):
        return runner.summary()

    rm_data = validate_master_roadmap(runner, run_com=not args.no_com)
    rm_blob = "\n".join("\t".join(r) for sn, rows in rm_data.items() for r in rows)

    texts = {
        "Master_Roadmap.xlsx": rm_blob,
        "Project_Status.md": STATUS_MD.read_text(encoding="utf-8"),
        "Remaining_Work_Register.md": REMAINING_MD.read_text(encoding="utf-8"),
        "Decision_Log.md": DECISION_MD.read_text(encoding="utf-8"),
    }

    semantic_governance_checks(runner, texts, rm_data)
    check_decision_log_dec020(runner, texts["Decision_Log.md"])
    check_links_and_cross_consistency(runner, texts)

    return runner.summary()


if __name__ == "__main__":
    sys.exit(main())
