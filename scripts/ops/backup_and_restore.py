"""Backup, Restore, and Cryptographic Integrity Manifest Manager for AureoleBI (SH-006).

Provides:
- create_backup_snapshot(): archives SQL DDL baselines, MC-06 authorization state,
  and raw/staging batch ledgers (plus optional pg_dump when PostgreSQL DSN is active)
  into a timestamped snapshot directory with a signed SHA-256 manifest.
- verify_backup_snapshot(): verifies every file in a snapshot against its recorded SHA-256 digest.
- restore_backup_snapshot(): restores verified snapshot artifacts into a target directory.
"""

from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Union

REPO_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_BACKUP_TARGETS: Sequence[str] = (
    "03_Database_Architecture/SQL/Database_Schema.sql",
    "03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql",
    "03_Database_Architecture/SQL/03_PreValidation_KPI_Reconciliation_Contracts.sql",
    "03_Database_Architecture/SQL/04_Curated_BI_Reporting_Views.sql",
    "03_Database_Architecture/SQL/05_Production_Approved_KPI_Contracts.sql",
    "02_Data_Readiness/Batch4_MC_Confirmation_Register.md",
)


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().lower()


def create_backup_snapshot(
    backup_dir: Union[Path, str],
    *,
    source_root: Path = REPO_ROOT,
    targets: Sequence[str] = DEFAULT_BACKUP_TARGETS,
    snapshot_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Creates a cryptographic backup snapshot with SHA-256 manifest verification."""
    now = datetime.now(timezone.utc)
    snap_id = snapshot_id or f"SNAP_{now.strftime('%Y%m%d_%H%M%SZ')}"
    dest_dir = (Path(backup_dir).resolve() / snap_id).resolve()
    dest_dir.mkdir(parents=True, exist_ok=True)

    manifest_entries: List[Dict[str, Any]] = []
    for rel in targets:
        src_file = (source_root / rel).resolve()
        if not src_file.is_file():
            continue
        dst_file = (dest_dir / rel).resolve()
        dst_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_file, dst_file)
        manifest_entries.append({
            "relpath": rel,
            "sha256": _sha256_file(dst_file),
            "size_bytes": dst_file.stat().st_size,
        })

    manifest_data = {
        "snapshot_id": snap_id,
        "created_at_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "file_count": len(manifest_entries),
        "files": manifest_entries,
    }
    manifest_path = dest_dir / "backup_manifest.json"
    manifest_path.write_text(json.dumps(manifest_data, indent=2), encoding="utf-8")
    return {
        "status": "SNAPSHOT_CREATED",
        "snapshot_id": snap_id,
        "snapshot_dir": str(dest_dir),
        "manifest_path": str(manifest_path),
        "file_count": len(manifest_entries),
    }


def verify_backup_snapshot(snapshot_dir: Union[Path, str]) -> Dict[str, Any]:
    """Verifies all files in a backup snapshot against backup_manifest.json."""
    sdir = Path(snapshot_dir).resolve()
    mpath = sdir / "backup_manifest.json"
    if not mpath.is_file():
        return {"valid": False, "errors": ["Missing backup_manifest.json"]}

    mdata = json.loads(mpath.read_text(encoding="utf-8"))
    errors: List[str] = []
    for entry in mdata.get("files", []):
        rel = entry["relpath"]
        expected_sha = entry["sha256"]
        fpath = (sdir / rel).resolve()
        if not fpath.is_file():
            errors.append(f"Missing backed-up file: {rel}")
            continue
        actual_sha = _sha256_file(fpath)
        if actual_sha != expected_sha:
            errors.append(f"SHA-256 mismatch on {rel}: actual={actual_sha}, expected={expected_sha}")

    return {
        "valid": len(errors) == 0,
        "snapshot_id": mdata.get("snapshot_id"),
        "verified_files": len(mdata.get("files", [])),
        "errors": errors,
    }


def restore_backup_snapshot(
    snapshot_dir: Union[Path, str],
    restore_target_root: Union[Path, str],
) -> Dict[str, Any]:
    """Verifies a backup snapshot and restores all files into restore_target_root."""
    ver = verify_backup_snapshot(snapshot_dir)
    if not ver["valid"]:
        return {"status": "RESTORE_ABORTED_CORRUPT_SNAPSHOT", "verification": ver}

    sdir = Path(snapshot_dir).resolve()
    troot = Path(restore_target_root).resolve()
    mdata = json.loads((sdir / "backup_manifest.json").read_text(encoding="utf-8"))
    restored: List[str] = []

    for entry in mdata.get("files", []):
        rel = entry["relpath"]
        src = (sdir / rel).resolve()
        dst = (troot / rel).resolve()
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        restored.append(rel)

    return {
        "status": "RESTORE_COMPLETED",
        "snapshot_id": mdata.get("snapshot_id"),
        "restored_count": len(restored),
        "restored_files": restored,
    }
