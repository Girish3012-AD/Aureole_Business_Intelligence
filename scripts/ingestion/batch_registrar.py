"""Stage 3B Batch Registrar & Immutable Raw File Archiver (T1-008).

Executes Gatekeeper receipt verification + ANON-01..05 PII scanning,
archives verified payloads to an immutable raw storage directory,
and builds the staging.ingestion_batch_log ledger record.
"""

from __future__ import annotations

import json
import os
import stat
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional, Union

from scripts.ingestion import contracts
from scripts.ingestion.gatekeeper_cli import run_gatekeeper
from scripts.ingestion.receipt_verifier import compute_sha256_bytes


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
    archived_sha256: Optional[str] = None
    archive_verified: bool = False
    duplicate_archive_detected: bool = False
    demo_auth_ref: Optional[str] = None

    def sql_canonical_raw_relpath(self) -> Optional[str]:
        """Returns the Slice 2 DDL-compliant canonical data/raw/<batch_id>/<filename> relpath."""
        if self.batch_id and self.original_filename:
            return f"data/raw/{self.batch_id}/{self.original_filename}"
        return self.raw_storage_relpath

    def to_sql_batch_log_params(
        self,
        *,
        total_rows_read: int = 0,
        rows_accepted_to_core: int = 0,
        rows_quarantined: int = 0,
        accepted_inserted_count: Optional[int] = None,
        accepted_updated_count: int = 0,
        batch_status: str = "RECEIVED",
        pii_scan_status: str = "PENDING",
        parent_reprocess_batch_id: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Formats parameters aligned 1:1 with staging.ingestion_batch_log in 02_Staging_and_RBAC_Extensions.sql."""
        ins_cnt = accepted_inserted_count if accepted_inserted_count is not None else rows_accepted_to_core
        provenance_parts = [f"mode={self.governance_mode}"]
        if self.raw_storage_relpath:
            provenance_parts.append(f"raw_relpath={self.raw_storage_relpath}")
        if self.demo_auth_ref:
            provenance_parts.append(f"demo_auth_ref={self.demo_auth_ref}")
        if notes:
            provenance_parts.append(notes)
        return {
            "batch_id": self.batch_id,
            "source_dataset_id": self.source_dataset_id,
            "target_entity_code": contracts.TARGET_ENTITY_CODE,
            "source_system_tag": self.source_system_tag or "UNKNOWN_MC03",
            "original_filename": self.original_filename,
            "raw_storage_relpath": self.sql_canonical_raw_relpath(),
            "sha256_checksum": self.sha256_checksum,
            "mc06_release_ref": self.mc06_release_ref or "DEMO-NO-MC06",
            "pii_scan_status": pii_scan_status,
            "source_row_count": total_rows_read,
            "accepted_inserted_count": ins_cnt,
            "accepted_updated_count": accepted_updated_count,
            "quarantined_row_count": rows_quarantined,
            "batch_status": batch_status,
            "parent_reprocess_batch_id": parent_reprocess_batch_id,
            "notes": " | ".join(provenance_parts),
        }


def register_and_archive_batch(
    manifest_path: Union[Path, str],
    base_dir: Union[Path, str],
    *,
    mode: str = contracts.MODE_SYNTHETIC_FIXTURE,
    landing_root: Optional[Union[Path, str]] = None,
    mc06_registry_path: Optional[Union[Path, str]] = None,
    demo_root: Optional[Union[Path, str]] = None,
    demo_registry_path: Optional[Union[Path, str]] = None,
    archive_root: Optional[Union[Path, str]] = None,
) -> RegisteredBatchArtifact:
    """Runs Gatekeeper verification + PII scan and writes an immutable, SHA-verified raw archive copy."""
    exit_code, report = run_gatekeeper(
        manifest_path,
        base_dir,
        mode=mode,
        landing_root=landing_root,
        mc06_registry_path=mc06_registry_path,
        demo_root=demo_root,
        demo_registry_path=demo_registry_path,
    )
    receipt = report.get("receipt") or {}
    scan = report.get("scan") or {}
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    accepted = exit_code == contracts.EXIT_PASS_ZERO_PII
    gate_outcome = str(report.get("outcome", "UNKNOWN"))
    errors = list(receipt.get("errors", []))
    archived_path_str: Optional[str] = None
    archived_sha: Optional[str] = None
    archive_verified = False
    duplicate_archive = False
    demo_auth_ref: Optional[str] = None

    try:
        manifest_obj = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
        if isinstance(manifest_obj, dict) and isinstance(manifest_obj.get("demo_auth_ref"), str):
            demo_auth_ref = manifest_obj.get("demo_auth_ref")
    except Exception:
        manifest_obj = {}

    if accepted and archive_root is not None:
        raw_rel = receipt.get("raw_storage_relpath") or (manifest_obj.get("raw_storage_relpath") if isinstance(manifest_obj, dict) else None)
        file_rel = manifest_obj.get("file_relpath") if isinstance(manifest_obj, dict) else None
        expected_sha = receipt.get("actual_sha256")
        if raw_rel and file_rel and expected_sha:
            resolved_src = (Path(base_dir).resolve() / str(file_rel)).resolve()
            dest_root = Path(archive_root).resolve()
            dest_file = (dest_root / str(raw_rel)).resolve()
            if not dest_file.is_relative_to(dest_root):
                raise ValueError("Archive destination escapes archive_root")

            if dest_file.exists():
                # Never overwrite an existing raw archive silently; verify byte integrity instead.
                existing_bytes = dest_file.read_bytes()
                existing_sha = compute_sha256_bytes(existing_bytes)
                if existing_sha != expected_sha:
                    accepted = False
                    gate_outcome = "ARCHIVE_TAMPER_DETECTED"
                    errors.append(
                        f"ARCHIVE_TAMPER_DETECTED: existing archive '{raw_rel}' digest does not match verified payload"
                    )
                else:
                    duplicate_archive = True
                    archive_verified = True
                    archived_sha = existing_sha
                    archived_path_str = str(dest_file)
                    if (dest_file.stat().st_mode & stat.S_IWUSR) != 0:
                        os.chmod(dest_file, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
            else:
                dest_file.parent.mkdir(parents=True, exist_ok=True)
                payload_bytes = resolved_src.read_bytes()
                dest_file.write_bytes(payload_bytes)
                os.chmod(dest_file, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
                # Re-read archived raw file to verify post-archive SHA-256 integrity
                archived_sha = compute_sha256_bytes(dest_file.read_bytes())
                if archived_sha != expected_sha:
                    accepted = False
                    gate_outcome = "ARCHIVE_VERIFICATION_FAILED"
                    errors.append("ARCHIVE_VERIFICATION_FAILED: post-write SHA-256 mismatch")
                else:
                    archive_verified = True
                    archived_path_str = str(dest_file)

    return RegisteredBatchArtifact(
        accepted=accepted,
        exit_code=exit_code if accepted else (contracts.EXIT_RECEIPT_OR_SCOPE_REJECTED if gate_outcome.startswith("ARCHIVE_") else exit_code),
        gate_outcome=gate_outcome,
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
        errors=errors,
        pii_quarantine_payload=scan.get("sql_quarantine_payload") if scan else None,
        registered_at_utc=now_iso,
        archived_sha256=archived_sha,
        archive_verified=archive_verified,
        duplicate_archive_detected=duplicate_archive,
        demo_auth_ref=demo_auth_ref,
    )
