# [SYNTHETIC DRY-RUN] Stage 3B — Data Profiling Report

**Classification:** `WORKSTREAM A — SYNTHETIC STAGE 3B DRY RUN`
**Governance Guardrail:** Synthetic test data only (`0` real APE files received; `MC-01`–`MC-06` `PENDING`; Stage 3B remains `BLOCKED`).

## 1. Source File Inventory & Anonymisation Check

| Dataset ID | Canonical Filename | Source System Tag | Row Count | Column Count | PII Check (`CP-02`) | SHA-256 Prefix |
|---|---|---|---|---|---|---|
| `PM04` | `02_Valid_Datasets/PM04_BATCH_20261205_201_6b0fcd65.txt` | `SYNTH_DRYRUN` | documentary/row | N/A | `PASS_ZERO_PII` | `6b0fcd65b00d` |
| `PM04` | `02_Valid_Datasets/PM04_BATCH_20261205_202_3367d607.txt` | `SYNTH_DRYRUN` | documentary/row | N/A | `PASS_ZERO_PII` | `3367d6074082` |
| `PM04` | `02_Valid_Datasets/PM04_BATCH_20261205_203_3212115a.txt` | `SYNTH_DRYRUN` | documentary/row | N/A | `PASS_ZERO_PII` | `3212115a8f81` |
| `PM04` | `02_Valid_Datasets/PM04_BATCH_20261205_204_98c69d44.txt` | `SYNTH_DRYRUN` | documentary/row | N/A | `PASS_ZERO_PII` | `98c69d442cdd` |
| `PM01` | `02_Valid_Datasets/PM01_BATCH_20261205_101_14aa599c.csv` | `SYNTH_SIM` | `120` | `20` | `PASS_ZERO_PII` | `14aa599cb210` |
| `PM01` | `02_Valid_Datasets/PM01_BATCH_20261205_102_ff282097.xlsx` | `SYNTH_SIM` | `120` | `20` | `PASS_ZERO_PII` | `ff28209753b9` |
| `PM05` | `02_Valid_Datasets/PM05_BATCH_20261205_103_b3076523.csv` | `SYNTH_SIM` | `64` | `10` | `PASS_ZERO_PII` | `b30765230556` |
| `PM05` | `02_Valid_Datasets/PM05_BATCH_20261205_104_3dcabf7a.xlsx` | `SYNTH_SIM` | `64` | `10` | `PASS_ZERO_PII` | `3dcabf7a24ce` |
| `PM06` | `02_Valid_Datasets/PM06_BATCH_20261205_105_b3e633fe.csv` | `SYNTH_SIM` | `180` | `21` | `PASS_ZERO_PII` | `b3e633fe5fa9` |
| `PM06` | `02_Valid_Datasets/PM06_BATCH_20261205_106_dec46fda.xlsx` | `SYNTH_SIM` | `180` | `21` | `PASS_ZERO_PII` | `dec46fda8625` |

## 2. Schema & Column-Level Profile (`PM01`, `PM05`, `PM06`)

