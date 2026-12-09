# AureoleBI Phase C — Reconciliation & Idempotency Report

## Acceptance Mass-Balance Equation (`Source = Inserted + Updated + Unchanged + Quarantined` on re-upsert, `Delta = 0`)

| Batch ID | Dataset | Execution Status | Staging Status | Source | Inserted | Updated | Unchanged | Quarantined | Delta | Idempotent Skip |
|---|---|---|---|---|---|---|---|---|---|---|
| `BATCH_20261209_107` | `PM04` | `COMPLETED` | `COMMITTED` | 6 | 6 | 0 | 0 | 0 | `0` | `False` |
| `BATCH_20261209_001` | `PM01` | `COMPLETED` | `COMMITTED` | 120 | 120 | 0 | 0 | 0 | `0` | `False` |
| `BATCH_20261209_003` | `PM05` | `COMPLETED` | `COMMITTED` | 64 | 64 | 0 | 0 | 0 | `0` | `False` |
| `BATCH_20261209_005` | `PM06` | `COMPLETED` | `COMMITTED` | 180 | 180 | 0 | 0 | 0 | `0` | `False` |
| `BATCH_20261209_001` | `PM01` | `IDEMPOTENT_ALREADY_COMMITTED` | `COMMITTED` | 0 | 0 | 0 | 0 | 0 | `0` | `True` |
| `BATCH_20261209_201` | `PM01` | `COMPLETED` | `COMMITTED` | 120 | 0 | 1 | 119 | 0 | `0` | `False` |
| `BATCH_20261209_202` | `PM01` | `COMPLETED` | `COMMITTED` | 120 | 0 | 1 | 119 | 0 | `0` | `False` |
| `BATCH_20261209_203` | `PM01` | `COMPLETED` | `COMMITTED` | 120 | 0 | 0 | 120 | 0 | `0` | `False` |
| `BATCH_20261209_007` | `PM11` | `COMPLETED` | `COMMITTED` | 210 | 210 | 0 | 0 | 0 | `0` | `False` |
| `BATCH_20261209_009` | `PM12` | `COMPLETED` | `COMMITTED` | 95 | 95 | 0 | 0 | 0 | `0` | `False` |

## Idempotency Proofs

- **Exact Duplicate Re-Run (`BATCH_20261209_001`):** `batch_status=IDEMPOTENT_ALREADY_COMMITTED`, `duplicate_archive_detected=True`, `inserted=0`, `updated=0`.
- **Selective `IS DISTINCT FROM` Upsert (`BATCH_20261209_201`):** `120` source rows -> `inserted=0`, `updated=1` (`EQ_DEMO_0003` only), `unchanged=119`, `unchanged_row_timestamp_preserved=True`, `modified_row_timestamp_refreshed=True`, `equipment_master_count=120`.
- **Unchanged Re-Upsert (`BATCH_20261209_203`):** `120` source rows -> `inserted=0`, `updated=0`, `unchanged=120` (`batch_status=COMPLETED`, `staging_batch_status=COMMITTED`).
- **PostgreSQL `COMMITTED -> ROLLED_BACK` Drill:** `status=ROLLBACK_COMPLETED`, `pg_status=ROLLED_BACK`.
