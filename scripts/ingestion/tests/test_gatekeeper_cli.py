"""Comprehensive regression QA & security test suite for Batch 4 Slice 3 (AUD-01..AUD-07)."""

from __future__ import annotations

import hashlib
import io
import json
import os
import re
import subprocess
import sys
import zipfile
import zlib
from pathlib import Path
from typing import Dict, Tuple

import openpyxl
import pytest

import scripts.ingestion as ingestion_pkg
import scripts.ingestion.contracts as contracts
import scripts.ingestion.pii_scanner as pii_scanner
from scripts.ingestion import scan_file_for_pii
from scripts.ingestion.contracts import (
    ALLOWED_SQL_FIELD_IDS,
    EXIT_PASS_ZERO_PII,
    EXIT_PII_REJECTED,
    EXIT_RECEIPT_OR_SCOPE_REJECTED,
    OUTCOME_FAIL_PII_REJECTED,
    OUTCOME_PASS_ZERO_PII,
    OUTCOME_REJECTED_CONTRACT,
    RECEIPT_REGISTER_COLUMNS,
    REDACTED_HEADER_PLACEHOLDER,
)
from scripts.ingestion.gatekeeper_cli import run_gatekeeper, run_scan_pii, run_verify_receipt
from scripts.ingestion.receipt_verifier import verify_receipt_manifest

REPO_ROOT = Path(__file__).resolve().parents[3]
FIXTURES_DIR = REPO_ROOT / "scripts" / "ingestion" / "fixtures"
CLEAN_FIXTURES_DIR = FIXTURES_DIR / "clean"
NEG_FIXTURES_DIR = FIXTURES_DIR / "negative"


def _isolate_fixtures_root(monkeypatch: pytest.MonkeyPatch, target_root: Path) -> None:
    """Restricts test bundles cleanly to tmp_path while leaving default production containment intact."""
    monkeypatch.setattr(contracts, "PERMITTED_FIXTURES_DIR", target_root)


def _write_synthetic_bundle(
    base_dir: Path,
    *,
    rel_folder: str,
    dataset_id: str,
    batch_id: str,
    ext: str,
    payload: bytes,
    manifest_overrides: Dict[str, object] | None = None,
) -> Tuple[Path, Path]:
    """Creates a synthetic payload and matching manifest inside base_dir for isolated testing."""
    sha = hashlib.sha256(payload).hexdigest().lower()
    filename = f"{dataset_id}_{batch_id}_{sha[:8]}.{ext}"
    target_dir = base_dir / rel_folder
    target_dir.mkdir(parents=True, exist_ok=True)
    target_file = target_dir / filename
    target_file.write_bytes(payload)

    manifest: Dict[str, object] = {
        "batch_id": batch_id,
        "dataset_id": dataset_id,
        "file_format": ext.upper(),
        "original_filename": filename,
        "file_relpath": f"{rel_folder}/{filename}",
        "raw_storage_relpath": f"data/raw/{batch_id}/{filename}",
        "sha256_checksum": sha,
        "file_size_bytes": len(payload),
        "target_entity_code": "APE",
        "source_system_tag": "SYNTH_TEST_SRC",
        "mc06_release_ref": "SYNTH-MC06-999",
        "received_date": "2026-12-05",
        "data_classification": "SYNTHETIC_FIXTURE",
    }
    if manifest_overrides:
        manifest.update(manifest_overrides)

    manifest_path = target_dir / f"{dataset_id}_{batch_id}_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    return manifest_path, target_file


def _build_pdf_bytes(text_body: str, *, encrypted: bool = False, extra_trailer: bytes = b"") -> bytes:
    """Constructs minimal synthetic PDF payloads for positive and fail-closed tests."""
    if not text_body:
        return b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n"
    comp = zlib.compress(f"BT /F1 10 Tf 72 720 Td ({text_body}) Tj ET".encode("latin-1"))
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
        + extra_trailer
        + b"/Root 1 0 R >>\n%%EOF\n"
    )


def _assert_sql_quarantine_contract(payload: dict) -> None:
    """Verifies PII_BLOCK payload matches staging.dq_quarantine trigger contract."""
    assert set(payload.keys()) == {
        "schema_version",
        "redacted",
        "raw_sample_stored",
        "flagged_rule",
        "flagged_field_names",
        "flagged_row_count",
    }
    assert payload["schema_version"] == "1"
    assert payload["redacted"] is True
    assert payload["raw_sample_stored"] is False
    assert re.match(r"^(CP-0[1-4]|ANON-0[1-5])$", payload["flagged_rule"])
    fields = payload["flagged_field_names"]
    assert isinstance(fields, list) and len(fields) >= 1
    assert len(fields) == len(set(fields))
    assert all(f in ALLOWED_SQL_FIELD_IDS for f in fields)
    assert isinstance(payload["flagged_row_count"], int) and payload["flagged_row_count"] >= 1


# ---------------------------------------------------------------------------
# Committed Track 1 Fixtures (Positive & Negative Baseline Tests)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "manifest_rel,expected_format",
    [
        ("clean/PM01_manifest.json", "CSV"),
        ("clean/PM04_txt_manifest.json", "TXT"),
        ("clean/PM04_pdf_manifest.json", "PDF"),
        ("clean/PM05_manifest.json", "XLSX"),
        ("clean/PM06_manifest.json", "CSV"),
    ],
)
def test_committed_clean_track1_fixtures_pass_zero_pii(manifest_rel: str, expected_format: str) -> None:
    """Approved Track 1 clean synthetic fixtures pass receipt verification and ANON-01..05 checks."""
    exit_code, result = run_gatekeeper(FIXTURES_DIR / manifest_rel, FIXTURES_DIR)
    assert exit_code == EXIT_PASS_ZERO_PII
    assert result["outcome"] == OUTCOME_PASS_ZERO_PII
    assert result["receipt"]["accepted"] is True
    assert result["scan"]["file_format"] == expected_format
    assert result["scan"]["total_violation_hits"] == 0
    assert result["scan"]["sql_quarantine_payload"] is None
    assert result["receipt_register_row"]["Anonymisation Verified (CP-02)?"] == "YES"


def test_committed_negative_fixtures_fail_closed_with_zero_leakage() -> None:
    """Committed negative PM06, PM04 (LZW/Hex), and PM05 (multi-surface) fixtures fail closed cleanly."""
    exit_code, result = run_gatekeeper(NEG_FIXTURES_DIR / "PM06_pii_manifest.json", FIXTURES_DIR)
    assert exit_code == EXIT_PII_REJECTED
    assert result["outcome"] == OUTCOME_FAIL_PII_REJECTED
    _assert_sql_quarantine_contract(result["scan"]["sql_quarantine_payload"])
    serialized = json.dumps(result)
    for forbidden_secret in ("Synthetic Unmasked Name", "synth.user@invalid.example", "9876543210"):
        assert forbidden_secret not in serialized

    for neg_manifest, forbidden in [
        ("PM04_lzw_filter_manifest.json", ()),
        ("PM04_hex_pii_manifest.json", ("hex.pii@synth.invalid",)),
        (
            "PM05_multi_surface_pii_manifest.json",
            ("creator.pii@synth.invalid", "tab.pii@synth.invalid", "formula.pii@synth.invalid", "9876543210", "link.pii@synth.invalid", "def.pii@synth.invalid", "ABCDE1234F"),
        ),
    ]:
        rc, res = run_gatekeeper(NEG_FIXTURES_DIR / neg_manifest, FIXTURES_DIR)
        assert rc == EXIT_PII_REJECTED
        assert res["outcome"] == OUTCOME_FAIL_PII_REJECTED
        _assert_sql_quarantine_contract(res["scan"]["sql_quarantine_payload"])
        raw_out = json.dumps(res)
        for token in forbidden:
            assert token not in raw_out


# ---------------------------------------------------------------------------
# AUD-01: Eliminate Arbitrary SCR Authorization
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("dataset_id", ["PM11", "PM12"])
@pytest.mark.parametrize(
    "scr_value",
    [
        None,
        "",
        "   ",
        "SCR-FAKE-001",
        "SCR-NONEXISTENT-999",
        "SCR-PENDING-01",
        "SCR-REJECTED-01",
        "SCR-REVOKED-01",
        "SCR-2026-001",
        "INVALID_SCR",
    ],
)
def test_aud01_pm11_pm12_always_rejected_regardless_of_scr_value(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, dataset_id: str, scr_value: str | None
) -> None:
    """AUD-01: PM11/PM12 fail unconditionally across CLI and API regardless of arbitrary SCR tokens."""
    _isolate_fixtures_root(monkeypatch, tmp_path)
    payload = b"assignment_id,ticket_id,engineer_id,visit_number\nA1,T1,ENG_001,1\n" if dataset_id == "PM11" else b"usage_id,ticket_id,part_sku,quantity\nU1,T1,SKU_01,1\n"
    manifest, data_file = _write_synthetic_bundle(
        tmp_path, rel_folder="tier2", dataset_id=dataset_id, batch_id="BATCH_20261205_001", ext="csv", payload=payload
    )

    rc_g, res_g = run_gatekeeper(manifest, tmp_path, approved_scr=scr_value)
    assert rc_g == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert res_g["outcome"] == OUTCOME_REJECTED_CONTRACT
    assert res_g["receipt"]["scr_override_ref"] is None

    rc_v, _ = run_verify_receipt(manifest, tmp_path, approved_scr=scr_value)
    assert rc_v == EXIT_RECEIPT_OR_SCOPE_REJECTED

    rc_s, _ = run_scan_pii(data_file.name, dataset_id, base_dir=data_file.parent, approved_scr=scr_value)
    assert rc_s == EXIT_RECEIPT_OR_SCOPE_REJECTED

    res_direct = scan_file_for_pii(data_file, dataset_id, approved_scr=scr_value)
    assert res_direct.status == OUTCOME_REJECTED_CONTRACT


def test_aud01_committed_pm11_and_cli_rejected_even_with_scr() -> None:
    """AUD-01: Subprocess CLI rejects committed PM11 and arbitrary --approved-scr on PM01."""
    for extra in ([], ["--approved-scr", "SCR-2026-001"], ["--approved-scr", "SCR-FAKE-001"]):
        proc = subprocess.run(
            [
                sys.executable, "-m", "scripts.ingestion.gatekeeper_cli", "gatekeep",
                "--manifest", str(NEG_FIXTURES_DIR / "PM11_unapproved_manifest.json"),
                "--base-dir", str(FIXTURES_DIR), *extra,
            ],
            cwd=REPO_ROOT, capture_output=True, text=True, check=False,
        )
        assert proc.returncode == EXIT_RECEIPT_OR_SCOPE_REJECTED
        assert proc.stderr == ""
        assert json.loads(proc.stdout)["outcome"] == OUTCOME_REJECTED_CONTRACT

    proc_pm01 = subprocess.run(
        [
            sys.executable, "-m", "scripts.ingestion.gatekeeper_cli", "gatekeep",
            "--manifest", str(CLEAN_FIXTURES_DIR / "PM01_manifest.json"),
            "--base-dir", str(FIXTURES_DIR), "--approved-scr", "SCR-2026-001",
        ],
        cwd=REPO_ROOT, capture_output=True, text=True, check=False,
    )
    assert proc_pm01.returncode == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert "SCR_AUTHORIZATION_DISABLED" in json.dumps(json.loads(proc_pm01.stdout))


