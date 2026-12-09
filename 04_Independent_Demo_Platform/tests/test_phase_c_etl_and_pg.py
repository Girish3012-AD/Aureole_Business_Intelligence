"""Phase C End-to-End Track 1 ETL & Live PostgreSQL 16.14 Verification Suite.

Verifies against isolated disposable PostgreSQL 16.14 + 04_Independent_Demo_Platform:
- Live PG 16.14 schema/RBAC deployment parity & identical re-run check.
- Immutable raw archiving (SHA-256 verification, 0444 read-only mode, no silent overwrite, tamper fail-closed).
- Gatekeeper INDEPENDENT_DEMO acceptance/rejection & STAGE3B / real MC-01..MC-06 / SCR isolation.
- End-to-end Core 4 (PM04, PM01, PM05, PM06) + Optional Demo (PM11, PM12) ETL lifecycle.
- Trigger-enforced staging transitions (RECEIVED -> PASS_ZERO_PII -> DRY_RUN_PASS -> COMMITTED / ROLLED_BACK / ABORTED).
- Mass balance (Delta = 0) & 3-path idempotency (exact duplicate skip, 1-row delta update, 120-row unchanged no-op).
- Authoritative Slice 4 KPI execution & independent mathematical reconciliation (50/50 assertions) + REQ-KPI-03 hold guard.
- Least-privilege ape_bi_reader RBAC denial enforcement & scheduled runner integration.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import stat
import sys
from pathlib import Path
from typing import Any, Dict

import psycopg2
import psycopg2.errors
import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
DEMO_ROOT = REPO_ROOT / "04_Independent_Demo_Platform"

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.ingestion import contracts  # noqa: E402
from scripts.ingestion.batch_registrar import register_and_archive_batch  # noqa: E402
from scripts.ops.scheduled_ingestion_runner import run_scheduled_ingestion_cycle  # noqa: E402
from scripts.qa.validate_slice4_kpi_spec import extract_sql_statements, split_sql_contracts  # noqa: E402


def _load_phase_c_runner():
    spec = importlib.util.spec_from_file_location(
        "phase_c_runner",
        DEMO_ROOT / "scripts" / "run_phase_c_etl_and_kpis.py",
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


phase_c_mod = _load_phase_c_runner()


def _connect_demo_pg():
    cfg = json.loads((DEMO_ROOT / "config" / "postgres_demo_config.json").read_text(encoding="utf-8"))["postgres_target"]
    return psycopg2.connect(
        host=cfg["host"],
        port=int(cfg["port"]),
        dbname=cfg["database"],
        user=cfg["admin_user"],
        password=phase_c_mod._resolve_pg_password(),
    )


@pytest.fixture(scope="module")
def phase_c_payload() -> Dict[str, Any]:
    """Executes the full Phase C ETL pipeline once against live PG 16.14 (without touching repo report files)."""
    return phase_c_mod.run_phase_c_pipeline(reset_db=True, write_deliverables=False)


def test_phase_c_pg_version_core_counts_and_mass_balance(phase_c_payload: Dict[str, Any]) -> None:
    """Verifies PG 16.14 engine, identical re-run parity, exact table counts, and zero mass-balance delta."""
    db_env = phase_c_payload["database_environment"]
    assert int(db_env["server_version_num"]) >= 160000
    assert "PostgreSQL 16.14" in db_env["pg_version"]
    assert db_env["identical_rerun_verified"] is True

    counts = phase_c_payload["pg_table_counts"]
    assert counts == {
        "ape_service.warranty_reference": 6,
        "ape_service.customer_reference": 40,
        "ape_service.equipment_master": 120,
        "ape_service.amc_contracts": 64,
        "ape_service.service_tickets": 180,
        "ape_service.engineer_reference": 15,
        "ape_service.service_assignments": 210,
        "ape_service.spare_parts_master": 18,
        "ape_service.spare_parts_usage": 95,
        "staging.ingestion_batch_log": 24,
        "staging.dq_quarantine": 32,
    }

    assert [b["dataset_id"] for b in phase_c_payload["core_batches"]] == ["PM04", "PM01", "PM05", "PM06"]
    for b in phase_c_payload["core_batches"] + phase_c_payload["optional_demo_batches"]:
        assert b["batch_status"] == "COMPLETED"
        assert b["staging_batch_status"] == "COMMITTED"
        assert b["archive_verified"] is True
        assert b["rows_quarantined"] == 0
        assert b["mass_balance_delta"] == 0

    for mb in phase_c_payload["mass_balance_summary"]:
        assert mb["mass_balance_delta"] == 0
        if not mb["skipped_idempotent"]:
            assert (
                mb["loaded_inserted"]
                + mb["loaded_updated"]
                + mb["unchanged_idempotent"]
                + mb["quarantined_rows"]
            ) == mb["source_rows"]


def test_phase_c_idempotency_all_three_paths(phase_c_payload: Dict[str, Any]) -> None:
    """Verifies exact duplicate skip, 1-row IS DISTINCT FROM delta update, 120-row unchanged re-upsert, and rollback."""
    idem = phase_c_payload["idempotency_checks"]

    exact = idem["exact_duplicate_rerun"]
    assert exact["batch_status"] == "IDEMPOTENT_ALREADY_COMMITTED"
    assert exact["staging_batch_status"] == "COMMITTED"
    assert exact["skipped_idempotent"] is True
    assert exact["duplicate_archive_detected"] is True
    assert exact["inserted_count"] == 0
    assert exact["updated_count"] == 0

    delta_info = idem["selective_delta_update"]
    delta_out = delta_info["outcome"]
    assert delta_out["batch_id"] == "BATCH_20261209_201"
    assert delta_out["total_rows_read"] == 120
    assert delta_out["inserted_count"] == 0
    assert delta_out["updated_count"] == 1
    assert delta_out["unchanged_idempotent_count"] == 119
    assert delta_info["equip_count_after"] == 120
    assert delta_info["unchanged_row_timestamp_preserved"] is True
    assert delta_info["modified_row_timestamp_refreshed"] is True

    rev = idem["revert_outcome"]
    assert rev["batch_id"] == "BATCH_20261209_202"
    assert rev["inserted_count"] == 0
    assert rev["updated_count"] == 1
    assert rev["unchanged_idempotent_count"] == 119

    unch = idem["unchanged_reupsert"]
    assert unch["batch_id"] == "BATCH_20261209_203"
    assert unch["batch_status"] == "COMPLETED"
    assert unch["staging_batch_status"] == "COMMITTED"
    assert unch["total_rows_read"] == 120
    assert unch["inserted_count"] == 0
    assert unch["updated_count"] == 0
    assert unch["unchanged_idempotent_count"] == 120
    assert unch["mass_balance_delta"] == 0

    rb = idem["rollback_drill"]
    assert rb["batch_id"] == "BATCH_20261209_201"
    assert rb["status"] == "ROLLBACK_COMPLETED"
    assert rb["pg_status"] == "ROLLED_BACK"


def test_phase_c_adversarial_quarantine_and_pii_blocks(phase_c_payload: Dict[str, Any]) -> None:
    """Verifies PII ABORTED/PII_BLOCK, Gatekeeper receipt rejection, and DQ quarantine persistence without polluting core."""
    adv_batches = phase_c_payload["adversarial_and_quarantine"]["batches"]
    by_id = {b.get("defect_id", b["batch_id"]): b for b in adv_batches}

    for pii_key in ("BATCH_20261209_911", "BATCH_20261209_912", "DEMO-DEF-007A"):
        rec = by_id[pii_key]
        assert rec["gate_outcome"] == "FAIL_PII_REJECTED"
        assert rec["staging_batch_status"] == "ABORTED"
        assert rec["rows_quarantined"] == 1

    for rej_key in ("BATCH_20261209_913", "BATCH_20261209_914"):
        rec = by_id[rej_key]
        assert rec["gate_outcome"] == "REJECTED_CONTRACT_OR_RECEIPT"
        assert rec["staging_batch_status"] is None

    for dq_key in (
        "DEMO-DEF-001",
        "DEMO-DEF-002",
        "DEMO-DEF-003",
        "DEMO-DEF-004",
        "DEMO-DEF-005",
        "DEMO-DEF-007B",
        "DEMO-DEF-008A",
        "DEMO-DEF-008B",
        "DEMO-DEF-008C",
        "DEMO-DEF-009A",
        "DEMO-DEF-009B",
        "DEMO-DEF-009C",
    ):
        rec = by_id[dq_key]
        assert rec["gate_outcome"] == "PASS_ZERO_PII"
        assert rec["staging_batch_status"] == "DRY_RUN_PASS"
        assert rec["rows_quarantined"] >= 1
        assert rec["mass_balance_delta"] == 0


def test_phase_c_kpi_reconciliation_and_governance_isolation(phase_c_payload: Dict[str, Any]) -> None:
    """Verifies 50/50 KPI reconciliation checks, REQ-KPI-03 hold guard, PM11/PM12 SCR isolation, and child cost switch."""
    assert phase_c_payload["governance_mode"] == contracts.MODE_INDEPENDENT_DEMO
    assert phase_c_payload["real_company_data_used"] is False
    assert phase_c_payload["real_mc01_to_mc06_status"] == "PENDING"
    assert phase_c_payload["scr_authorization_enabled"] is False
    assert contracts.SCR_AUTHORIZATION_ENABLED is False
    assert phase_c_payload["management_approved_kpis"] == 0

    rec = phase_c_payload["kpi_reconciliation"]
    assert rec["failed_checks"] == 0
    assert rec["total_checks"] == 50
    assert rec["passed_checks"] == 50

    # Authoritative SQL contracts must still have zero executable SQL for Q-KPI-03 (MTBF BLOCKED)
    sql_blocks = split_sql_contracts(
        (REPO_ROOT / "03_Database_Architecture" / "SQL" / "03_PreValidation_KPI_Reconciliation_Contracts.sql").read_text(
            encoding="utf-8"
        )
    )
    contract_map = {b["contract_id"]: extract_sql_statements(b["body"]) for b in sql_blocks}
    kpi03_blocks = [stmts for cid, stmts in contract_map.items() if "REQ-KPI-03" in cid]
    assert len(kpi03_blocks) == 1
    assert kpi03_blocks[0] == []

    # Verify explicit demonstration-only MTBF probe vs authoritative hold
    mtbf = phase_c_payload["kpi_sql_outputs"]["demo_mtbf_probe"]
    assert int(mtbf["qualifying_breakdown_tickets"]) == 45
    assert int(mtbf["eligible_units"]) == 120
    assert float(mtbf["demo_mtbf_calendar_hours"]) > 0
    kpi03_checks = [c for c in rec["checks"] if c["kpi_id"] == "REQ-KPI-03"]
    assert len(kpi03_checks) == 2
    assert all(c["passed"] and c["variance"] == "0.00" and "DEMO_ASSUMPTION_ONLY" in c["note"] for c in kpi03_checks)

    # Verify Core vs Post-PM11/PM12 child cost precedence switch in v_ticket_cost_summary
    core_cost = phase_c_payload["kpi_sql_outputs"]["core"]["Q-KPI-06-B (REQ-KPI-06)"][0]["sum_authoritative_total_inr"]
    ext_cost = phase_c_payload["kpi_sql_outputs"]["optional_extension"]["Q-KPI-06-B_POST_EXTENSION"][0]["sum_authoritative_total_inr"]
    assert core_cost == "1669213.66"
    assert ext_cost == "1798231.90"


def test_pg_trigger_lifecycle_guard_and_rbac_denials(phase_c_payload: Dict[str, Any]) -> None:
    """Verifies live PostgreSQL trigger rejects illegal state jumps and ape_bi_reader receives SQLSTATE 42501 on base tables."""
    assert phase_c_payload["rbac_bi_reader_denials"] == {
        "ape_service.service_tickets": True,
        "ape_service.amc_contracts": True,
        "staging.ingestion_batch_log": True,
    }

    conn = _connect_demo_pg()
    try:
        # 1. Trigger enforcement: illegal direct RECEIVED -> COMMITTED insert/update must fail
        with conn.cursor() as cur:
            cur.execute("SET LOCAL ROLE ape_etl_writer")
            cur.execute(
                """
                INSERT INTO staging.ingestion_batch_log (
                    batch_id, source_dataset_id, target_entity_code, source_system_tag,
                    original_filename, raw_storage_relpath, sha256_checksum,
                    mc06_release_ref, pii_scan_status, batch_status
                ) VALUES (
                    'BATCH_20261209_998', 'PM01', 'APE', 'SYNTHETIC',
                    'PM01_BATCH_20261209_998_aaaaaaaa.csv', 'data/raw/BATCH_20261209_998/PM01_BATCH_20261209_998_aaaaaaaa.csv',
                    repeat('a', 64), 'DEMO-TEST', 'PENDING', 'RECEIVED'
                )
                """
            )
            with pytest.raises(psycopg2.errors.RaiseException):
                cur.execute(
                    """
                    UPDATE staging.ingestion_batch_log
                       SET batch_status = 'COMMITTED'
                     WHERE batch_id = 'BATCH_20261209_998'
                    """
                )
        conn.rollback()

        # 2. RBAC verification: ape_bi_reader denied protected base/staging tables (42501), permitted on curated BI views + master lookup
        for denied_table in (
            "ape_service.service_tickets",
            "ape_service.amc_contracts",
            "staging.ingestion_batch_log",
            "staging.dq_quarantine",
        ):
            with conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE ape_bi_reader")
                with pytest.raises(psycopg2.errors.InsufficientPrivilege):
                    cur.execute(f"SELECT COUNT(*) FROM {denied_table}")
            conn.rollback()

        with conn.cursor() as cur:
            cur.execute("SET LOCAL ROLE ape_bi_reader")
            cur.execute("SELECT COUNT(*) FROM ape_service.equipment_master")
            assert int(cur.fetchone()[0]) == 120
            cur.execute("SELECT COUNT(*) FROM ape_service.v_equipment_amc_status")
            assert int(cur.fetchone()[0]) == 120
            cur.execute("SELECT COUNT(*) FROM ape_service.v_ticket_cost_summary")
            assert int(cur.fetchone()[0]) == 180
        conn.rollback()
    finally:
        conn.close()


def test_immutable_archive_duplicate_tamper_and_mode_isolation(tmp_path: Path) -> None:
    """Verifies mode 0444 archive protection, no silent overwrite, tamper fail-closed, and auth isolation."""
    manifest_dir = DEMO_ROOT / "03_Manifests"
    pm04_manifest = manifest_dir / "PM04_BATCH_20261209_107_extracted_csv_manifest.json"
    demo_reg = DEMO_ROOT / "04_Demo_Registry" / "independent_demo_registry.json"
    archive_root = tmp_path / "archive"

    # First archive succeeds and clears write bit (0o444 semantics)
    reg1 = register_and_archive_batch(
        pm04_manifest,
        DEMO_ROOT,
        mode=contracts.MODE_INDEPENDENT_DEMO,
        demo_root=DEMO_ROOT,
        demo_registry_path=demo_reg,
        archive_root=archive_root,
    )
    assert reg1.accepted is True
    assert reg1.archive_verified is True
    assert reg1.duplicate_archive_detected is False
    archived = Path(reg1.archived_raw_path)
    assert archived.is_file()
    assert (os.stat(archived).st_mode & stat.S_IWRITE) == 0

    # Identical second archive detects existing immutable copy without overwriting
    reg2 = register_and_archive_batch(
        pm04_manifest,
        DEMO_ROOT,
        mode=contracts.MODE_INDEPENDENT_DEMO,
        demo_root=DEMO_ROOT,
        demo_registry_path=demo_reg,
        archive_root=archive_root,
    )
    assert reg2.accepted is True
    assert reg2.duplicate_archive_detected is True
    assert reg2.archive_verified is True
    assert reg2.archived_sha256 == reg1.sha256_checksum

    # Simulating post-archive byte tampering fails closed
    os.chmod(archived, stat.S_IWRITE | stat.S_IREAD)
    archived.write_bytes(archived.read_bytes() + b"\nTAMPERED")
    os.chmod(archived, stat.S_IREAD)
    reg3 = register_and_archive_batch(
        pm04_manifest,
        DEMO_ROOT,
        mode=contracts.MODE_INDEPENDENT_DEMO,
        demo_root=DEMO_ROOT,
        demo_registry_path=demo_reg,
        archive_root=archive_root,
    )
    assert reg3.accepted is False
    assert reg3.gate_outcome == "ARCHIVE_TAMPER_DETECTED"
    assert reg3.archive_verified is False

    # Cross-mode isolation: Stage 3B rejects DEMO manifests, and INDEPENDENT_DEMO rejects real APE filenames
    reg_stage3b_reject = register_and_archive_batch(
        pm04_manifest,
        DEMO_ROOT,
        mode=contracts.MODE_STAGE3B_AUTHORIZED,
        archive_root=tmp_path / "archive_s3b",
    )
    assert reg_stage3b_reject.accepted is False

    fake_real_csv = tmp_path / "APE_Real_PM04.csv"
    fake_real_csv.write_text("warranty_policy_id,model_type\nWP-01,Autoclave\n", encoding="utf-8")
    fake_sha = hashlib.sha256(fake_real_csv.read_bytes()).hexdigest().lower()
    fake_manifest = tmp_path / "fake_real_manifest.json"
    fake_manifest.write_text(
        json.dumps(
            {
                "batch_id": "BATCH_20261209_999",
                "dataset_id": "PM04",
                "file_relpath": fake_real_csv.name,
                "sha256": fake_sha,
            }
        ),
        encoding="utf-8",
    )
    reg_demo_reject = register_and_archive_batch(
        fake_manifest,
        tmp_path,
        mode=contracts.MODE_INDEPENDENT_DEMO,
        demo_root=DEMO_ROOT,
        demo_registry_path=demo_reg,
        archive_root=tmp_path / "archive_iso",
    )
    assert reg_demo_reject.accepted is False

    # Scheduled runner cleanly processes Core 4 in INDEPENDENT_DEMO mode (in-memory loader check)
    sched_out = run_scheduled_ingestion_cycle(
        [
            manifest_dir / "PM04_BATCH_20261209_107_extracted_csv_manifest.json",
            manifest_dir / "PM01_BATCH_20261209_001_csv_manifest.json",
            manifest_dir / "PM05_BATCH_20261209_003_csv_manifest.json",
            manifest_dir / "PM06_BATCH_20261209_005_csv_manifest.json",
        ],
        DEMO_ROOT,
        lockfile_path=tmp_path / "phase_c_test.lock",
        telemetry_out_path=tmp_path / "phase_c_telemetry.json",
        mode=contracts.MODE_INDEPENDENT_DEMO,
        demo_root=DEMO_ROOT,
        demo_registry_path=demo_reg,
        archive_root=tmp_path / "sched_archive",
        pg_connection=None,
    )
    assert sched_out["status"] == "CYCLE_COMPLETED"
    assert sched_out["batches_processed"] == 4
    assert sched_out["total_rows_accepted"] == 370
    assert sched_out["total_rows_quarantined"] == 0
