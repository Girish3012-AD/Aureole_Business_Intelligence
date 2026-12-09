"""Scheduled Production Batch Ingestion Runner with Atomic Lockfile & Telemetry (SH-005).

Orchestrates an ordered sequence of dataset manifests (PM04 -> PM01 -> PM05 -> PM06)
using Stage3BETLLoader while preventing concurrent overlapping runs via a PID lockfile
and emitting structured execution telemetry.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Union

from scripts.ingestion import contracts
from scripts.ingestion.normalizer import ENGINEER_POLICY_OPT_C3_EXCLUDE
from scripts.ingestion.stage3b_etl_loader import Stage3BETLLoader


def run_scheduled_ingestion_cycle(
    manifests: Sequence[Union[Path, str]],
    base_dir: Union[Path, str],
    *,
    lockfile_path: Union[Path, str],
    telemetry_out_path: Optional[Union[Path, str]] = None,
    mode: str = contracts.MODE_SYNTHETIC_FIXTURE,
    landing_root: Optional[Union[Path, str]] = None,
    mc06_registry_path: Optional[Union[Path, str]] = None,
    demo_root: Optional[Union[Path, str]] = None,
    demo_registry_path: Optional[Union[Path, str]] = None,
    archive_root: Optional[Union[Path, str]] = None,
    engineer_policy: str = ENGINEER_POLICY_OPT_C3_EXCLUDE,
    pg_connection: Any = None,
    pg_role: Optional[str] = "ape_etl_writer",
) -> Dict[str, Any]:
    """Executes an atomic scheduled ingestion cycle across a list of manifests."""
    lpath = Path(lockfile_path).resolve()
    if lpath.exists():
        return {
            "status": "SKIPPED_LOCKED",
            "reason": f"Active ingestion lockfile present at {lpath.name}",
        }

    lpath.parent.mkdir(parents=True, exist_ok=True)
    lpath.write_text(
        json.dumps({"pid": os.getpid(), "started_at": datetime.now(timezone.utc).isoformat()}),
        encoding="utf-8",
    )
    try:
        loader = Stage3BETLLoader(
            mode=mode,
            landing_root=landing_root,
            mc06_registry_path=mc06_registry_path,
            demo_root=demo_root,
            demo_registry_path=demo_registry_path,
            archive_root=archive_root,
            engineer_policy=engineer_policy,
            pg_connection=pg_connection,
            pg_role=pg_role,
        )
        batch_outcomes: List[Dict[str, Any]] = []
        for mpath in manifests:
            outcome = loader.load_batch_from_manifest(mpath, base_dir)
            batch_outcomes.append(outcome.to_dict())

        summary = {
            "status": "CYCLE_COMPLETED",
            "completed_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "governance_mode": mode,
            "engineer_policy": engineer_policy,
            "batches_processed": len(batch_outcomes),
            "total_rows_accepted": sum(b["rows_accepted_to_core"] for b in batch_outcomes),
            "total_rows_quarantined": sum(b["rows_quarantined"] for b in batch_outcomes),
            "batches": batch_outcomes,
        }
        if telemetry_out_path is not None:
            tpath = Path(telemetry_out_path).resolve()
            tpath.parent.mkdir(parents=True, exist_ok=True)
            tpath.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        return summary
    finally:
        if lpath.exists():
            lpath.unlink()