# ---------------------------------------------------------------------------
# AUD-02: Fail-Closed PDF & XLSX Scanner Hardening
# ---------------------------------------------------------------------------


def test_aud02_pdf_filters_hex_utf16be_and_corrupted_streams_fail_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """AUD-02: PDFs with unsupported filters, corrupted streams, hex/UTF-16BE PII, or opaque glyphs fail closed."""
    _isolate_fixtures_root(monkeypatch, tmp_path)

    # Unsupported /ASCII85Decode & /JavaScript
    for idx, body in enumerate([
        b"%PDF-1.4\n1 0 obj << /Producer (SYNTH) >> endobj\n2 0 obj << /Filter /ASCII85Decode >>\nstream\n87cURD]i\"Ebo7\nendstream\nendobj\n%%EOF\n",
        b"%PDF-1.4\n1 0 obj << /JavaScript (app) >> endobj\n2 0 obj (SYNTH_OK) endobj\n%%EOF\n",
        b"%PDF-1.4\n1 0 obj << /Producer (SYNTH) >> endobj\n2 0 obj << /Filter /FlateDecode >>\nstream\nnot_valid_zlib\nendstream\nendobj\n%%EOF\n",
        b"%PDF-1.4\n1 0 obj << /Title (SYNTH) >> endobj\n2 0 obj\nstream\nBT <0001000200030004> Tj ET\nendstream\nendobj\n%%EOF\n",
    ]):
        p = tmp_path / f"bad_pdf_{idx}.pdf"
        p.write_bytes(body)
        res = scan_file_for_pii(p, "PM04")
        assert res.status == OUTCOME_FAIL_PII_REJECTED

    # UTF-16BE clean vs UTF-16BE PII inside literal & hex PDF strings
    clean_u16_hex = (b"\xfe\xff" + "SYNTHETIC APE WARRANTY".encode("utf-16-be")).hex().encode("ascii")
    p_clean_u16 = tmp_path / "clean_u16.pdf"
    p_clean_u16.write_bytes(b"%PDF-1.4\n1 0 obj << /Title <" + clean_u16_hex + b"> >> endobj\n%%EOF\n")
    assert scan_file_for_pii(p_clean_u16, "PM04").status == OUTCOME_PASS_ZERO_PII

    pii_u16_hex = (b"\xfe\xff" + "u16.leak@synth.invalid".encode("utf-16-be")).hex().encode("ascii")
    p_pii_u16 = tmp_path / "pii_u16.pdf"
    p_pii_u16.write_bytes(b"%PDF-1.4\n1 0 obj << /Title <" + pii_u16_hex + b"> >> endobj\n%%EOF\n")
    res_u16 = scan_file_for_pii(p_pii_u16, "PM04")
    assert res_u16.status == OUTCOME_FAIL_PII_REJECTED
    assert "u16.leak@synth.invalid" not in json.dumps(res_u16.to_dict())


