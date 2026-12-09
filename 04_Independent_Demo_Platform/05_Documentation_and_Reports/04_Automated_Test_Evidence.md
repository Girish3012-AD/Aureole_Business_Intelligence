# AureoleBI Independent Demo Collection — Automated Test Evidence

- **Execution Timestamp (Deterministic Baseline):** `2026-12-09T00:00:00Z`
- **Overall Collection Verifier Result:** `PASS`

## 1. Integrity & Volume Assertions

| Assertion | Result |
|---|---|
| `PM01_40_customers` | `PASS` |
| `PM01_120_equipment_accepted_0_quarantined` | `PASS` |
| `PM01_4_equipment_families` | `PASS` |
| `PM04_6_policies_12_18_24m` | `PASS` |
| `PM05_64_amc_accepted_0_quarantined` | `PASS` |
| `PM05_all_4_statuses_and_2_overlaps` | `PASS` |
| `PM06_180_tickets_accepted_0_quarantined` | `PASS` |
| `PM06_all_4_ticket_types` | `PASS` |
| `PM11_210_assignments_15_engineers` | `PASS` |
| `PM12_95_usage_18_skus` | `PASS` |

## 2. Authorization-Mode Isolation Assertions

| Check | Outcome |
|---|---|
| `STAGE3B_AUTHORIZED_rejects_demo_root_and_demo_PM01` | `PASS` |
| `SYNTHETIC_FIXTURE_ONLY_rejects_demo_PM01` | `PASS` |
| `STAGE3B_AUTHORIZED_rejects_demo_PM11` | `PASS` |
| `STAGE3B_AUTHORIZED_rejects_demo_PM12` | `PASS` |
| `SCR_AUTHORIZATION_ENABLED_remains_False` | `PASS` |

## 3. Adversarial Defect Verification Matrix

| Defect ID | Dataset | Layer | Expected Outcome | Observed Outcome | Result |
|---|---|---|---|---|---|
| `DEMO-DEF-001` | `PM01` | `COLLECTION_SCHEMA_VALIDATOR` | QUARANTINED_DUPLICATE_KEY (2 rows) | quarantined=2, codes=['CF08_CASE_FOLDED_PK_COLLISION'] | `PASS` |
| `DEMO-DEF-002` | `PM06` | `COLLECTION_SCHEMA_VALIDATOR` | QUARANTINED_DUPLICATE_KEY (2 duplicate rows, 1 accepted) | quarantined=2, codes=['CF08_CASE_FOLDED_PK_COLLISION'] | `PASS` |
| `DEMO-DEF-003` | `PM01` | `COLLECTION_SCHEMA_VALIDATOR` | QUARANTINED_FK_ORPHAN (2 rows) | quarantined=2, codes=['FK_ORPHAN'] | `PASS` |
| `DEMO-DEF-004` | `PM05` | `COLLECTION_SCHEMA_VALIDATOR` | QUARANTINED_FK_ORPHAN (2 rows) | quarantined=2, codes=['FK_ORPHAN'] | `PASS` |
| `DEMO-DEF-005` | `PM06` | `COLLECTION_SCHEMA_VALIDATOR` | QUARANTINED_FK_ORPHAN (4 rows) | quarantined=4, codes=['FK_ORPHAN'] | `PASS` |
| `DEMO-DEF-006A` | `PM11` | `COLLECTION_SCHEMA_VALIDATOR` | QUARANTINED_FK_ORPHAN (2 rows) | quarantined=2, codes=['FK_ORPHAN'] | `PASS` |
| `DEMO-DEF-006B` | `PM12` | `COLLECTION_SCHEMA_VALIDATOR` | QUARANTINED_FK_ORPHAN (2 rows) | quarantined=2, codes=['FK_ORPHAN'] | `PASS` |
| `DEMO-DEF-007A` | `PM01` | `COLLECTION_SCHEMA_VALIDATOR` | QUARANTINED_MISSING_MANDATORY (4 rows) | quarantined=4, codes=['MISSING_MANDATORY_FIELD'] | `PASS` |
| `DEMO-DEF-007B` | `PM06` | `COLLECTION_SCHEMA_VALIDATOR` | QUARANTINED_MISSING_MANDATORY (3 rows) | quarantined=3, codes=['FK_ORPHAN', 'MISSING_MANDATORY_FIELD'] | `PASS` |
| `DEMO-DEF-008A` | `PM01` | `COLLECTION_SCHEMA_VALIDATOR` | QUARANTINED_DATE_CHECK (4 rows) | quarantined=4, codes=['DATE_CHRONOLOGY_ERROR'] | `PASS` |
| `DEMO-DEF-008B` | `PM05` | `COLLECTION_SCHEMA_VALIDATOR` | QUARANTINED_DATE_CHECK (1 row) | quarantined=1, codes=['DATE_CHRONOLOGY_ERROR'] | `PASS` |
| `DEMO-DEF-008C` | `PM06` | `COLLECTION_SCHEMA_VALIDATOR` | QUARANTINED_DATE_CHECK (2 rows) | quarantined=2, codes=['DATE_CHRONOLOGY_ERROR'] | `PASS` |
| `DEMO-DEF-008D` | `PM11` | `COLLECTION_SCHEMA_VALIDATOR` | QUARANTINED_DATE_CHECK (2 rows) | quarantined=2, codes=['DATE_CHRONOLOGY_ERROR'] | `PASS` |
| `DEMO-DEF-009A` | `PM01` | `COLLECTION_SCHEMA_VALIDATOR` | QUARANTINED_NUMERIC_AND_CATEGORY (2 quarantined, 1 unmapped category) | quarantined=2, warnings=1 | `PASS` |
| `DEMO-DEF-009B` | `PM05` | `COLLECTION_SCHEMA_VALIDATOR` | QUARANTINED_NUMERIC_AND_CATEGORY (2 quarantined, 1 unmapped category) | quarantined=2, warnings=1 | `PASS` |
| `DEMO-DEF-009C` | `PM06` | `COLLECTION_SCHEMA_VALIDATOR` | QUARANTINED_NUMERIC_AND_CATEGORY (3 quarantined, 1 unmapped category) | quarantined=3, warnings=2 | `PASS` |
| `DEMO-DEF-009D` | `PM12` | `COLLECTION_SCHEMA_VALIDATOR` | QUARANTINED_NUMERIC_AND_CATEGORY (2 rows) | quarantined=2, warnings=0 | `PASS` |
| `DEMO-DEF-010` | `PM05` | `COLLECTION_SCHEMA_VALIDATOR` | WARNING_AMC_OVERLAP_DETECTED (1 unit overlap) | OVERLAP_UNITS=1 | `PASS` |
| `DEMO-DEF-011` | `PM06` | `GATEKEEPER_PII` | FAIL_PII_REJECTED | FAIL_PII_REJECTED | `PASS` |
| `DEMO-DEF-012` | `PM01` | `GATEKEEPER_PII` | FAIL_PII_REJECTED | FAIL_PII_REJECTED | `PASS` |
| `DEMO-DEF-013` | `PM01` | `GATEKEEPER_RECEIPT` | REJECTED_CONTRACT_OR_RECEIPT | REJECTED_CONTRACT_OR_RECEIPT | `PASS` |
| `DEMO-DEF-014` | `PM01` | `GATEKEEPER_RECEIPT` | REJECTED_CONTRACT_OR_RECEIPT | REJECTED_CONTRACT_OR_RECEIPT | `PASS` |
