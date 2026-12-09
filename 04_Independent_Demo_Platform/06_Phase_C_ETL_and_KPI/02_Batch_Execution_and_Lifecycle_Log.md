# AureoleBI Phase C — Batch Execution & Lifecycle Log

- **PostgreSQL Engine:** `PostgreSQL 16.14 on x86_64-pc-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit`
- **Identical Re-Run Schema Parity Check:** `True`
- **Governance Mode:** `INDEPENDENT_DEMO` (`Real APE data: False`, `MC-01–MC-06: PENDING`)

## Core & Optional Batch Lifecycle Ledger

| Batch ID | Dataset | Gatekeeper | Raw Archive SHA Verified | Staging Status | Core Status | Read | Inserted | Updated | Quarantined |
|---|---|---|---|---|---|---|---|---|---|
| `BATCH_20261209_107` | `PM04` | `PASS_ZERO_PII` | `True` | `COMMITTED` | `COMPLETED` | 6 | 6 | 0 | 0 |
| `BATCH_20261209_001` | `PM01` | `PASS_ZERO_PII` | `True` | `COMMITTED` | `COMPLETED` | 120 | 120 | 0 | 0 |
| `BATCH_20261209_003` | `PM05` | `PASS_ZERO_PII` | `True` | `COMMITTED` | `COMPLETED` | 64 | 64 | 0 | 0 |
| `BATCH_20261209_005` | `PM06` | `PASS_ZERO_PII` | `True` | `COMMITTED` | `COMPLETED` | 180 | 180 | 0 | 0 |
| `BATCH_20261209_007` | `PM11` | `PASS_ZERO_PII` | `True` | `COMMITTED` | `COMPLETED` | 210 | 210 | 0 | 0 |
| `BATCH_20261209_009` | `PM12` | `PASS_ZERO_PII` | `True` | `COMMITTED` | `COMPLETED` | 95 | 95 | 0 | 0 |

## PostgreSQL Final Table Counts (`ape_service` + `staging`)

| Object | Live PG Row Count |
|---|---|
| `ape_service.warranty_reference` | `6` |
| `ape_service.customer_reference` | `40` |
| `ape_service.equipment_master` | `120` |
| `ape_service.amc_contracts` | `64` |
| `ape_service.service_tickets` | `180` |
| `ape_service.engineer_reference` | `15` |
| `ape_service.service_assignments` | `210` |
| `ape_service.spare_parts_master` | `18` |
| `ape_service.spare_parts_usage` | `95` |
| `staging.ingestion_batch_log` | `24` |
| `staging.dq_quarantine` | `32` |