def test_aud02_xlsx_macros_comments_formulas_hyperlinks_names_metadata(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """AUD-02: XLSX macro archives fail closed and synthetic PII in every XLSX surface triggers rejection."""
    _isolate_fixtures_root(monkeypatch, tmp_path)

    # Macro-enabled archive containing xl/vbaProject.bin
    base_xlsx = tmp_path / "macro.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["amc_contract_id", "unit_id", "customer_id"])
    ws.append(["A1", "U1", "CUST_SYNTH_1"])
    wb.save(base_xlsx)
    wb.close()
    macro_zip = io.BytesIO()
    with zipfile.ZipFile(base_xlsx, "r") as zin, zipfile.ZipFile(macro_zip, "w") as zout:
        for item in zin.infolist():
            zout.writestr(item, zin.read(item.filename))
        zout.writestr("xl/vbaProject.bin", b"FAKE_VBA_BLOB")
    macro_file = tmp_path / "has_macro.xlsx"
    macro_file.write_bytes(macro_zip.getvalue())
    res_macro = scan_file_for_pii(macro_file, "PM05")
    assert res_macro.status == OUTCOME_FAIL_PII_REJECTED
    assert any(v.match_type == "UNSUPPORTED_XLSX_MACRO_OR_EMBEDDED_CONTENT" for v in res_macro.violations)

    # Individual surfaces verified independently: sheet name, defined name, metadata, comment, hyperlink, formula
    def make_surface_xlsx(name: str, mutator) -> Path:
        xp = tmp_path / name
        w = openpyxl.Workbook()
        s = w.active
        s.title = "AMC"
        s.append(["amc_contract_id", "unit_id", "customer_id", "notes"])
        s.append(["A1", "U1", "CUST_SYNTH_1", "clean note"])
        mutator(w, s)
        w.save(xp)
        w.close()
        return xp

    surfaces = [
        ("sheet.xlsx", lambda w, s: setattr(s, "title", "APT_DATA")),
        ("defname.xlsx", lambda w, s: (w.defined_names.add if hasattr(w.defined_names, "add") else w.defined_names.append)(openpyxl.workbook.defined_name.DefinedName("DN1", attr_text='"d@synth.invalid"'))),
        ("meta.xlsx", lambda w, s: setattr(w.properties, "creator", "creator.leak@synth.invalid")),
        ("comment.xlsx", lambda w, s: setattr(s["D2"], "comment", openpyxl.comments.Comment("PAN ABCDE1234F", "Author"))),
        ("link.xlsx", lambda w, s: setattr(s["D2"], "hyperlink", "mailto:href@synth.invalid")),
        ("formula.xlsx", lambda w, s: setattr(s["D2"], "value", '="f@synth.invalid"')),
        ("footer.xlsx", lambda w, s: setattr(s.oddFooter.center, "text", "Call 9876543210")),
    ]
    for fname, fn in surfaces:
        xp = make_surface_xlsx(fname, fn)
        r = scan_file_for_pii(xp, "PM05")
        assert r.status == OUTCOME_FAIL_PII_REJECTED, f"Failed to flag XLSX surface: {fname}"


# ---------------------------------------------------------------------------
# AUD-03: Enforce Scope in Public Python APIs
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("bad_dataset", ["PM11", "PM12", "M01", "I01", "UNKNOWN", ""])
def test_aud03_public_scan_file_for_pii_blocks_unapproved_datasets(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, bad_dataset: str
) -> None:
    """AUD-03: Direct Python API calls to scan_file_for_pii cannot bypass Track 1 dataset scope."""
    _isolate_fixtures_root(monkeypatch, tmp_path)
    sample = tmp_path / "sample.csv"
    sample.write_text("ticket_id,unit_id\nT1,U1\n", encoding="utf-8")
    res = scan_file_for_pii(sample, bad_dataset)
    assert res.status == OUTCOME_REJECTED_CONTRACT
    assert not hasattr(ingestion_pkg, "_scan_verified_bytes")


def test_aud03_direct_api_rejects_files_outside_fixtures_without_override(tmp_path: Path) -> None:
    """AUD-03/04: Unpatched scan_file_for_pii rejects external paths outside fixtures directory."""
    outside = tmp_path / "external_pm01.csv"
    outside.write_text("unit_id,customer_id\nU1,CUST_1\n", encoding="utf-8")
    res = scan_file_for_pii(outside, "PM01")
    assert res.status == OUTCOME_REJECTED_CONTRACT


# ---------------------------------------------------------------------------
# AUD-04: Hardened Containment, Ancestor Checks & Windows NTFS Junctions
# ---------------------------------------------------------------------------


def test_aud04_external_dirs_and_missing_base_dir_rejected(tmp_path: Path) -> None:
    """AUD-04: Real CLI rejects external --base-dir, external --manifest, and missing scan-pii --base-dir."""
    outside_csv = tmp_path / "ext.csv"
    outside_csv.write_text("ticket_id,unit_id,reported_at,engineer_id\nT1,U1,2026-01-01,ENG_001\n", encoding="utf-8")
    m_ext, _ = _write_synthetic_bundle(
        tmp_path, rel_folder="ext", dataset_id="PM06", batch_id="BATCH_20261205_001", ext="csv", payload=outside_csv.read_bytes()
    )

    rc_gk, res_gk = run_gatekeeper(m_ext, tmp_path)
    assert rc_gk == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert any("PATH_SECURITY_REJECTED" in e for e in res_gk["receipt"]["errors"])

    rc_no_base, res_no_base = run_scan_pii("ext.csv", "PM06", base_dir=None)
    assert rc_no_base == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert res_no_base["outcome"] == OUTCOME_REJECTED_CONTRACT

    proc_missing_flag = subprocess.run(
        [sys.executable, "-m", "scripts.ingestion.gatekeeper_cli", "scan-pii", "--file", str(outside_csv), "--dataset", "PM06"],
        cwd=REPO_ROOT, capture_output=True, text=True, check=False,
    )
    assert proc_missing_flag.returncode != 0

    # External base_dir via subprocess CLI
    proc_ext_cli = subprocess.run(
        [sys.executable, "-m", "scripts.ingestion.gatekeeper_cli", "gatekeep", "--manifest", str(m_ext), "--base-dir", str(tmp_path)],
        cwd=REPO_ROOT, capture_output=True, text=True, check=False,
    )
    assert proc_ext_cli.returncode == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert proc_ext_cli.stderr == ""


def test_aud04_windows_ntfs_junctions_rejected_at_base_ancestor_manifest_and_child(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """AUD-04: NTFS junctions are detected and blocked BEFORE .resolve() across all path positions."""
    perm_root = tmp_path / "perm_root"
    perm_root.mkdir()
    _isolate_fixtures_root(monkeypatch, perm_root)

    ext_dir = tmp_path / "external_dir"
    ext_dir.mkdir()
    payload = b"ticket_id,unit_id,reported_at,engineer_id\nT1,U1,2026-01-01,ENG_001\n"
    sha = hashlib.sha256(payload).hexdigest().lower()
    fn = f"PM06_BATCH_20261205_004_{sha[:8]}.csv"
    (ext_dir / fn).write_bytes(payload)

    def make_junction(link_path: Path, target: Path) -> None:
        if os.name == "nt":
            r = subprocess.run(["cmd", "/c", "mklink", "/J", str(link_path), str(target)], capture_output=True, text=True)
            assert r.returncode == 0, f"Failed mklink /J: {r.stderr} {r.stdout}"
        else:
            link_path.symlink_to(target, target_is_directory=True)

    # 1. Junction AS base_dir itself
    junc_base = perm_root / "junc_base"
    make_junction(junc_base, ext_dir)
    m_for_junc_base = perm_root / "m_jb.json"
    m_for_junc_base.write_text(json.dumps({
        "batch_id": "BATCH_20261205_004", "dataset_id": "PM06", "file_format": "CSV",
        "original_filename": fn, "file_relpath": fn, "raw_storage_relpath": f"data/raw/BATCH_20261205_004/{fn}",
        "sha256_checksum": sha, "file_size_bytes": len(payload), "target_entity_code": "APE",
        "source_system_tag": "SYNTH_JUNC", "mc06_release_ref": "SYNTH-MC06-004", "received_date": "2026-12-05",
        "data_classification": "SYNTHETIC_FIXTURE",
    }), encoding="utf-8")
    rc1, res1 = run_gatekeeper(m_for_junc_base, junc_base)
    assert rc1 == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert any("Symlink/junction" in e for e in res1["receipt"]["errors"])

    # 2. Junction as ANCESTOR of base_dir
    ext_parent = tmp_path / "ext_parent"
    (ext_parent / "sub_base").mkdir(parents=True)
    junc_anc = perm_root / "junc_anc"
    make_junction(junc_anc, ext_parent)
    rc2, res2 = run_gatekeeper(m_for_junc_base, junc_anc / "sub_base")
    assert rc2 == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert any("Symlink/junction" in e for e in res2["receipt"]["errors"])

    # 3. Junction as child segment inside clean base_dir
    clean_base = perm_root / "clean_base"
    clean_base.mkdir()
    make_junction(clean_base / "linked_sub", ext_dir)
    m_child = perm_root / "m_child.json"
    m_child.write_text(json.dumps({
        "batch_id": "BATCH_20261205_004", "dataset_id": "PM06", "file_format": "CSV",
        "original_filename": fn, "file_relpath": f"linked_sub/{fn}", "raw_storage_relpath": f"data/raw/BATCH_20261205_004/{fn}",
        "sha256_checksum": sha, "file_size_bytes": len(payload), "target_entity_code": "APE",
        "source_system_tag": "SYNTH_JUNC", "mc06_release_ref": "SYNTH-MC06-004", "received_date": "2026-12-05",
        "data_classification": "SYNTHETIC_FIXTURE",
    }), encoding="utf-8")
    rc3, res3 = run_gatekeeper(m_child, clean_base)
    assert rc3 == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert any("Symlink/junction" in e for e in res3["receipt"]["errors"])

    # 4. Junction along manifest path ancestor
    (ext_dir / "manifest.json").write_text(m_for_junc_base.read_text(encoding="utf-8"), encoding="utf-8")
    rc4, res4 = run_gatekeeper(junc_base / "manifest.json", clean_base)
    assert rc4 == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert any("Symlink/junction" in e for e in res4["receipt"]["errors"])


@pytest.mark.parametrize(
    "evil_relpath",
    [
        "../outside.csv",
        "..\\outside.csv",
        "clean/../../outside.csv",
        "subdir\\windows.csv",
        "/etc/passwd",
        "C:\\Windows\\system.ini",
        "c:/windows/system.ini",
        "\\\\server\\share\\x.csv",
        "//server/share/x.csv",
        "%2e%2e/outside.csv",
        "%252e%252e/outside.csv",
        "clean//double_slash.csv",
        "file.csv:ads",
        " clean/leading_space.csv",
    ],
)
def test_aud04_path_traversal_and_prohibited_data_dirs_blocked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, evil_relpath: str
) -> None:
    """AUD-04: Path traversal, UNC, ADS, encoding tricks, and data/raw|staging|processed are rejected."""
    _isolate_fixtures_root(monkeypatch, tmp_path)
    payload = b"ticket_id,unit_id,reported_at,engineer_id\nT1,U1,2026-01-01,ENG_001\n"
    manifest, _ = _write_synthetic_bundle(
        tmp_path, rel_folder="clean", dataset_id="PM06", batch_id="BATCH_20261205_001", ext="csv", payload=payload,
        manifest_overrides={"file_relpath": evil_relpath},
    )
    code, res = run_gatekeeper(manifest, tmp_path)
    assert code == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert any("PATH_SECURITY_REJECTED" in e for e in res["receipt"]["errors"])

    # Also test data/raw, data/staging, data/processed block in memory against REPO_ROOT
    monkeypatch.setattr(contracts, "PERMITTED_FIXTURES_DIR", REPO_ROOT)
    for blocked_dir in ("data/raw/f.csv", "DATA/STAGING/f.csv", "Data/Processed/f.csv"):
        rc_blk, _ = run_scan_pii(blocked_dir, "PM06", base_dir=REPO_ROOT)
        assert rc_blk == EXIT_RECEIPT_OR_SCOPE_REJECTED


# ---------------------------------------------------------------------------
# AUD-05: TOCTOU Immutable Buffer Verification
# ---------------------------------------------------------------------------


def test_aud05_toctou_disk_swap_cannot_desync_sha256_and_scanned_bytes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """AUD-05: run_gatekeeper reads payload once into immutable bytes and never reopens disk path."""
    _isolate_fixtures_root(monkeypatch, tmp_path)
    clean_bytes = b"ticket_id,unit_id,reported_at,engineer_id\nSYNTH-T1,SYNTH-U1,2026-01-01,ENG_001\n"
    manifest, payload_file = _write_synthetic_bundle(
        tmp_path, rel_folder="toctou", dataset_id="PM06", batch_id="BATCH_20261205_011", ext="csv", payload=clean_bytes
    )

    real_open = os.open
    open_calls_on_payload = 0

    def spy_os_open(path, *args, **kwargs):
        nonlocal open_calls_on_payload
        if Path(path).resolve() == payload_file.resolve():
            open_calls_on_payload += 1
        return real_open(path, *args, **kwargs)

    import scripts.ingestion.gatekeeper_cli as gcli
    orig_scan_bytes = gcli._scan_verified_bytes

    def overwrite_disk_then_scan(buf: bytes, ds: str, ext: str):
        # Simulate attacker swapping disk file with equal-length PII bytes AFTER verification and BEFORE scan
        tampered = clean_bytes.replace(b"ENG_001", b"BAD_001")
        assert len(tampered) == len(clean_bytes)
        payload_file.write_bytes(tampered)
        return orig_scan_bytes(buf, ds, ext)

    monkeypatch.setattr(os, "open", spy_os_open)
    monkeypatch.setattr(gcli, "_scan_verified_bytes", overwrite_disk_then_scan)
    rc, res = run_gatekeeper(manifest, tmp_path)

    # Exactly 1 os.open on payload; scanned bytes matched clean SHA-256 hash cleanly without reopening disk
    assert open_calls_on_payload == 1
    assert rc == EXIT_PASS_ZERO_PII
    assert res["receipt"]["actual_sha256"] == hashlib.sha256(clean_bytes).hexdigest()

    # Subsequent gatekeep call sees modified equal-length disk bytes and rejects SHA256_MISMATCH
    rc_after, res_after = run_gatekeeper(manifest, tmp_path)
    assert rc_after == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert any("SHA256_MISMATCH" in e for e in res_after["receipt"]["errors"])


# ---------------------------------------------------------------------------
# AUD-06: Resource Exhaustion & Bounded Decompression Caps
# ---------------------------------------------------------------------------


def test_aud06_resource_limits_reject_bombs_and_oversized_inputs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """AUD-06: Oversized files, PDF stream ratio bombs, XLSX zip bombs, and text limits fail closed."""
    _isolate_fixtures_root(monkeypatch, tmp_path)

    # 1. PDF FlateDecode ratio/stream bomb (compresses repeating clean text > 50x)
    bomb_text = b"(SYNTHETIC CLEAN TEXT) Tj\n" * 6000
    bomb_comp = zlib.compress(bomb_text)
    assert len(bomb_text) / len(bomb_comp) > 50
    bomb_pdf = tmp_path / "ratio_bomb.pdf"
    bomb_pdf.write_bytes(
        b"%PDF-1.4\n1 0 obj << /Filter /FlateDecode /Length " + str(len(bomb_comp)).encode("ascii") + b" >>\nstream\n" + bomb_comp + b"\nendstream\nendobj\n%%EOF\n"
    )
    res_pdf_bomb = scan_file_for_pii(bomb_pdf, "PM04")
    assert res_pdf_bomb.status == OUTCOME_FAIL_PII_REJECTED
    assert any("RESOURCE_LIMIT_EXCEEDED" in v.match_type for v in res_pdf_bomb.violations)

    # 2. XLSX ZIP ratio bomb
    clean_pm05 = CLEAN_FIXTURES_DIR / "PM05_BATCH_20261205_001_64088b3c.xlsx"
    bomb_zip_buf = io.BytesIO()
    with zipfile.ZipFile(clean_pm05, "r") as zin, zipfile.ZipFile(bomb_zip_buf, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            zout.writestr(item, zin.read(item.filename))
        zout.writestr("xl/customXml/bomb.xml", b"<root>" + (b"A" * 500000) + b"</root>")
    bomb_xlsx = tmp_path / "bomb.xlsx"
    bomb_xlsx.write_bytes(bomb_zip_buf.getvalue())
    res_xlsx_bomb = scan_file_for_pii(bomb_xlsx, "PM05")
    assert res_xlsx_bomb.status == OUTCOME_FAIL_PII_REJECTED
    assert any("RESOURCE_LIMIT_EXCEEDED" in v.match_type for v in res_xlsx_bomb.violations)

    # 3. Input byte cap and extracted text ceiling (never truncated to PASS)
    monkeypatch.setattr(contracts, "MAX_INPUT_FILE_BYTES", 128)
    big_csv_manifest, _ = _write_synthetic_bundle(
        tmp_path, rel_folder="cap", dataset_id="PM06", batch_id="BATCH_20261205_012", ext="csv",
        payload=b"ticket_id,unit_id,reported_at,engineer_id\n" + (b"SYNTH-T1,SYNTH-U1,2026-01-01,ENG_001\n" * 10),
    )
    rc_cap, res_cap = run_gatekeeper(big_csv_manifest, tmp_path)
    assert rc_cap == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert any("RESOURCE_LIMIT_EXCEEDED" in e for e in res_cap["receipt"]["errors"])

    monkeypatch.setattr(contracts, "MAX_INPUT_FILE_BYTES", 10 * 1024 * 1024)
    monkeypatch.setattr(contracts, "MAX_EXTRACTED_TEXT_BYTES", 64)
    txt_cap_file = tmp_path / "exceed_text.txt"
    txt_cap_file.write_text("SYNTHETIC CLEAN POLICY TEXT " * 10, encoding="utf-8")
    res_txt_cap = scan_file_for_pii(txt_cap_file, "PM04")
    assert res_txt_cap.status == OUTCOME_FAIL_PII_REJECTED
    assert any("RESOURCE_LIMIT_EXCEEDED" in v.match_type for v in res_txt_cap.violations)


# ---------------------------------------------------------------------------
# AUD-07: Zero Header PII Echo & Top-Level CLI Exception Hygiene
# ---------------------------------------------------------------------------


def test_aud07_pii_header_redacted_and_cli_exceptions_sanitized(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """AUD-07: PII-bearing headers are redacted in JSON and CLI errors never emit tracebacks to stderr."""
    _isolate_fixtures_root(monkeypatch, tmp_path)
    hdr_csv = tmp_path / "hdr_pii.csv"
    hdr_csv.write_text(
        "unit_id,customer_id,contact_9876543210,owner.email@synth.invalid\n"
        "U1,CUST_1,secret@synth.invalid,ok\n",
        encoding="utf-8",
    )
    res = scan_file_for_pii(hdr_csv, "PM01")
    assert res.status == OUTCOME_FAIL_PII_REJECTED
    raw_json = json.dumps(res.to_dict())
    for secret in ("9876543210", "owner.email@synth.invalid", "secret@synth.invalid"):
        assert secret not in raw_json
    assert REDACTED_HEADER_PLACEHOLDER in raw_json
    _assert_sql_quarantine_contract(res.sql_quarantine_payload)

    # Top-level exception catch in subprocess CLI: --report-out under an existing regular file
    blocker = tmp_path / "blocker_file"
    blocker.write_text("x", encoding="utf-8")
    proc = subprocess.run(
        [
            sys.executable, "-m", "scripts.ingestion.gatekeeper_cli", "gatekeep",
            "--manifest", str(CLEAN_FIXTURES_DIR / "PM01_manifest.json"),
            "--base-dir", str(FIXTURES_DIR),
            "--report-out", str(blocker / "child.json"),
        ],
        cwd=REPO_ROOT, capture_output=True, text=True, check=False,
    )
    assert proc.returncode == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert proc.stderr == ""
    parsed = json.loads(proc.stdout)
    assert parsed["outcome"] == OUTCOME_REJECTED_CONTRACT
    assert any("INTERNAL_EXECUTION_ERROR:" in e for e in parsed["errors"])
    assert "blocker_file" not in proc.stdout
    assert "Traceback" not in proc.stdout


def test_cli_subprocess_deterministic_and_receipt_export(tmp_path: Path) -> None:
    """Repeated CLI runs yield byte-identical JSON output and valid 15-col Receipt Register export."""
    out_json = tmp_path / "gate_report.json"
    out_xlsx = tmp_path / "receipt_out.xlsx"
    cmd = [
        sys.executable, "-m", "scripts.ingestion.gatekeeper_cli", "gatekeep",
        "--manifest", str(CLEAN_FIXTURES_DIR / "PM01_manifest.json"),
        "--base-dir", str(FIXTURES_DIR),
        "--report-out", str(out_json),
        "--receipt-register-out", str(out_xlsx),
    ]
    run1 = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    run2 = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)

    assert run1.returncode == EXIT_PASS_ZERO_PII
    assert run2.returncode == EXIT_PASS_ZERO_PII
    assert run1.stderr == "" and run2.stderr == ""
    assert run1.stdout == run2.stdout
    assert json.loads(run1.stdout)["outcome"] == OUTCOME_PASS_ZERO_PII

    wb = openpyxl.load_workbook(out_xlsx, data_only=True)
    ws = wb["Dataset_Receipt_Register"]
    assert tuple(ws.cell(1, c).value for c in range(1, 16)) == RECEIPT_REGISTER_COLUMNS
    assert ws.cell(2, 11).value == "YES"
    assert ws.cell(2, 14).value == OUTCOME_PASS_ZERO_PII
    wb.close()

    protected_target = REPO_ROOT / "03_Database_Architecture" / "Stage_3B_Preparation" / "forbidden_write.json"
    with pytest.raises(ValueError, match="protected directory"):
        run_gatekeeper(CLEAN_FIXTURES_DIR / "PM01_manifest.json", FIXTURES_DIR, report_out=protected_target)


# ---------------------------------------------------------------------------
# NEW-01: XLSX Sparse Dimension DoS & Populated-Cell Traversal
# ---------------------------------------------------------------------------


def _rewrite_xlsx_sheet_xml(src_xlsx: Path, replacer) -> bytes:
    """Rewrites xl/worksheets/sheet1.xml cleanly in memory for synthetic adversarial XLSX tests."""
    out = io.BytesIO()
    with zipfile.ZipFile(src_xlsx, "r") as zin, zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            raw = zin.read(item.filename)
            if item.filename == "xl/worksheets/sheet1.xml":
                raw = replacer(raw)
            zout.writestr(item, raw)
    return out.getvalue()


def test_new01_xlsx_sparse_dimension_excess_cells_and_malformed_dims_rejected(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """NEW-01: Huge sparse dimensions, excessive populated cells, and malformed dims fail safely without dense allocation."""
    _isolate_fixtures_root(monkeypatch, tmp_path)
    clean_pm05 = CLEAN_FIXTURES_DIR / "PM05_BATCH_20261205_001_64088b3c.xlsx"

    # 1. Malicious sparse dimension A1:XFD1048576 in tiny valid ZIP
    sparse_bytes = _rewrite_xlsx_sheet_xml(
        clean_pm05,
        lambda xml: xml.replace(b'ref="A1:I3"', b'ref="A1:XFD1048576"'),
    )
    sparse_xlsx = tmp_path / "sparse_huge.xlsx"
    sparse_xlsx.write_bytes(sparse_bytes)
    res_sparse = scan_file_for_pii(sparse_xlsx, "PM05")
    assert res_sparse.status == OUTCOME_FAIL_PII_REJECTED
    assert any("RESOURCE_LIMIT_EXCEEDED_XLSX_DIMENSION" in v.match_type for v in res_sparse.violations)

    # 2. Malformed & inconsistent dimensions
    for tag, bad_ref, exp_match in [
        ("bad_syntax", b'ref="NOT_A_DIM"', "MALFORMED_XLSX_DIMENSION"),
        ("inverted", b'ref="I9:A1"', "MALFORMED_XLSX_DIMENSION"),
        ("shrunk_inconsistent", b'ref="A1:A1"', "INCONSISTENT_XLSX_DIMENSION"),
    ]:
        bad_bytes = _rewrite_xlsx_sheet_xml(clean_pm05, lambda xml, r=bad_ref: xml.replace(b'ref="A1:I3"', r))
        p_bad = tmp_path / f"dim_{tag}.xlsx"
        p_bad.write_bytes(bad_bytes)
        res_bad = scan_file_for_pii(p_bad, "PM05")
        assert res_bad.status == OUTCOME_FAIL_PII_REJECTED
        assert any(exp_match in v.match_type for v in res_bad.violations)

    # 3. Excessive populated cell count exceeding configured ceiling
    wb_many = openpyxl.Workbook()
    ws_many = wb_many.active
    ws_many.append(["amc_contract_id", "unit_id", "customer_id"])
    for idx in range(1, 305):
        ws_many.append([f"AMC-{idx}", f"U-{idx}", f"CUST_SYNTH_{idx}"])
    many_xlsx = tmp_path / "many_cells.xlsx"
    wb_many.save(many_xlsx)
    wb_many.close()
    monkeypatch.setattr(pii_scanner, "MAX_XLSX_POPULATED_CELLS_PER_SHEET", 500)
    res_many = scan_file_for_pii(many_xlsx, "PM05")
    assert res_many.status == OUTCOME_FAIL_PII_REJECTED
    assert any("RESOURCE_LIMIT_EXCEEDED_XLSX_CELLS" in v.match_type for v in res_many.violations)

    # 4. Valid sparse-gap sheet within limits MUST NOT call ws.cell() over empty rectangle
    monkeypatch.setattr(pii_scanner, "MAX_XLSX_POPULATED_CELLS_PER_SHEET", 50_000)
    wb_sparse_ok = openpyxl.Workbook()
    ws_ok = wb_sparse_ok.active
    ws_ok.append(["amc_contract_id", "unit_id", "customer_id"])
    ws_ok.cell(500, 1, "AMC-500")
    ws_ok.cell(500, 2, "U-500")
    ws_ok.cell(500, 3, "CUST_SYNTH_500")
    ok_sparse_path = tmp_path / "ok_sparse.xlsx"
    wb_sparse_ok.save(ok_sparse_path)
    wb_sparse_ok.close()

    from openpyxl.worksheet.worksheet import Worksheet
    cell_calls = 0
    orig_ws_cell = Worksheet.cell

    def spy_ws_cell(self, row, column, value=None):
        nonlocal cell_calls
        cell_calls += 1
        return orig_ws_cell(self, row, column, value=value)

    monkeypatch.setattr(Worksheet, "cell", spy_ws_cell)
    res_ok = scan_file_for_pii(ok_sparse_path, "PM05")
    assert res_ok.status == OUTCOME_PASS_ZERO_PII
    assert res_ok.row_count == 1
    assert cell_calls == 0


# ---------------------------------------------------------------------------
# NEW-02: Duplicate & Ambiguous XLSX ZIP Entry Shadowing
# ---------------------------------------------------------------------------


def test_new02_duplicate_xlsx_zip_entries_rejected_cli_and_api(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """NEW-02: Duplicate exact or case-variant ZIP archive members fail closed across sheet and package paths."""
    _isolate_fixtures_root(monkeypatch, tmp_path)
    from scripts.ingestion import gatekeeper_cli

    # Clean workbook vs raw PII workbook (synthetic PII strictly in sheet1.xml only)
    p_clean = tmp_path / "clean_base.xlsx"
    wb_c = openpyxl.Workbook()
    ws_c = wb_c.active
    ws_c.append(["unit_id", "customer_id"])
    ws_c.append(["SYNTH-U1", "CUST_SYNTH_1"])
    wb_c.save(p_clean)
    wb_c.close()

    p_pii = tmp_path / "pii_base.xlsx"
    wb_p = openpyxl.Workbook()
    ws_p = wb_p.active
    ws_p.append(["unit_id", "customer_id"])
    ws_p.append(["SYNTH-U1", "Shadow Leak shadow.pii@synth.invalid"])
    wb_p.save(p_pii)
    wb_p.close()

    # Build shadowed archive: PII sheet1.xml first, CLEAN sheet1.xml second
    dup_buf = io.BytesIO()
    with zipfile.ZipFile(p_pii, "r") as zp, zipfile.ZipFile(p_clean, "r") as zc, zipfile.ZipFile(dup_buf, "w") as zo:
        for item in zc.infolist():
            if item.filename == "xl/worksheets/sheet1.xml":
                zo.writestr("xl/worksheets/sheet1.xml", zp.read("xl/worksheets/sheet1.xml"))
            zo.writestr(item, zc.read(item.filename))

    manifest, _ = _write_synthetic_bundle(
        tmp_path, rel_folder="dupzip", dataset_id="PM01", batch_id="BATCH_20261205_020", ext="xlsx", payload=dup_buf.getvalue()
    )

    rc = gatekeeper_cli.main(["gatekeep", "--manifest", str(manifest), "--base-dir", str(tmp_path)])
    captured = capsys.readouterr()
    assert rc == EXIT_PII_REJECTED
    assert captured.err == ""
    assert "shadow.pii@synth.invalid" not in captured.out
    parsed = json.loads(captured.out)
    assert parsed["outcome"] == OUTCOME_FAIL_PII_REJECTED
    assert any(v["match_type"] == "DUPLICATE_OR_AMBIGUOUS_ZIP_ENTRY" for v in parsed["scan"]["violations"])

    # Case-variant and other critical package path duplicates
    with zipfile.ZipFile(p_clean, "r") as zsrc:
        entries = [(item.filename, zsrc.read(item.filename)) for item in zsrc.infolist()]

    for extra_name, source_name in [
        ("xl/worksheets/Sheet1.xml", "xl/worksheets/sheet1.xml"),
        ("xl/workbook.xml", "xl/workbook.xml"),
        ("[Content_Types].xml", "[Content_Types].xml"),
        ("docProps/core.xml", "docProps/core.xml"),
    ]:
        dup_other = io.BytesIO()
        with zipfile.ZipFile(dup_other, "w") as zout:
            for nm, raw_entry in entries:
                zout.writestr(nm, raw_entry)
                if nm == source_name:
                    zout.writestr(extra_name, raw_entry)
        p_dup = tmp_path / f"dup_{extra_name.replace('/', '_').replace('[', '').replace(']', '')}"
        p_dup = p_dup.with_suffix(".xlsx")
        p_dup.write_bytes(dup_other.getvalue())
        res_other = scan_file_for_pii(p_dup, "PM01")
        assert res_other.status == OUTCOME_FAIL_PII_REJECTED
        assert any(v.match_type == "DUPLICATE_OR_AMBIGUOUS_ZIP_ENTRY" for v in res_other.violations)


# ---------------------------------------------------------------------------
# NEW-03: JSON Manifest Duplicate Keys, dataset_id & file_size_bytes Strictness
# ---------------------------------------------------------------------------


def test_new03_manifest_duplicate_keys_whitespace_dataset_and_boolean_filesize(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """NEW-03: Rejects duplicate JSON keys, whitespace/empty/unknown dataset_id, and bool/invalid file_size_bytes."""
    _isolate_fixtures_root(monkeypatch, tmp_path)

    clean_csv = b"unit_id,customer_id\nSYNTH-U1,CUST_SYNTH_1\n"
    sha_c = hashlib.sha256(clean_csv).hexdigest().lower()
    fn_c = f"PM01_BATCH_20261205_030_{sha_c[:8]}.csv"
    sub = tmp_path / "new03"
    sub.mkdir()
    p_csv = sub / fn_c
    p_csv.write_bytes(clean_csv)

    # 1-byte synthetic clean TXT payload specifically to catch Python True == 1 coercion
    one_byte_txt = b"A"
    sha_1 = hashlib.sha256(one_byte_txt).hexdigest().lower()
    fn_1 = f"PM04_BATCH_20261205_031_{sha_1[:8]}.txt"
    (sub / fn_1).write_bytes(one_byte_txt)

    def write_raw_manifest(name: str, text_body: str) -> Path:
        mp = sub / name
        mp.write_text(text_body, encoding="utf-8")
        return mp

    # 1. Valid PM01 manifest with valid exact integer file_size_bytes
    m_valid, _ = _write_synthetic_bundle(
        tmp_path, rel_folder="new03_ok", dataset_id="PM01", batch_id="BATCH_20261205_032", ext="csv", payload=clean_csv
    )
    rc_ok, res_ok = run_gatekeeper(m_valid, tmp_path)
    assert rc_ok == EXIT_PASS_ZERO_PII
    assert res_ok["outcome"] == OUTCOME_PASS_ZERO_PII

    # 2 & 3. Duplicate JSON keys (dataset_id & unrelated nested/top-level keys)
    dup_ds_json = write_raw_manifest(
        "dup_ds.json",
        '{\n'
        '  "batch_id": "BATCH_20261205_030",\n'
        '  "dataset_id": "PM11",\n'
        '  "dataset_id": "PM01",\n'
        '  "file_format": "CSV",\n'
        f'  "original_filename": "{fn_c}",\n'
        f'  "file_relpath": "new03/{fn_c}",\n'
        f'  "raw_storage_relpath": "data/raw/BATCH_20261205_030/{fn_c}",\n'
        f'  "sha256_checksum": "{sha_c}",\n'
        '  "target_entity_code": "APE",\n'
        '  "source_system_tag": "SYNTH_TEST",\n'
        '  "mc06_release_ref": "SYNTH-MC06-030",\n'
        '  "received_date": "2026-12-05",\n'
        '  "data_classification": "SYNTHETIC_FIXTURE"\n'
        '}\n',
    )
    rc_dup_ds, res_dup_ds = run_gatekeeper(dup_ds_json, tmp_path)
    assert rc_dup_ds == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert any("DUPLICATE_MANIFEST_KEY" in e for e in res_dup_ds["receipt"]["errors"])

    dup_nested_json = write_raw_manifest(
        "dup_nested.json",
        '{\n'
        '  "batch_id": "BATCH_20261205_030",\n'
        '  "dataset_id": "PM01",\n'
        '  "file_format": "CSV",\n'
        f'  "original_filename": "{fn_c}",\n'
        f'  "file_relpath": "new03/{fn_c}",\n'
        f'  "raw_storage_relpath": "data/raw/BATCH_20261205_030/{fn_c}",\n'
        f'  "sha256_checksum": "{sha_c}",\n'
        '  "target_entity_code": "APE",\n'
        '  "source_system_tag": "SYNTH_TEST",\n'
        '  "mc06_release_ref": "SYNTH-MC06-030",\n'
        '  "received_date": "2026-12-05",\n'
        '  "data_classification": "SYNTHETIC_FIXTURE",\n'
        '  "extra_meta": {"a": 1, "a": 2}\n'
        '}\n',
    )
    rc_dup_n, res_dup_n = run_gatekeeper(dup_nested_json, tmp_path)
    assert rc_dup_n == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert any("DUPLICATE_MANIFEST_KEY" in e for e in res_dup_n["receipt"]["errors"])

    # 4, 5, 6, 7. Consistent rejection for leading space, trailing space, empty, and unknown dataset_id
    for idx, bad_ds in enumerate([" PM01", "PM01 ", "", "M99"]):
        m_bad_ds = write_raw_manifest(
            f"bad_ds_{idx}.json",
            json.dumps({
                "batch_id": "BATCH_20261205_030", "dataset_id": bad_ds, "file_format": "CSV",
                "original_filename": fn_c, "file_relpath": f"new03/{fn_c}",
                "raw_storage_relpath": f"data/raw/BATCH_20261205_030/{fn_c}",
                "sha256_checksum": sha_c, "target_entity_code": "APE",
                "source_system_tag": "SYNTH_TEST", "mc06_release_ref": "SYNTH-MC06-030",
                "received_date": "2026-12-05", "data_classification": "SYNTHETIC_FIXTURE",
            }),
        )
        assert verify_receipt_manifest(m_bad_ds, tmp_path).accepted is False
        rc_gk_b, _ = run_gatekeeper(m_bad_ds, tmp_path)
        rc_sc_b, _ = run_scan_pii(f"new03/{fn_c}", bad_ds, base_dir=tmp_path)
        assert rc_gk_b == EXIT_RECEIPT_OR_SCOPE_REJECTED
        assert rc_sc_b == EXIT_RECEIPT_OR_SCOPE_REJECTED
        assert scan_file_for_pii(p_csv, bad_ds).status == OUTCOME_REJECTED_CONTRACT

    # 8, 9, 10, 11. Boolean (true/false on 1-byte file!), negative, zero, string, and excessive file_size_bytes
    for idx, (bad_sz, exp_tag) in enumerate([
        (True, "INVALID_FILE_SIZE_TYPE"),
        (False, "INVALID_FILE_SIZE_TYPE"),
        (-5, "INVALID_FILE_SIZE_RANGE"),
        (0, "INVALID_FILE_SIZE_RANGE"),
        ("1", "INVALID_FILE_SIZE_TYPE"),
        (contracts.MAX_INPUT_FILE_BYTES + 1, "RESOURCE_LIMIT_EXCEEDED"),
    ]):
        m_sz = write_raw_manifest(
            f"bad_sz_{idx}.json",
            json.dumps({
                "batch_id": "BATCH_20261205_031", "dataset_id": "PM04", "file_format": "TXT",
                "original_filename": fn_1, "file_relpath": f"new03/{fn_1}",
                "raw_storage_relpath": f"data/raw/BATCH_20261205_031/{fn_1}",
                "sha256_checksum": sha_1, "file_size_bytes": bad_sz, "target_entity_code": "APE",
                "source_system_tag": "SYNTH_TEST", "mc06_release_ref": "SYNTH-MC06-031",
                "received_date": "2026-12-05", "data_classification": "SYNTHETIC_FIXTURE",
            }),
        )
        rc_sz, res_sz = run_gatekeeper(m_sz, tmp_path)
        assert rc_sz == EXIT_RECEIPT_OR_SCOPE_REJECTED
        assert any(exp_tag in e for e in res_sz["receipt"]["errors"])


# ---------------------------------------------------------------------------
# Post-Audit Remediation: Merged Cells, Custom Rel Targets & Dataset ID Redaction
# ---------------------------------------------------------------------------


def _build_xlsx_from_clean_base(
    src_xlsx: Path,
    *,
    sheet1_mutator=None,
    rels_mutator=None,
    workbook_mutator=None,
    content_types_mutator=None,
    extra_entries: Dict[str, bytes] | None = None,
    drop_entries: Tuple[str, ...] = (),
) -> bytes:
    """Clones a synthetic clean XLSX while applying targeted OOXML structural mutations."""
    out = io.BytesIO()
    with zipfile.ZipFile(src_xlsx, "r") as zin, zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename in drop_entries:
                continue
            raw = zin.read(item.filename)
            if item.filename == "xl/worksheets/sheet1.xml" and sheet1_mutator is not None:
                raw = sheet1_mutator(raw)
            elif item.filename == "xl/_rels/workbook.xml.rels" and rels_mutator is not None:
                raw = rels_mutator(raw)
            elif item.filename == "xl/workbook.xml" and workbook_mutator is not None:
                raw = workbook_mutator(raw)
            elif item.filename == "[Content_Types].xml" and content_types_mutator is not None:
                raw = content_types_mutator(raw)
            zout.writestr(item.filename, raw)
        if extra_entries:
            for member_name, member_bytes in extra_entries.items():
                zout.writestr(member_name, member_bytes)
    return out.getvalue()


def test_audit_f1_merged_cell_limits_and_pre_load_enforcement(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Finding 1: Giant, boundary-breaching, excessive, overlapping & aggregate merges fail before openpyxl load."""
    _isolate_fixtures_root(monkeypatch, tmp_path)
    clean_pm05 = CLEAN_FIXTURES_DIR / "PM05_BATCH_20261205_001_64088b3c.xlsx"
    with zipfile.ZipFile(clean_pm05, "r") as zf:
        clean_sheet_xml = zf.read("xl/worksheets/sheet1.xml")

    load_calls = 0
    orig_load = openpyxl.load_workbook

    def spy_load_workbook(*args, **kwargs):
        nonlocal load_calls
        load_calls += 1
        return orig_load(*args, **kwargs)

    monkeypatch.setattr(openpyxl, "load_workbook", spy_load_workbook)

    def write_merged_case(name: str, merge_xml: bytes, *, extra_sheets: int = 0) -> Path:
        extra: Dict[str, bytes] = {}
        rels_add = ""
        wb_add = ""
        ct_add = ""
        for idx in range(2, 2 + extra_sheets):
            part = f"xl/worksheets/sheet{idx}.xml"
            extra[part] = clean_sheet_xml.replace(b"</sheetData>", b"</sheetData>" + merge_xml)
            rels_add += f'<Relationship Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="/{part}" Id="rIdSheet{idx}" />'
            wb_add += f'<sheet name="S{idx}" sheetId="{idx}" state="visible" r:id="rIdSheet{idx}" />'
            ct_add += f'<Override PartName="/{part}" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml" />'

        blob = _build_xlsx_from_clean_base(
            clean_pm05,
            sheet1_mutator=lambda xml: xml.replace(b"</sheetData>", b"</sheetData>" + merge_xml),
            rels_mutator=(lambda xml: xml.replace(b"</Relationships>", rels_add.encode("utf-8") + b"</Relationships>")) if rels_add else None,
            workbook_mutator=(lambda xml: xml.replace(b"</sheets>", wb_add.encode("utf-8") + b"</sheets>")) if wb_add else None,
            content_types_mutator=(lambda xml: xml.replace(b"</Types>", ct_add.encode("utf-8") + b"</Types>")) if ct_add else None,
            extra_entries=extra,
        )
        p = tmp_path / name
        p.write_bytes(blob)
        return p

    # 1. Giant merged range A5:XFD1048576 must reject BEFORE openpyxl.load_workbook is ever invoked
    p_giant = write_merged_case("merge_giant.xlsx", b'<mergeCells count="1"><mergeCell ref="A5:XFD1048576"/></mergeCells>')
    res_giant = scan_file_for_pii(p_giant, "PM05")
    assert res_giant.status == OUTCOME_FAIL_PII_REJECTED
    assert any("RESOURCE_LIMIT_EXCEEDED_XLSX_MERGE_CELLS" in v.match_type for v in res_giant.violations)
    assert load_calls == 0

    # 2. Merged range just beyond row limit (50,001 > 50,000)
    p_row = write_merged_case("merge_over_row.xlsx", b'<mergeCells count="1"><mergeCell ref="A50000:B50001"/></mergeCells>')
    res_row = scan_file_for_pii(p_row, "PM05")
    assert res_row.status == OUTCOME_FAIL_PII_REJECTED
    assert any("RESOURCE_LIMIT_EXCEEDED_XLSX_MERGE_CELLS" in v.match_type for v in res_row.violations)
    assert load_calls == 0

    # 3. Merged range just beyond column limit (IW = col 257 > 256)
    p_col = write_merged_case("merge_over_col.xlsx", b'<mergeCells count="1"><mergeCell ref="IV1:IW2"/></mergeCells>')
    res_col = scan_file_for_pii(p_col, "PM05")
    assert res_col.status == OUTCOME_FAIL_PII_REJECTED
    assert any("RESOURCE_LIMIT_EXCEEDED_XLSX_MERGE_CELLS" in v.match_type for v in res_col.violations)
    assert load_calls == 0

    # 4. Excessive number of merged ranges (> MAX_XLSX_MERGE_RANGES_PER_SHEET = 1,000)
    many_tags = "".join(f'<mergeCell ref="A{r}:B{r}"/>' for r in range(10, 1012))
    p_cnt = write_merged_case("merge_many_ranges.xlsx", f'<mergeCells count="1002">{many_tags}</mergeCells>'.encode("ascii"))
    res_cnt = scan_file_for_pii(p_cnt, "PM05")
    assert res_cnt.status == OUTCOME_FAIL_PII_REJECTED
    assert any("RESOURCE_LIMIT_EXCEEDED_XLSX_MERGE_CELLS" in v.match_type for v in res_cnt.violations)
    assert load_calls == 0

    # 5. Excessive aggregate merged-cell count across 3 sheets (3 * 40,000 = 120,000 > 100,000)
    p_agg = write_merged_case(
        "merge_aggregate_over.xlsx",
        b'<mergeCells count="1"><mergeCell ref="A5:J4004"/></mergeCells>',
        extra_sheets=2,
    )
    res_agg = scan_file_for_pii(p_agg, "PM05")
    assert res_agg.status == OUTCOME_FAIL_PII_REJECTED
    assert any("RESOURCE_LIMIT_EXCEEDED_XLSX_MERGE_CELLS" in v.match_type for v in res_agg.violations)
    assert load_calls == 0

    # Malformed & overlapping merged ranges rejected pre-load
    for bad_tag, bad_merge, exp_code in [
        ("overlapping", b'<mergeCells count="2"><mergeCell ref="A2:C4"/><mergeCell ref="B3:D5"/></mergeCells>', "OVERLAPPING_OR_AMBIGUOUS_XLSX_MERGE_RANGE"),
        ("duplicate", b'<mergeCells count="2"><mergeCell ref="A2:B3"/><mergeCell ref="A2:B3"/></mergeCells>', "OVERLAPPING_OR_AMBIGUOUS_XLSX_MERGE_RANGE"),
        ("inverted", b'<mergeCells count="1"><mergeCell ref="B3:A1"/></mergeCells>', "MALFORMED_XLSX_MERGE_RANGE"),
        ("single_cell", b'<mergeCells count="1"><mergeCell ref="A1"/></mergeCells>', "MALFORMED_XLSX_MERGE_RANGE"),
    ]:
        p_bad = write_merged_case(f"merge_bad_{bad_tag}.xlsx", bad_merge)
        r_bad = scan_file_for_pii(p_bad, "PM05")
        assert r_bad.status == OUTCOME_FAIL_PII_REJECTED
        assert any(exp_code in v.match_type for v in r_bad.violations)
        assert load_calls == 0

    # 6. Valid small merged range in non-key columns passes cleanly
    p_ok = write_merged_case("merge_valid_small.xlsx", b'<mergeCells count="1"><mergeCell ref="D2:E2"/></mergeCells>')
    res_ok = scan_file_for_pii(p_ok, "PM05")
    assert res_ok.status == OUTCOME_PASS_ZERO_PII
    assert load_calls == 2


def test_audit_f2_custom_worksheet_relationships_validated_and_bad_targets_blocked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Finding 2: OOXML worksheet relationship targets are safely resolved and pre-validated; evil targets fail pre-load."""
    _isolate_fixtures_root(monkeypatch, tmp_path)
    clean_pm05 = CLEAN_FIXTURES_DIR / "PM05_BATCH_20261205_001_64088b3c.xlsx"
    with zipfile.ZipFile(clean_pm05, "r") as zf:
        clean_sheet_xml = zf.read("xl/worksheets/sheet1.xml")

    load_calls = 0
    orig_load = openpyxl.load_workbook

    def spy_load_workbook(*args, **kwargs):
        nonlocal load_calls
        load_calls += 1
        return orig_load(*args, **kwargs)

    monkeypatch.setattr(openpyxl, "load_workbook", spy_load_workbook)

    def make_custom_target_xlsx(
        name: str,
        *,
        rel_target: str,
        zip_member: str = "xl/evil_sheet.xml",
        sheet_xml: bytes = clean_sheet_xml,
        extra_rels_attr: str = "",
        rel_type: str = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet",
        override_ct: str = "application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml",
        drop_files: Tuple[str, ...] = (),
        workbook_mut=None,
        rels_mut=None,
    ) -> Path:
        def mutate_rels(raw: bytes) -> bytes:
            text = raw.decode("utf-8").replace(
                'Target="/xl/worksheets/sheet1.xml"',
                f'Target="{rel_target}"{extra_rels_attr}',
            ).replace(
                'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet"',
                f'Type="{rel_type}"',
            )
            res = text.encode("utf-8")
            return rels_mut(res) if rels_mut is not None else res

        extra = {zip_member: sheet_xml} if zip_member else {}
        blob = _build_xlsx_from_clean_base(
            clean_pm05,
            rels_mutator=mutate_rels,
            workbook_mutator=workbook_mut,
            content_types_mutator=lambda raw: raw.decode("utf-8").replace(
                "</Types>",
                f'<Override PartName="/xl/evil_sheet.xml" ContentType="{override_ct}" /></Types>',
            ).encode("utf-8"),
            extra_entries=extra,
            drop_entries=drop_files + ("xl/worksheets/sheet1.xml",),
        )
        p = tmp_path / name
        p.write_bytes(blob)
        return p

    # 7. Clean custom relationship targets (/xl/evil_sheet.xml and relative evil_sheet.xml) pass safely;
    #    PII hidden in xl/evil_sheet.xml is still caught
    for lbl, rel_t in [("pkg_root", "/xl/evil_sheet.xml"), ("relative", "evil_sheet.xml")]:
        load_calls = 0
        p_clean_custom = make_custom_target_xlsx(f"custom_clean_{lbl}.xlsx", rel_target=rel_t)
        res_cc = scan_file_for_pii(p_clean_custom, "PM05")
        assert res_cc.status == OUTCOME_PASS_ZERO_PII
        assert load_calls == 2

    p_pii_custom = make_custom_target_xlsx(
        "custom_pii.xlsx",
        rel_target="/xl/evil_sheet.xml",
        sheet_xml=clean_sheet_xml.replace(b"CUST_SYNTH_0001", b"hidden.leak@synth.invalid"),
    )
    res_pc = scan_file_for_pii(p_pii_custom, "PM05")
    assert res_pc.status == OUTCOME_FAIL_PII_REJECTED
    assert "hidden.leak@synth.invalid" not in json.dumps(res_pc.to_dict())

    # 8, 9, 10. Custom relationship target with DTD, huge dimension, merge bomb, or 60k empty rows fails BEFORE openpyxl
    load_calls = 0
    p_custom_dtd = make_custom_target_xlsx(
        "custom_dtd.xlsx",
        rel_target="/xl/evil_sheet.xml",
        sheet_xml=clean_sheet_xml.replace(b"<worksheet ", b"<!DOCTYPE worksheet [<!ELEMENT worksheet ANY>]><worksheet "),
    )
    assert any(v.match_type == "UNSAFE_XLSX_XML_DOCTYPE" for v in scan_file_for_pii(p_custom_dtd, "PM05").violations)

    # Also verify DTD in non-worksheet XML (xl/workbook.xml & workbook.xml.rels) fails closed
    p_wb_dtd = _build_xlsx_from_clean_base(
        clean_pm05,
        workbook_mutator=lambda raw: raw.replace(b"<workbook ", b"<!DOCTYPE workbook [<!ELEMENT workbook ANY>]><workbook "),
    )
    (tmp_path / "wb_dtd.xlsx").write_bytes(p_wb_dtd)
    assert any(v.match_type == "UNSAFE_XLSX_XML_DOCTYPE" for v in scan_file_for_pii(tmp_path / "wb_dtd.xlsx", "PM05").violations)

    p_custom_dim = make_custom_target_xlsx(
        "custom_huge_dim.xlsx",
        rel_target="/xl/evil_sheet.xml",
        sheet_xml=clean_sheet_xml.replace(b'ref="A1:I3"', b'ref="A1:XFD1048576"'),
    )
    assert any(v.match_type == "RESOURCE_LIMIT_EXCEEDED_XLSX_DIMENSION" for v in scan_file_for_pii(p_custom_dim, "PM05").violations)

    p_custom_merge = make_custom_target_xlsx(
        "custom_giant_merge.xlsx",
        rel_target="/xl/evil_sheet.xml",
        sheet_xml=clean_sheet_xml.replace(b"</sheetData>", b'</sheetData><mergeCells count="1"><mergeCell ref="A5:XFD1048576"/></mergeCells>'),
    )
    assert any(v.match_type == "RESOURCE_LIMIT_EXCEEDED_XLSX_MERGE_CELLS" for v in scan_file_for_pii(p_custom_merge, "PM05").violations)

    empty_rows = "".join(f'<row r="{r}"/>' for r in range(4, 60004)).encode("ascii")
    p_custom_rows = make_custom_target_xlsx(
        "custom_empty_rows.xlsx",
        rel_target="/xl/evil_sheet.xml",
        sheet_xml=clean_sheet_xml.replace(b"</sheetData>", empty_rows + b"</sheetData>"),
    )
    assert any(v.match_type == "RESOURCE_LIMIT_EXCEEDED_XLSX_DIMENSION" for v in scan_file_for_pii(p_custom_rows, "PM05").violations)
    assert load_calls == 0

    # 11. External worksheet relationship target
    p_ext = make_custom_target_xlsx(
        "rel_external.xlsx",
        rel_target="https://evil.invalid/sheet.xml",
        extra_rels_attr=' TargetMode="External"',
        zip_member="",
    )
    assert any(v.match_type == "EXTERNAL_XLSX_RELATIONSHIP_TARGET" for v in scan_file_for_pii(p_ext, "PM05").violations)
    assert load_calls == 0

    # 12. Relationship path traversal & OS/external absolute-path rejections
    for lbl, bad_rel, member_key in [
        ("dotdot_rel", "../xl/evil_sheet.xml", "xl/evil_sheet.xml"),
        ("nested_dotdot", "worksheets/../../evil_sheet.xml", "xl/evil_sheet.xml"),
        ("dotslash", "./evil_sheet.xml", "xl/evil_sheet.xml"),
        ("root_escape", "/outside_xl.xml", "outside_xl.xml"),
        ("drive_abs", "C:/evil_sheet.xml", "xl/evil_sheet.xml"),
        ("unc_abs", "//evilserver/share/sheet.xml", "xl/evil_sheet.xml"),
    ]:
        p_trav = make_custom_target_xlsx(f"rel_bad_{lbl}.xlsx", rel_target=bad_rel, zip_member=member_key)
        r_trav = scan_file_for_pii(p_trav, "PM05")
        assert r_trav.status == OUTCOME_FAIL_PII_REJECTED
        assert any(v.match_type == "UNSAFE_XLSX_RELATIONSHIP_TARGET" for v in r_trav.violations)
        assert load_calls == 0

    # 13. Missing worksheet relationship (.rels missing, target XML missing, or sheet r:id missing)
    p_missing_rels = _build_xlsx_from_clean_base(clean_pm05, drop_entries=("xl/_rels/workbook.xml.rels",))
    (tmp_path / "missing_wb_rels.xlsx").write_bytes(p_missing_rels)
    assert scan_file_for_pii(tmp_path / "missing_wb_rels.xlsx", "PM05").status == OUTCOME_FAIL_PII_REJECTED

    p_missing_target = make_custom_target_xlsx("missing_target.xlsx", rel_target="/xl/nonexistent.xml", zip_member="")
    assert any(v.match_type == "MISSING_OR_INVALID_XLSX_RELATIONSHIP" for v in scan_file_for_pii(p_missing_target, "PM05").violations)

    p_missing_rid = make_custom_target_xlsx(
        "missing_rid.xlsx",
        rel_target="/xl/evil_sheet.xml",
        workbook_mut=lambda raw: raw.replace(b'r:id="rId1"', b'r:id="rId404"'),
    )
    assert any(v.match_type == "MISSING_OR_INVALID_XLSX_RELATIONSHIP" for v in scan_file_for_pii(p_missing_rid, "PM05").violations)

    # 14. Unsupported relationship type & ambiguous duplicate relationships
    p_unsupported = make_custom_target_xlsx(
        "rel_chartsheet.xlsx",
        rel_target="/xl/evil_sheet.xml",
        rel_type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/chartsheet",
    )
    assert any(v.match_type == "UNSUPPORTED_XLSX_WORKSHEET_RELATIONSHIP" for v in scan_file_for_pii(p_unsupported, "PM05").violations)

    p_dup_rid = make_custom_target_xlsx(
        "rel_dup_id.xlsx",
        rel_target="/xl/evil_sheet.xml",
        rels_mut=lambda raw: raw.replace(
            b"</Relationships>",
            b'<Relationship Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="/xl/evil_sheet.xml" Id="rId1" /></Relationships>',
        ),
    )
    assert any(v.match_type == "AMBIGUOUS_XLSX_RELATIONSHIP" for v in scan_file_for_pii(p_dup_rid, "PM05").violations)
    assert load_calls == 0


def test_audit_f3_untrusted_dataset_id_secret_never_leaks_across_cli_or_api(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Finding 3: Synthetic secret strings in invalid dataset_id never leak via stdout, stderr, errors, or objects."""
    _isolate_fixtures_root(monkeypatch, tmp_path)
    from scripts.ingestion import gatekeeper_cli
    from scripts.ingestion.receipt_verifier import validate_dataset_scope

    secret_ds = "SECRET_LEAK_CANARY_88421@corp.invalid"
    clean_csv = b"unit_id,customer_id\nSYNTH-U1,CUST_SYNTH_1\n"
    manifest, payload_file = _write_synthetic_bundle(
        tmp_path,
        rel_folder="secret_ds",
        dataset_id="PM01",
        batch_id="BATCH_20261205_090",
        ext="csv",
        payload=clean_csv,
        manifest_overrides={"dataset_id": secret_ds},
    )

    # Direct scope API
    ok, scope_err = validate_dataset_scope(secret_ds)
    assert ok is False
    assert scope_err is not None
    assert secret_ds not in scope_err
    assert "OUT_OF_APPROVED_TRACK1_SCOPE" in scope_err

    # Direct receipt verifier API
    vr = verify_receipt_manifest(manifest, tmp_path)
    assert vr.accepted is False
    assert secret_ds not in json.dumps(vr.to_dict())

    # Direct scan_file_for_pii API
    sr = scan_file_for_pii(payload_file, secret_ds)
    assert sr.status == OUTCOME_REJECTED_CONTRACT
    assert secret_ds not in json.dumps(sr.to_dict())

    # Gatekeeper & CLI wrapper helpers
    for fn, args in [
        (run_verify_receipt, (manifest, tmp_path)),
        (run_gatekeeper, (manifest, tmp_path)),
        (run_scan_pii, (f"secret_ds/{payload_file.name}", secret_ds, tmp_path)),
    ]:
        if fn is run_scan_pii:
            rc, res = fn(args[0], args[1], base_dir=args[2])
        else:
            rc, res = fn(*args)
        assert rc == EXIT_RECEIPT_OR_SCOPE_REJECTED
        assert secret_ds not in json.dumps(res)

    # In-process CLI main (with tmp_path isolation) + real subprocess CLI (scan-pii against fixtures)
    for argv in [
        ["verify-receipt", "--manifest", str(manifest), "--base-dir", str(tmp_path)],
        ["gatekeep", "--manifest", str(manifest), "--base-dir", str(tmp_path)],
        ["scan-pii", "--file", f"secret_ds/{payload_file.name}", "--dataset", secret_ds, "--base-dir", str(tmp_path)],
    ]:
        rc_cli = gatekeeper_cli.main(argv)
        cap = capsys.readouterr()
        assert rc_cli == EXIT_RECEIPT_OR_SCOPE_REJECTED
        assert cap.err == ""
        assert secret_ds not in cap.out
        assert "Traceback" not in cap.out

    proc = subprocess.run(
        [
            sys.executable, "-B", "-m", "scripts.ingestion.gatekeeper_cli", "scan-pii",
            "--file", "clean/PM01_BATCH_20261205_001_33554822.csv",
            "--dataset", secret_ds,
            "--base-dir", str(FIXTURES_DIR),
        ],
        cwd=REPO_ROOT, capture_output=True, text=True, check=False,
    )
    assert proc.returncode == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert proc.stderr == ""
    assert secret_ds not in proc.stdout
    assert secret_ds not in proc.stderr


def test_cf07_and_cf09_stage3b_authorized_mode_with_mc06_registry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """CF-07 & CF-09: Dynamic REPO_ROOT resolution + STAGE3B_AUTHORIZED mode requires valid landing_root, data_classification='STAGE_3B_AUTHORIZED', and SIGNED MC-06 release registry entry."""
    assert contracts.REPO_ROOT.is_dir()
    assert (contracts.REPO_ROOT / "scripts" / "ingestion" / "contracts.py").is_file()

    landing_root = tmp_path / "stage3b_landing"
    batch_dir = landing_root / "batch_001"
    batch_dir.mkdir(parents=True)

    payload = b"unit_id,model_code,serial_number,customer_id,region,commissioned_date,warranty_status\nAPE-EQ-001,CHM-500,SN-2026-001,CUST_APE_001,WEST,2026-01-15,ACTIVE\n"
    sha = hashlib.sha256(payload).hexdigest().lower()
    fn = f"PM01_BATCH_20261207_001_{sha[:8]}.csv"
    payload_file = batch_dir / fn
    payload_file.write_bytes(payload)

    manifest_file = batch_dir / "manifest.json"
    manifest_data = {
        "batch_id": "BATCH_20261207_001",
        "dataset_id": "PM01",
        "file_format": "CSV",
        "original_filename": fn,
        "file_relpath": f"batch_001/{fn}",
        "raw_storage_relpath": f"data/raw/BATCH_20261207_001/{fn}",
        "sha256_checksum": sha,
        "file_size_bytes": len(payload),
        "target_entity_code": "APE",
        "source_system_tag": "APE_ERP_PROD",
        "mc06_release_ref": "MC06-REL-20261207-001",
        "received_date": "2026-12-07",
        "data_classification": "STAGE_3B_AUTHORIZED",
    }
    manifest_file.write_text(json.dumps(manifest_data), encoding="utf-8")

    # 1. Missing MC-06 registry in STAGE3B_AUTHORIZED mode -> rejected
    rc_no_reg, res_no_reg = run_gatekeeper(
        manifest_file,
        landing_root,
        mode="STAGE3B_AUTHORIZED",
        landing_root=landing_root,
        mc06_registry_path=None,
    )
    assert rc_no_reg == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert any("MC06_AUTHORIZATION_REJECTED" in e for e in res_no_reg["receipt"]["errors"])

    # 2. Registry exists but status is PENDING -> rejected
    mc06_reg = tmp_path / "mc06_registry.json"
    mc06_reg.write_text(json.dumps({
        "releases": [
            {
                "mc06_release_ref": "MC06-REL-20261207-001",
                "status": "PENDING",
                "authorized_by": "Prashant",
                "authorized_datasets": ["PM01"],
                "authorized_batches": ["BATCH_20261207_001"],
            }
        ]
    }), encoding="utf-8")
    rc_pend, res_pend = run_gatekeeper(
        manifest_file,
        landing_root,
        mode="STAGE3B_AUTHORIZED",
        landing_root=landing_root,
        mc06_registry_path=mc06_reg,
    )
    assert rc_pend == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert any("not signed/approved" in e for e in res_pend["receipt"]["errors"])

    # 3. Signed MC-06 registry matching dataset and batch -> ACCEPTED_STAGE_READY
    mc06_reg.write_text(json.dumps({
        "releases": [
            {
                "mc06_release_ref": "MC06-REL-20261207-001",
                "status": "SIGNED",
                "authorized_by": "Prashant (APE Operations Head)",
                "authorized_datasets": ["PM01", "PM06"],
                "authorized_batches": ["BATCH_20261207_001"],
            }
        ]
    }), encoding="utf-8")
    rc_ok, res_ok = run_gatekeeper(
        manifest_file,
        landing_root,
        mode="STAGE3B_AUTHORIZED",
        landing_root=landing_root,
        mc06_registry_path=mc06_reg,
    )
    assert rc_ok == EXIT_PASS_ZERO_PII
    assert res_ok["outcome"] == OUTCOME_PASS_ZERO_PII
    assert res_ok["governance_mode"] == "STAGE3B_AUTHORIZED"


def test_independent_demo_mode_isolation_and_synthetic_guards(tmp_path: Path) -> None:
    """INDEPENDENT_DEMO accepts only SYNTHETIC files with a dedicated demo registry and isolates PM11/PM12 from real SCR."""
    demo_root = tmp_path / "demo_platform"
    batch_dir = demo_root / "batch_001"
    batch_dir.mkdir(parents=True)

    pm11_payload = (
        b"assignment_id,ticket_id,engineer_id,visit_number,target_entity_code,synthetic_label\n"
        b"1,TKT_DEMO_001,ENG_0001,1,APE,SYNTHETIC\n"
    )
    sha_pm11 = hashlib.sha256(pm11_payload).hexdigest().lower()
    fn_pm11 = f"PM11_BATCH_20261209_001_{sha_pm11[:8]}.csv"
    (batch_dir / fn_pm11).write_bytes(pm11_payload)

    m_pm11 = batch_dir / "pm11_demo_manifest.json"
    m_pm11.write_text(json.dumps({
        "batch_id": "BATCH_20261209_001",
        "dataset_id": "PM11",
        "file_format": "CSV",
        "original_filename": fn_pm11,
        "file_relpath": f"batch_001/{fn_pm11}",
        "raw_storage_relpath": f"demo/raw/BATCH_20261209_001/{fn_pm11}",
        "sha256_checksum": sha_pm11,
        "file_size_bytes": len(pm11_payload),
        "target_entity_code": "APE",
        "source_system_tag": "DEMO_SYNTH_FIELD_OPS",
        "mc06_release_ref": "DEMO-NO-MC06",
        "demo_auth_ref": "DEMO-AUTH-UNIT-001",
        "received_date": "2026-12-09",
        "data_classification": "SYNTHETIC_INDEPENDENT_DEMO",
        "synthetic_label": "SYNTHETIC",
    }), encoding="utf-8")

    demo_reg = tmp_path / "demo_registry.json"
    demo_reg.write_text(json.dumps({
        "registry_mode": "INDEPENDENT_DEMO",
        "real_company_data_permitted": False,
        "real_mc01_to_mc06_status": "PENDING",
        "demo_authorizations": [{
            "demo_auth_ref": "DEMO-AUTH-UNIT-001",
            "status": "DEMO_APPROVED",
            "synthetic_only": True,
            "real_company_data_permitted": False,
            "target_entity_code": "APE",
            "allowed_datasets": ["PM01", "PM11"],
            "demo_optional_datasets_enabled": True,
            "isolated_from_real_scr": True,
            "allowed_batches": ["BATCH_20261209_001"],
        }],
    }), encoding="utf-8")

    # 1. INDEPENDENT_DEMO passes for demo-authorized PM11 while SCR stays False
    rc_demo, res_demo = run_gatekeeper(
        m_pm11,
        demo_root,
        mode=contracts.MODE_INDEPENDENT_DEMO,
        demo_root=demo_root,
        demo_registry_path=demo_reg,
    )
    assert rc_demo == EXIT_PASS_ZERO_PII
    assert res_demo["outcome"] == OUTCOME_PASS_ZERO_PII
    assert res_demo["governance_mode"] == "INDEPENDENT_DEMO"
    assert contracts.SCR_AUTHORIZATION_ENABLED is False

    # 2. STAGE3B_AUTHORIZED rejects demo PM11 even with a real-style MC06 registry
    mc06_reg = tmp_path / "mc06_reg.json"
    mc06_reg.write_text(json.dumps({
        "releases": [{
            "mc06_release_ref": "DEMO-NO-MC06",
            "status": "CONFIRMED",
            "authorized_datasets": ["PM11"],
            "authorized_batches": ["BATCH_20261209_001"],
        }]
    }), encoding="utf-8")
    rc_s3b, _ = run_gatekeeper(
        m_pm11,
        demo_root,
        mode=contracts.MODE_STAGE3B_AUTHORIZED,
        landing_root=demo_root,
        mc06_registry_path=mc06_reg,
    )
    assert rc_s3b == EXIT_RECEIPT_OR_SCOPE_REJECTED

    # 3. Real Stage 3B classification & MC06 token rejected in INDEPENDENT_DEMO
    real_payload = b"unit_id,model_type,product_family,customer_id\nAPE-01,Autoclave,Autoclave,CUST_0001\n"
    sha_real = hashlib.sha256(real_payload).hexdigest().lower()
    fn_real = f"PM01_BATCH_20261209_001_{sha_real[:8]}.csv"
    (batch_dir / fn_real).write_bytes(real_payload)
    m_real = batch_dir / "pm01_real_manifest.json"
    m_real.write_text(json.dumps({
        "batch_id": "BATCH_20261209_001",
        "dataset_id": "PM01",
        "file_format": "CSV",
        "original_filename": fn_real,
        "file_relpath": f"batch_001/{fn_real}",
        "raw_storage_relpath": f"demo/raw/BATCH_20261209_001/{fn_real}",
        "sha256_checksum": sha_real,
        "file_size_bytes": len(real_payload),
        "target_entity_code": "APE",
        "source_system_tag": "APE_ERP_PROD",
        "mc06_release_ref": "MC06-REL-20261209-001",
        "demo_auth_ref": "DEMO-AUTH-UNIT-001",
        "received_date": "2026-12-09",
        "data_classification": "STAGE_3B_AUTHORIZED",
        "synthetic_label": "REAL",
    }), encoding="utf-8")
    rc_real, res_real = run_gatekeeper(
        m_real,
        demo_root,
        mode=contracts.MODE_INDEPENDENT_DEMO,
        demo_root=demo_root,
        demo_registry_path=demo_reg,
    )
    assert rc_real == EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert any("DEMO_CLASSIFICATION_GUARD" in e for e in res_real["receipt"]["errors"])
    assert any("DEMO_MC06_GUARD" in e for e in res_real["receipt"]["errors"])
    assert any("DEMO_SOURCE_TAG_GUARD" in e for e in res_real["receipt"]["errors"])