| Dataset | Column | Null Count | Null % | Distinct Count |
|---|---|---|---|---|
| `PM01` | `unit_id` | `0` | `0.0%` | `120` |
| `PM01` | `model_type` | `0` | `0.0%` | `6` |
| `PM01` | `product_family` | `0` | `0.0%` | `4` |
| `PM01` | `chamber_capacity_liters` | `0` | `0.0%` | `14` |
| `PM01` | `control_type` | `0` | `0.0%` | `4` |
| `PM01` | `customer_id` | `0` | `0.0%` | `40` |
| `PM01` | `client_segment` | `0` | `0.0%` | `5` |
| `PM01` | `region` | `0` | `0.0%` | `5` |
| `PM01` | `state_or_country` | `0` | `0.0%` | `7` |
| `PM01` | `is_key_account` | `0` | `0.0%` | `2` |
| `PM01` | `active_flag` | `0` | `0.0%` | `1` |
| `PM01` | `warranty_policy_id` | `0` | `0.0%` | `6` |
| `PM01` | `manufacturing_year` | `0` | `0.0%` | `3` |
| `PM01` | `dispatch_date` | `0` | `0.0%` | `120` |
| `PM01` | `install_date` | `20` | `16.67%` | `99` |
| `PM01` | `sat_date` | `20` | `16.67%` | `98` |
| `PM01` | `warranty_start_date` | `0` | `0.0%` | `117` |
| `PM01` | `warranty_end_date` | `0` | `0.0%` | `114` |
| `PM01` | `lifecycle_status` | `0` | `0.0%` | `3` |
| `PM01` | `target_entity` | `0` | `0.0%` | `1` |
| `PM05` | `amc_contract_id` | `0` | `0.0%` | `64` |
| `PM05` | `unit_id` | `0` | `0.0%` | `62` |
| `PM05` | `customer_id` | `0` | `0.0%` | `40` |
| `PM05` | `contract_type` | `0` | `0.0%` | `3` |
| `PM05` | `start_date` | `0` | `0.0%` | `40` |
| `PM05` | `end_date` | `0` | `0.0%` | `40` |
| `PM05` | `annual_fee_inr` | `0` | `0.0%` | `64` |
| `PM05` | `entitled_pm_visits` | `0` | `0.0%` | `2` |
| `PM05` | `renewal_status` | `0` | `0.0%` | `5` |
| `PM05` | `target_entity` | `0` | `0.0%` | `1` |
| `PM06` | `ticket_id` | `0` | `0.0%` | `180` |
| `PM06` | `unit_id` | `0` | `0.0%` | `120` |
| `PM06` | `amc_contract_id` | `96` | `53.33%` | `42` |
| `PM06` | `parent_ticket_id` | `170` | `94.44%` | `10` |
| `PM06` | `reported_at` | `0` | `0.0%` | `180` |
| `PM06` | `first_response_at` | `0` | `0.0%` | `180` |
| `PM06` | `resolved_at` | `12` | `6.67%` | `166` |
| `PM06` | `ticket_type` | `0` | `0.0%` | `5` |
| `PM06` | `failure_mode` | `0` | `0.0%` | `8` |
| `PM06` | `severity` | `0` | `0.0%` | `4` |
| `PM06` | `ticket_status` | `0` | `0.0%` | `2` |
| `PM06` | `is_warranty_claim` | `0` | `0.0%` | `2` |
| `PM06` | `downtime_hours` | `12` | `6.67%` | `167` |
| `PM06` | `first_time_fix_flag` | `0` | `0.0%` | `2` |
| `PM06` | `repeat_visit_flag` | `0` | `0.0%` | `2` |
| `PM06` | `travel_cost_inr` | `0` | `0.0%` | `180` |
| `PM06` | `labour_cost_inr` | `0` | `0.0%` | `180` |
| `PM06` | `parts_cost_inr` | `0` | `0.0%` | `105` |
| `PM06` | `engineer_id` | `0` | `0.0%` | `12` |
| `PM06` | `resolution_summary` | `0` | `0.0%` | `169` |
| `PM06` | `target_entity` | `0` | `0.0%` | `1` |

## 3. Cross-Dataset Linkage & Grain Check

- **Unique `unit_id` count in valid `PM01`:** `120` (duplicates found in valid baseline: `0`; `20` rows with `NULL install_date` preserved per `DEC-009`)
- **Service tickets in valid `PM06` matching `PM01` `unit_id`:** `180/180 (100.0%)` (with dedicated orphan `unit_id` defects tested separately in `DEF-009`)
- **AMC contracts in valid `PM05` matching `PM01` `unit_id`:** `64/64 (100.0%)`
- **Documentary `PM04` files parsed:** `18` (`10` `.txt` + `8` `.pdf` FlateDecode)

## 4. Category & Vocabulary Discovery (`ISS-3A-02` Validation)

- **Observed `client_segment`:** `['Biotech', 'Chemical', 'Hospital', 'Pharma', 'Research']`
- **Observed `ticket_type`:** `['Breakdown', 'Calibration', 'Installation', 'Preventive_Maintenance', 'Warranty']`
- **Observed `failure_mode`:** `['Gasket', 'Heater', 'Mechanical', 'PLC', 'Sensor', 'UNCLASSIFIED', 'Vacuum_Pump', 'Valve']`
- **Observed `contract_type` & `renewal_status`:** `['Calibration_Only', 'Comprehensive', 'Non-Comprehensive']` / `['Active', 'Cancelled', 'Expired', 'Pending', 'Renewed']`
- **Observed `control_type` & `lifecycle_status`:** `['Microprocessor', 'PLC_HMI', 'Relay_Logic', 'Unknown']` / `['Active', 'Decommissioned', 'Under_Warranty']`
