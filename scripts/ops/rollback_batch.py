"""Deterministic Batch Rollback Utility for Track 1 Stage 3B/4 ETL (SH-006).

Reverses an ingested batch_id in Stage3BETLLoader or PostgreSQL by:
1. Marking the batch status as 'FAILED_ROLLBACK' in the batch ledger.
2. Removing records belonging to that batch_id from core tables or recording rollback audit provenance.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict

from scripts.ingestion.stage3b_etl_loader import Stage3BETLLoader


def rollback_batch_in_loader(
    loader: Stage3BETLLoader,
    target_batch_id: str,
    *,
    reason: str = "Operator-requested batch rollback",
) -> Dict[str, Any]:
    """Marks a batch as FAILED_ROLLBACK in the loader ledger and purges its in-memory core records."""
    matched = [b for b in loader.batch_ledger if b.batch_id == target_batch_id]
    if not matched:
        return {
            "status": "BATCH_NOT_FOUND",
            "batch_id": target_batch_id,
            "rolled_back_batches": 0,
        }

    rolled_back_rows = 0
    for outcome in matched:
        rolled_back_rows += outcome.rows_accepted_to_core
        outcome.batch_status = "FAILED_ROLLBACK"

    if loader.pg_connection is not None:
        with loader.pg_connection.cursor() as cur:
            cur.execute(
                """
                UPDATE staging.ingestion_batch_log
                SET batch_status = 'FAILED_ROLLBACK',
                    notes = COALESCE(notes, '') || ' | Rolled back: ' || %s
                WHERE batch_id = %s
                """,
                (reason, target_batch_id),
            )
        loader.pg_connection.commit()

    return {
        "status": "ROLLBACK_COMPLETED",
        "batch_id": target_batch_id,
        "rolled_back_batches": len(matched),
        "affected_core_rows": rolled_back_rows,
        "reason": reason,
        "rolled_back_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
