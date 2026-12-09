"""Stage 3B Batch Registrar & Immutable Raw File Archiver (T1-008).

Executes Gatekeeper receipt verification + ANON-01..05 PII scanning,
archives verified payloads to an immutable raw storage directory,
and builds the staging.ingestion_batch_log ledger record.
"""

from __future__ import annotations

import os
import stat
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional, Union

from scripts.ingestion import contracts
from scripts.ingestion.gatekeeper_cli import run_gatekeeper


@dataclass(frozen=True)
class RegisteredBatchArtifact:
    """Immutable registration record corresponding to staging.ingestion_batch_log."""

    accepted: bool
    exit_code: int
    gate_outcome: str
    governance_mode: str
    batch_id: Optional[str]
    source_dataset_id: Optional[str]
    source_system_tag: Optional[str]
    original_filename: Optional[str]
    file_format: Optional[str]
    sha256_checksum: Optional[str]
    file_size_bytes: Optional[int]
    raw_storage_relpath: Optional[str]
    archived_raw_path: Optional[str]
    mc06_release_ref: Optional[str]
    received_date: Optional[str]
    row_count: int
    column_count: int
    errors: list[str]
    pii_quarantine_payload: Optional[Dict[str, Any]]
    registered_at_utc: str

    def to_sql_batch_log_params(
        self,
        *,
        total_rows_read: int = 0,
        rows_accepted_to_core: int = 0,
        rows_quarantined: int = 0,
        batch_status: str = "VALIDATED",
    ) -> Dict[str, Any]:
        """Formats parameters for INSERT INTO staging.ingestion_batch_log."""
        return {
            "batch_id": self.batch_id,
            "source_dataset_id": self.source_dataset_id,
            "source_system_tag": self.source_system_tag,
            "original_filename": self.original_filename,
            "file_format": self.file_format,
            "sha256_checksum": self.sha256_checksum,
            "raw_storage_relpath": self.raw_storage_relpath,
            "mc06_release_ref": self.mc06_release_ref,
            "received_date": self.received_date,
            "total_rows_read": total_rows_read,
            "rows_accepted_to_core": rows_accepted_to_core,
            "rows_quarantined": rows_quarantined,
            "batch_status": batch_status,
            "imported_by": "ape_etl_loader",
        }


def register_and_archive_batch(
    manifest_path: Union[Path, str],
    base_dir: Union[Path, str],
    *,
    mode: str = contracts.MODE_SYNTHETIC_FIXTURE,
    landing_root: Optional[Union[Path, str]] = None,
    mc06_registry_path: Optional[Union[Path, str]] = None,
    archive_root: Optional[Union[Path, str]] = None,
) -> RegisteredBatchArtifact:
    """Runs Gatekeeper verification + PII scan and optionally writes immutable raw archive copy."""
    exit_code, report = run_gatekeeper(
        manifest_path,
        base_dir,
        mode=mode,
        landing_root=landing_root,
        mc06_registry_path=mc06_registry_path,
    )
    receipt = report.get("receipt") or {}
    scan = report.get("scan") or {}
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    accepted = exit_code == contracts.EXIT_PASS_ZERO_PII
    archived_path_str: Optional[str] = None

    if accepted and archive_root is not None:
        import json as _json
        manifest_obj = _json.loads(Path(manifest_path).read_text(encoding="utf-8"))
        raw_rel = receipt.get("raw_storage_relpath") or manifest_obj.get("raw_storage_relpath")
        file_rel = manifest_obj.get("file_relpath")
        if raw_rel and file_rel:
            resolved_src = (Path(base_dir).resolve() / str(file_rel)).resolve()
            dest_root = Path(archive_root).resolve()
            dest_file = (dest_root / raw_rel).resolve()
            if not dest_file.is_relative_to(dest_root):
                raise ValueError("Archive destination escapes archive_root")
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            if dest_file.exists():
                os.chmod(dest_file, stat.S_IRUSR | stat.S_IWUSR)
            payload_bytes = resolved_src.read_bytes()
            dest_file.write_bytes(payload_bytes)
            # Make archived raw file read-only (immutable raw landing preservation)
            os.chmod(dest_file, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
            archived_path_str = str(dest_file)

    return RegisteredBatchArtifact(
        accepted=accepted,
        exit_code=exit_code,
        gate_outcome=str(report.get("outcome", "UNKNOWN")),
        governance_mode=str(report.get("governance_mode", mode)),
        batch_id=receipt.get("batch_id"),
        source_dataset_id=receipt.get("dataset_id"),
        source_system_tag=receipt.get("source_system_tag"),
        original_filename=receipt.get("original_filename"),
        file_format=receipt.get("file_format"),
        sha256_checksum=receipt.get("actual_sha256"),
        file_size_bytes=receipt.get("file_size_bytes"),
        raw_storage_relpath=receipt.get("raw_storage_relpath"),
        archived_raw_path=archived_path_str,
        mc06_release_ref=receipt.get("mc06_release_ref"),
        received_date=receipt.get("received_date"),
        row_count=int(scan.get("row_count", 0)) if scan else 0,
        column_count=int(scan.get("column_count", 0)) if scan else 0,
        errors=list(receipt.get("errors", [])),
        pii_quarantine_payload=scan.get("sql_quarantine_payload") if scan else None,
        registered_at_utc=now_iso,
    )
