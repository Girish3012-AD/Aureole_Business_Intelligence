# AureoleBI Independent Demo Data Collection Execution Report

- **Classification:** `SYNTHETIC_INDEPENDENT_DEMO` (`synthetic_label = SYNTHETIC`)
- **Governance Mode:** `INDEPENDENT_DEMO`
- **Real Company Data Used:** `False` (`MC-01`–`MC-06`: `PENDING`)
- **Optional Dataset Isolation (`PM11` / `PM12`):** `DISABLED_PM11_PM12_DEMO_ISOLATED`
- **Seed / Schema Version / Timestamp:** `20261209` / `ape_service_v2.0_demo_collection_v1.0` / `2026-12-09T00:00:00Z`

## 1. Generated Synthetic Source Datasets

| Dataset | Name | Tier | Record Counts | Formats | Status |
|---|---|---|---|---|---|
| `PM01` | Equipment Master & Customers Reference | Core Track 1 Demo | equipment_master=120, customers_reference=40, equipment_families=4, null_install_date_rows=17 | CSV, XLSX | `READY_SYNTHETIC` |
| `PM04` | Fictional Warranty Policies (12/18/24 Months) | Core Track 1 Demo | policy_documents=6, extracted_policy_records=6, month_variations=[12, 18, 24] | TXT, PDF, CSV, XLSX | `READY_SYNTHETIC` |
| `PM05` | AMC Contracts Register | Core Track 1 Demo | amc_contracts=64, active_or_renewed=40, upcoming_pending=10, expired=10, cancelled=4, intentional_overlap_units=2 | CSV, XLSX | `READY_SYNTHETIC` |
| `PM06` | Service Tickets & Breakdown Log | Core Track 1 Demo | service_tickets=180, breakdown=45, preventive_maintenance=45, warranty=45, installation_commissioning=45, open_tickets=12 | CSV, XLSX | `READY_SYNTHETIC` |
| `PM11` | Engineer Assignments & Visits (Optional Demo-Isolated) | Optional Tier 2 (Demo Only) | service_assignments=210, engineer_reference=15 | CSV, XLSX | `READY_SYNTHETIC_DEMO_ISOLATED` |
| `PM12` | Spare Parts Consumption & Master (Optional Demo-Isolated) | Optional Tier 2 (Demo Only) | spare_parts_usage=95, spare_parts_master=18 | CSV, XLSX | `READY_SYNTHETIC_DEMO_ISOLATED` |

## 2. Gatekeeper & Integrity Execution Summary

- **SHA-256 Manifest Checksums Verified:** `70 / 70`
- **Clean Bundles Cleared (`INDEPENDENT_DEMO`):** `18 / 18 PASS_ZERO_PII`
- **Authorization-Mode Isolation Checks:** `5 / 5 PASS`
- **Dataset Volume & Referential Integrity Checks:** `10 / 10 PASS`
- **Adversarial Defect Accuracy Checks:** `22 / 22 PASS`

## 3. Clean Bundle Gatekeeper Matrix

| Dataset | Batch ID | Format | Mode | Exit Code | Outcome |
|---|---|---|---|---|---|
| `PM04` | `BATCH_20261209_101` | `TXT` | `INDEPENDENT_DEMO` | `0` | `PASS_ZERO_PII` |
| `PM04` | `BATCH_20261209_102` | `PDF` | `INDEPENDENT_DEMO` | `0` | `PASS_ZERO_PII` |
| `PM04` | `BATCH_20261209_103` | `TXT` | `INDEPENDENT_DEMO` | `0` | `PASS_ZERO_PII` |
| `PM04` | `BATCH_20261209_104` | `PDF` | `INDEPENDENT_DEMO` | `0` | `PASS_ZERO_PII` |
| `PM04` | `BATCH_20261209_105` | `TXT` | `INDEPENDENT_DEMO` | `0` | `PASS_ZERO_PII` |
| `PM04` | `BATCH_20261209_106` | `PDF` | `INDEPENDENT_DEMO` | `0` | `PASS_ZERO_PII` |
| `PM04` | `BATCH_20261209_107` | `CSV` | `INDEPENDENT_DEMO` | `0` | `PASS_ZERO_PII` |
| `PM04` | `BATCH_20261209_108` | `XLSX` | `INDEPENDENT_DEMO` | `0` | `PASS_ZERO_PII` |
| `PM01` | `BATCH_20261209_001` | `CSV` | `INDEPENDENT_DEMO` | `0` | `PASS_ZERO_PII` |
| `PM01` | `BATCH_20261209_002` | `XLSX` | `INDEPENDENT_DEMO` | `0` | `PASS_ZERO_PII` |
| `PM05` | `BATCH_20261209_003` | `CSV` | `INDEPENDENT_DEMO` | `0` | `PASS_ZERO_PII` |
| `PM05` | `BATCH_20261209_004` | `XLSX` | `INDEPENDENT_DEMO` | `0` | `PASS_ZERO_PII` |
| `PM06` | `BATCH_20261209_005` | `CSV` | `INDEPENDENT_DEMO` | `0` | `PASS_ZERO_PII` |
| `PM06` | `BATCH_20261209_006` | `XLSX` | `INDEPENDENT_DEMO` | `0` | `PASS_ZERO_PII` |
| `PM11` | `BATCH_20261209_007` | `CSV` | `INDEPENDENT_DEMO` | `0` | `PASS_ZERO_PII` |
| `PM11` | `BATCH_20261209_008` | `XLSX` | `INDEPENDENT_DEMO` | `0` | `PASS_ZERO_PII` |
| `PM12` | `BATCH_20261209_009` | `CSV` | `INDEPENDENT_DEMO` | `0` | `PASS_ZERO_PII` |
| `PM12` | `BATCH_20261209_010` | `XLSX` | `INDEPENDENT_DEMO` | `0` | `PASS_ZERO_PII` |
