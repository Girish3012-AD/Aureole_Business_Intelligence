"""Unit Tests for Track 1 Operational Tooling (deploy_track1_postgres, backup_and_restore, scheduled_ingestion_runner, rollback_batch)."""

from __future__ import annotations

from pathlib import Path

from scripts.ingestion import contracts
from scripts.ingestion.stage3b_etl_loader import Stage3BETLLoader
from scripts.ops.backup_and_restore import (
    create_backup_snapshot,
    restore_backup_snapshot,
    verify_backup_snapshot,
)
from scripts.ops.deploy_track1_postgres import deploy_to_postgres, verify_deployment_bundle
from scripts.ops.rollback_batch import rollback_batch_in_loader
from scripts.ops.scheduled_ingestion_runner import run_scheduled_ingestion_cycle


def test_deploy_track1_postgres_preflight_and_dry_run() -> None:
    """Verifies SHA-256 baseline locks on Database_Schema.sql and 02_Staging_and_RBAC_Extensions.sql + dry-run deployment."""
    bundle = verify_deployment_bundle()
    assert bundle["valid"] is True, f"Bundle verification errors: {bundle['errors']}"
    assert len(bundle["files"]) == 3

    res = deploy_to_postgres("", dry_run=True)
    assert res["status"] == "DRY_RUN_VERIFIED"


def test_backup_verify_and_restore_snapshot_lifecycle(tmp_path: Path) -> None:
    """Verifies cryptographic backup snapshot creation, tamper detection, and verified restoration."""
    backup_root = tmp_path / "backups"
    snap = create_backup_snapshot(backup_root, snapshot_id="SNAP_TEST_001")
    assert snap["status"] == "SNAPSHOT_CREATED"
    assert snap["file_count"] == 6

    ver = verify_backup_snapshot(snap["snapshot_dir"])
    assert ver["valid"] is True

    restore_target = tmp_path / "restored_workspace"
    rest = restore_backup_snapshot(snap["snapshot_dir"], restore_target)
    assert rest["status"] == "RESTORE_COMPLETED"
    assert rest["restored_count"] == 6
    assert (restore_target / "03_Database_Architecture/SQL/Database_Schema.sql").is_file()

    # Tamper with backed-up file and verify failure
    tampered = Path(snap["snapshot_dir"]) / "03_Database_Architecture/SQL/04_Curated_BI_Reporting_Views.sql"
    tampered.write_text("-- tampered\n", encoding="utf-8")
    ver_bad = verify_backup_snapshot(snap["snapshot_dir"])
    assert ver_bad["valid"] is False
    rest_bad = restore_backup_snapshot(snap["snapshot_dir"], tmp_path / "restored_bad")
    assert rest_bad["status"] == "RESTORE_ABORTED_CORRUPT_SNAPSHOT"


def test_scheduled_ingestion_runner_and_rollback(tmp_path: Path) -> None:
    """Verifies lockfile concurrency protection, scheduled batch execution over committed clean fixtures, and batch rollback."""
    fixtures_dir = contracts.PERMITTED_FIXTURES_DIR
    clean_manifests = [
        fixtures_dir / "clean" / "PM01_manifest.json",
        fixtures_dir / "clean" / "PM06_manifest.json",
    ]
    lockfile = tmp_path / "ingestion.lock"
    telemetry = tmp_path / "telemetry.json"

    # Active lockfile blocks concurrent run
    lockfile.write_text("locked", encoding="utf-8")
    blocked = run_scheduled_ingestion_cycle(clean_manifests, fixtures_dir, lockfile_path=lockfile)
    assert blocked["status"] == "SKIPPED_LOCKED"
    lockfile.unlink()

    # Normal run executes and removes lockfile on exit
    res = run_scheduled_ingestion_cycle(
        clean_manifests,
        fixtures_dir,
        lockfile_path=lockfile,
        telemetry_out_path=telemetry,
    )
    assert res["status"] == "CYCLE_COMPLETED"
    assert not lockfile.exists()
    assert telemetry.is_file()
    assert res["batches_processed"] == 2
    assert res["total_rows_accepted"] > 0

    # Rollback test
    loader = Stage3BETLLoader()
    out = loader.load_batch_from_manifest(fixtures_dir / "clean" / "PM01_manifest.json", fixtures_dir)
    rb = rollback_batch_in_loader(loader, out.batch_id, reason="QA test rollback")
    assert rb["status"] == "ROLLBACK_COMPLETED"
    assert loader.batch_ledger[0].batch_status == "FAILED_ROLLBACK"
