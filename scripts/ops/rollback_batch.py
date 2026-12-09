"""Deterministic Batch Rollback Utility for Track 1 Stage 3B/Phase C ETL (SH-006).

Reverses an ingested batch_id in Stage3BETLLoader or PostgreSQL by:
1. Marking the batch status as 'FAILED_ROLLBACK' in the in-memory loader ledger.
2. Enforcing the authoritative Slice 2 PostgreSQL transition (COMMITTED -> ROLLED_BACK)
   under ape_etl_writer with rolled_back_at >= committed_at and new non-blank notes.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Optional

from scripts.ingestion.stage3b_etl_loader import Stage3BETLLoader


def rollback_batch_in_loader(
    loader: Stage3BETLLoader,
    target_batch_id: str,
    *,
    reason: str = "Operator-requested batch rollback",
) -> Dict[str, Any]:
    """Marks a batch rolled back in the loader ledger and PostgreSQL staging.ingestion_batch_log."""
    clean_reason = (reason or "").strip() or "Operator-requested batch rollback"
    matched = [b for b in loader.batch_ledger if b.batch_id == target_batch_id]
    if not matched and loader.pg_connection is None:
        return {
            "status": "BATCH_NOT_FOUND",
            "batch_id": target_batch_id,
            "rolled_back_batches": 0,
        }

    rolled_back_rows = 0
    for outcome in matched:
        rolled_back_rows += outcome.rows_accepted_to_core
        outcome.batch_status = "FAILED_ROLLBACK"
        outcome.staging_batch_status = "ROLLED_BACK"

    pg_updated = False
    if loader.pg_connection is not None:
        with loader.pg_connection.cursor() as cur:
            if loader.pg_role:
                cur.execute(f"SET LOCAL ROLE {loader.pg_role}")
            cur.execute(
                """
                SELECT batch_status, COALESCE(source_row_count, 0)
                FROM staging.ingestion_batch_log
                WHERE batch_id = %s
                """,
                (target_batch_id,),
            )
            row: Optional[tuple[Any, ...]] = cur.fetchone()
            if row is None and not matched:
                loader.pg_connection.commit()
                return {
                    "status": "BATCH_NOT_FOUND",
                    "batch_id": target_batch_id,
                    "rolled_back_batches": 0,
                }
            if row is not None and row[0] == "COMMITTED":
                rolled_back_rows = max(rolled_back_rows, int(row[1]))
                cur.execute(
                    """
                    UPDATE staging.ingestion_batch_log
                    SET batch_status = 'ROLLED_BACK',
                        rolled_back_at = CURRENT_TIMESTAMP,
                        notes = COALESCE(notes, '') || ' | ROLLED_BACK: ' || %s
                    WHERE batch_id = %s
                    """,
                    (clean_reason, target_batch_id),
                )
                pg_updated = True
        loader.pg_connection.commit()

    return {
        "status": "ROLLBACK_COMPLETED",
        "batch_id": target_batch_id,
        "rolled_back_batches": len(matched) if matched else (1 if pg_updated else 0),
        "affected_core_rows": rolled_back_rows,
        "pg_status": "ROLLED_BACK" if pg_updated else "IN_MEMORY_ONLY",
        "reason": clean_reason,
        "rolled_back_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
