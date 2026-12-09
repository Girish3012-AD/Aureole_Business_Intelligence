# AureoleBI Phase C — Quarantine & Data-Quality Report

## Adversarial Batch & Staging DQ Outcomes

| Case / Defect | Dataset | Batch ID | Gate Outcome | Staging Status | Input Rows | Quarantined | Primary Rule Codes |
|---|---|---|---|---|---|---|---|
| `BATCH_20261209_911` | `PM06` | `BATCH_20261209_911` | `FAIL_PII_REJECTED` | `ABORTED` | 1 | 1 | `ANON-04` |
| `BATCH_20261209_912` | `PM01` | `BATCH_20261209_912` | `FAIL_PII_REJECTED` | `ABORTED` | 1 | 1 | `ANON-05` |
| `BATCH_20261209_913` | `PM01` | `BATCH_20261209_913` | `REJECTED_CONTRACT_OR_RECEIPT` | `None` | 0 | 0 | `REJECTED_CONTRACT_OR_RECEIPT` |
| `BATCH_20261209_914` | `PM01` | `BATCH_20261209_914` | `REJECTED_CONTRACT_OR_RECEIPT` | `None` | 0 | 0 | `REJECTED_CONTRACT_OR_RECEIPT` |
| `DEMO-DEF-001` | `PM01` | `BATCH_20261209_921` | `PASS_ZERO_PII` | `DRY_RUN_PASS` | 2 | 2 | `CF08_CASE_FOLDED_PK_COLLISION` |
| `DEMO-DEF-002` | `PM06` | `BATCH_20261209_922` | `PASS_ZERO_PII` | `DRY_RUN_PASS` | 3 | 2 | `CF08_CASE_FOLDED_PK_COLLISION` |
| `DEMO-DEF-003` | `PM01` | `BATCH_20261209_923` | `PASS_ZERO_PII` | `DRY_RUN_PASS` | 2 | 2 | `FK_ORPHAN` |
| `DEMO-DEF-004` | `PM05` | `BATCH_20261209_924` | `PASS_ZERO_PII` | `DRY_RUN_PASS` | 2 | 2 | `FK_ORPHAN, ORPHAN_UNIT_ID_FK` |
| `DEMO-DEF-005` | `PM06` | `BATCH_20261209_925` | `PASS_ZERO_PII` | `DRY_RUN_PASS` | 4 | 4 | `FK_ORPHAN, ORPHAN_UNIT_ID_FK, SELF_PARENT_TICKET` |
| `DEMO-DEF-007A` | `PM01` | `BATCH_20261209_926` | `FAIL_PII_REJECTED` | `ABORTED` | 1 | 1 | `ANON-01` |
| `DEMO-DEF-007B` | `PM06` | `BATCH_20261209_927` | `PASS_ZERO_PII` | `DRY_RUN_PASS` | 3 | 3 | `MISSING_MANDATORY_FIELD, MISSING_PRIMARY_KEY, ORPHAN_UNIT_ID_FK` |
| `DEMO-DEF-008A` | `PM01` | `BATCH_20261209_928` | `PASS_ZERO_PII` | `DRY_RUN_PASS` | 4 | 4 | `DATE_CHRONOLOGY_ERROR` |
| `DEMO-DEF-008B` | `PM05` | `BATCH_20261209_929` | `PASS_ZERO_PII` | `DRY_RUN_PASS` | 1 | 1 | `DATE_CHRONOLOGY_ERROR` |
| `DEMO-DEF-008C` | `PM06` | `BATCH_20261209_930` | `PASS_ZERO_PII` | `DRY_RUN_PASS` | 2 | 2 | `DATE_CHRONOLOGY_ERROR` |
| `DEMO-DEF-009A` | `PM01` | `BATCH_20261209_931` | `PASS_ZERO_PII` | `DRY_RUN_PASS` | 3 | 2 | `INVALID_NUMERIC_OR_CATEGORY` |
| `DEMO-DEF-009B` | `PM05` | `BATCH_20261209_932` | `PASS_ZERO_PII` | `DRY_RUN_PASS` | 3 | 2 | `INVALID_NUMERIC_OR_CATEGORY` |
| `DEMO-DEF-009C` | `PM06` | `BATCH_20261209_933` | `PASS_ZERO_PII` | `DRY_RUN_PASS` | 4 | 3 | `INVALID_NUMERIC_OR_CATEGORY` |

## Live PostgreSQL `staging.dq_quarantine` Breakdown (`Q-KPI-08-A`)

| Dataset | Target Table | Rule ID | Severity | Resolution Status | Rows |
|---|---|---|---|---|---|
| `PM01` | `ape_service.equipment_master` | `DATE_CHRONOLOGY_ERROR` | `ERROR` | `OPEN` | `4` |
| `PM06` | `ape_service.service_tickets` | `INVALID_NUMERIC_OR_CATEGORY` | `ERROR` | `OPEN` | `3` |
| `PM01` | `ape_service.equipment_master` | `CF08_CASE_FOLDED_PK_COLLISION` | `ERROR` | `OPEN` | `2` |
| `PM01` | `ape_service.equipment_master` | `FK_ORPHAN` | `ERROR` | `OPEN` | `2` |
| `PM01` | `ape_service.equipment_master` | `INVALID_NUMERIC_OR_CATEGORY` | `ERROR` | `OPEN` | `2` |
| `PM05` | `ape_service.amc_contracts` | `INVALID_NUMERIC_OR_CATEGORY` | `ERROR` | `OPEN` | `2` |
| `PM06` | `ape_service.service_tickets` | `CF08_CASE_FOLDED_PK_COLLISION` | `ERROR` | `OPEN` | `2` |
| `PM06` | `ape_service.service_tickets` | `DATE_CHRONOLOGY_ERROR` | `ERROR` | `OPEN` | `2` |
| `PM06` | `ape_service.service_tickets` | `FK_ORPHAN` | `ERROR` | `OPEN` | `2` |
| `PM06` | `ape_service.service_tickets` | `ORPHAN_UNIT_ID_FK` | `ERROR` | `OPEN` | `2` |
| `PM01` | `ape_service.equipment_master` | `ANON-01` | `PII_BLOCK` | `OPEN` | `1` |
| `PM01` | `ape_service.equipment_master` | `ANON-05` | `PII_BLOCK` | `OPEN` | `1` |
| `PM05` | `ape_service.amc_contracts` | `DATE_CHRONOLOGY_ERROR` | `ERROR` | `OPEN` | `1` |
| `PM05` | `ape_service.amc_contracts` | `FK_ORPHAN` | `ERROR` | `OPEN` | `1` |
| `PM05` | `ape_service.amc_contracts` | `ORPHAN_UNIT_ID_FK` | `ERROR` | `OPEN` | `1` |
| `PM06` | `ape_service.service_tickets` | `ANON-04` | `PII_BLOCK` | `OPEN` | `1` |
| `PM06` | `ape_service.service_tickets` | `MISSING_MANDATORY_FIELD` | `ERROR` | `OPEN` | `1` |
| `PM06` | `ape_service.service_tickets` | `MISSING_PRIMARY_KEY` | `ERROR` | `OPEN` | `1` |
| `PM06` | `ape_service.service_tickets` | `SELF_PARENT_TICKET` | `ERROR` | `OPEN` | `1` |
