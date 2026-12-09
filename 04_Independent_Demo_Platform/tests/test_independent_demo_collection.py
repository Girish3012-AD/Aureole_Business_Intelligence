"""Automated Collection Verification Suite for 04_Independent_Demo_Platform (Step 6).

Verifies:
- Dataset reproducibility across independent generator runs (byte-identical outputs & SHA-256).
- Manifest checksum validity for all 70 generated files.
- Referential integrity and exact target record counts across PM01, PM04, PM05, PM06, PM11, PM12.
- Adversarial defect injection accuracy across all 22 defect cases.
- PII scanning and zero-PII clearance under INDEPENDENT_DEMO mode.
- Strict authorization-mode isolation between SYNTHETIC_FIXTURE_ONLY, STAGE3B_AUTHORIZED, and INDEPENDENT_DEMO.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
DEMO_ROOT = REPO_ROOT / "04_Independent_Demo_Platform"

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.ingestion import contracts  # noqa: E402
from scripts.ingestion.gatekeeper_cli import run_gatekeeper, run_verify_receipt  # noqa: E402
from scripts.ingestion.profiler import load_tabular_rows_from_file  # noqa: E402


def _load_module(name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(name, file_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


gen_mod = _load_module("demo_gen", DEMO_ROOT / "scripts" / "generate_demo_collection.py")
ver_mod = _load_module("demo_ver", DEMO_ROOT / "scripts" / "verify_demo_collection.py")


def test_dataset_reproducibility_byte_identical_across_runs(tmp_path: Path) -> None:
    """Running the generator twice in isolated directories yields byte-identical files and SHA-256 digests."""
    dir_a = tmp_path / "run_a"
    dir_b = tmp_path / "run_b"
    sum_a = gen_mod.generate_demo_collection(dir_a)
    sum_b = gen_mod.generate_demo_collection(dir_b)

    assert sum_a["manifest_file_count"] == sum_b["manifest_file_count"] == 70
    man_a = json.loads((dir_a / "03_Manifests" / "SHA256_Manifest.json").read_text(encoding="utf-8"))
    man_b = json.loads((dir_b / "03_Manifests" / "SHA256_Manifest.json").read_text(encoding="utf-8"))
    assert man_a == man_b

    for entry in man_a["files"]:
        rel = entry["relative_path"]
        bytes_a = (dir_a / rel).read_bytes()
        bytes_b = (dir_b / rel).read_bytes()
        assert bytes_a == bytes_b, f"Non-deterministic output detected in {rel}"
        assert hashlib.sha256(bytes_a).hexdigest().lower() == entry["sha256"]


def test_manifest_checksums_integrity_and_adversarial_accuracy() -> None:
    """Committed demo collection passes all checksum, Gatekeeper, isolation, integrity, and defect checks."""
    report = ver_mod.verify_demo_collection(DEMO_ROOT, write_reports=False)
    assert report["checksum_total"] == 70
    assert report["checksum_failures"] == []
    assert report["clean_bundles_passed"] == report["clean_bundles_total"] == 18
    assert report["isolation_checks_passed"] == report["isolation_checks_total"] == 5
    assert report["integrity_checks_passed"] == report["integrity_checks_total"] == 10
    assert report["adversarial_passed"] == report["adversarial_total"] == 22
    assert report["all_passed"] is True


def test_exact_record_counts_and_synthetic_labels() -> None:
    """Every dataset meets exact target volumes, families, statuses, and SYNTHETIC labeling."""
    src = DEMO_ROOT / "01_Synthetic_Source_Datasets"
    cust_rows = load_tabular_rows_from_file(src / "PM01" / "PM01_SYNTHETIC_Customers_Reference.csv")
    eq_rows = load_tabular_rows_from_file(src / "PM01" / "PM01_SYNTHETIC_Equipment_Master.csv")
    war_rows = load_tabular_rows_from_file(src / "PM04" / "PM04_SYNTHETIC_Warranty_Policies_Extracted.csv")
    amc_rows = load_tabular_rows_from_file(src / "PM05" / "PM05_SYNTHETIC_AMC_Contracts.csv")
    tkt_rows = load_tabular_rows_from_file(src / "PM06" / "PM06_SYNTHETIC_Service_Tickets.csv")
    eng_rows = load_tabular_rows_from_file(src / "PM11" / "PM11_SYNTHETIC_Engineer_Reference.csv")
    asg_rows = load_tabular_rows_from_file(src / "PM11" / "PM11_SYNTHETIC_Engineer_Assignments.csv")
    sku_rows = load_tabular_rows_from_file(src / "PM12" / "PM12_SYNTHETIC_Spare_Parts_Master.csv")
    usg_rows = load_tabular_rows_from_file(src / "PM12" / "PM12_SYNTHETIC_Spare_Parts_Usage.csv")

    assert len(cust_rows) == 40
    assert len(eq_rows) == 120
    assert {r["product_family"] for r in eq_rows} == {"Autoclave", "PSG", "ETO_Sterilizer", "Distillation"}
    assert len(war_rows) == 6
    assert {int(r["standard_warranty_months"]) for r in war_rows} == {12, 18, 24}
    assert len(list((src / "PM04").glob("PM04_SYNTHETIC_Policy_*.*"))) == 6
    assert len(amc_rows) == 64
    assert {"Active", "Pending", "Expired", "Cancelled"}.issubset({r["renewal_status"] for r in amc_rows})
    assert len(tkt_rows) == 180
    assert {r["ticket_type"] for r in tkt_rows} == {"Breakdown", "Preventive_Maintenance", "Warranty", "Installation"}
    assert len(eng_rows) == 15
    assert len(asg_rows) == 210
    assert len(sku_rows) == 18
    assert len(usg_rows) == 95

    for table in (cust_rows, eq_rows, war_rows, amc_rows, tkt_rows, eng_rows, asg_rows, sku_rows, usg_rows):
        assert all(r["synthetic_label"] == "SYNTHETIC" for r in table)
        assert all(r["target_entity_code"] == "APE" for r in table)


def test_independent_demo_authorization_and_cross_mode_isolation(tmp_path: Path) -> None:
    """INDEPENDENT_DEMO rejects real APE payloads/tokens and stays isolated from STAGE3B & SYNTHETIC_FIXTURE."""
    summary = json.loads((DEMO_ROOT / "03_Manifests" / "Collection_Summary.json").read_text(encoding="utf-8"))
    reg_path = DEMO_ROOT / "04_Demo_Registry" / "independent_demo_registry.json"
    pm01_m = DEMO_ROOT / next(b["manifest_relpath"] for b in summary["dataset_bundles"] if b["dataset_id"] == "PM01" and b["file_format"] == "CSV")
    pm11_m = DEMO_ROOT / next(b["manifest_relpath"] for b in summary["dataset_bundles"] if b["dataset_id"] == "PM11" and b["file_format"] == "CSV")

    # 1. Real MC06 registry cannot be passed into INDEPENDENT_DEMO mode
    rc_conflict, res_conflict = run_gatekeeper(
        pm01_m,
        DEMO_ROOT,
        mode=contracts.MODE_INDEPENDENT_DEMO,
        demo_root=DEMO_ROOT,
        demo_registry_path=reg_path,
        mc06_registry_path=reg_path,
    )
    assert rc_conflict == contracts.EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert any("MODE_CONFLICT_REJECTED" in e for e in res_conflict["receipt"]["errors"])

    # 2. Payload lacking 'SYNTHETIC' label is rejected even if manifest claims SYNTHETIC_INDEPENDENT_DEMO
    isolated_demo = tmp_path / "demo_iso"
    batch_dir = isolated_demo / "PM01"
    batch_dir.mkdir(parents=True)
    real_like_csv = (
        b"unit_id,model_type,product_family,customer_id,region\n"
        b"APE-REAL-001,Horizontal Autoclave,Autoclave,CUST_0001,West\n"
    )
    sha = hashlib.sha256(real_like_csv).hexdigest().lower()
    fname = f"PM01_BATCH_20261209_555_{sha[:8]}.csv"
    (batch_dir / fname).write_bytes(real_like_csv)
    m_real_like = batch_dir / "manifest.json"
    m_real_like.write_text(json.dumps({
        "batch_id": "BATCH_20261209_555",
        "dataset_id": "PM01",
        "file_format": "CSV",
        "original_filename": fname,
        "file_relpath": f"PM01/{fname}",
        "raw_storage_relpath": f"demo/raw/BATCH_20261209_555/{fname}",
        "sha256_checksum": sha,
        "file_size_bytes": len(real_like_csv),
        "target_entity_code": "APE",
        "source_system_tag": "DEMO_SYNTH_ERP",
        "mc06_release_ref": "DEMO-NO-MC06",
        "demo_auth_ref": "DEMO-AUTH-TEST-001",
        "received_date": "2026-12-09",
        "data_classification": "SYNTHETIC_INDEPENDENT_DEMO",
        "synthetic_label": "SYNTHETIC",
    }), encoding="utf-8")
    test_reg = isolated_demo / "demo_reg.json"
    test_reg.write_text(json.dumps({
        "registry_mode": "INDEPENDENT_DEMO",
        "real_company_data_permitted": False,
        "real_mc01_to_mc06_status": "PENDING",
        "demo_authorizations": [{
            "demo_auth_ref": "DEMO-AUTH-TEST-001",
            "status": "DEMO_APPROVED",
            "synthetic_only": True,
            "real_company_data_permitted": False,
            "target_entity_code": "APE",
            "allowed_datasets": ["PM01"],
            "allowed_batches": ["BATCH_20261209_555"],
        }],
    }), encoding="utf-8")
    rc_nosynth, res_nosynth = run_gatekeeper(
        m_real_like,
        isolated_demo,
        mode=contracts.MODE_INDEPENDENT_DEMO,
        demo_root=isolated_demo,
        demo_registry_path=test_reg,
    )
    assert rc_nosynth == contracts.EXIT_RECEIPT_OR_SCOPE_REJECTED
    assert any("DEMO_NON_SYNTHETIC_PAYLOAD_REJECTED" in e for e in res_nosynth["receipt"]["errors"])

    # 3. CLI subprocess works cleanly in INDEPENDENT_DEMO mode for PM11 while SCR stays False
    proc = subprocess.run(
        [
            sys.executable, "-m", "scripts.ingestion.gatekeeper_cli", "gatekeep",
            "--mode", "INDEPENDENT_DEMO",
            "--demo-root", str(DEMO_ROOT),
            "--demo-registry", str(reg_path),
            "--manifest", str(pm11_m),
            "--base-dir", str(DEMO_ROOT),
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0
    assert proc.stderr == ""
    cli_res = json.loads(proc.stdout)
    assert cli_res["governance_mode"] == "INDEPENDENT_DEMO"
    assert cli_res["outcome"] == "PASS_ZERO_PII"
    assert contracts.SCR_AUTHORIZATION_ENABLED is False

    # 4. Real MC-01..MC-06 confirmation register remains strictly PENDING
    mc_txt = (REPO_ROOT / "02_Data_Readiness" / "Batch4_MC_Confirmation_Register.md").read_text(encoding="utf-8")
    assert "ALL 6 CONFIRMATIONS PENDING" in mc_txt
    assert "PENDING MANAGEMENT RESPONSE" in mc_txt or "**`PENDING`**" in mc_txt
