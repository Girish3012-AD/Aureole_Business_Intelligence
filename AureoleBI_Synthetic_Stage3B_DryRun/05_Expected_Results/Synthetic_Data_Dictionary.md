# Workstream A — Synthetic Dry-Run Data Dictionary & Dataset Inventory

**Classification:** `WORKSTREAM A — SYNTHETIC STAGE 3B DRY RUN`  
**Seed:** `20261205` (deterministic `random.Random(20261205)`)  
**Naming & Identifier Policy:**
- Every generated source filename contains **`SYNTHETIC`** alongside Slice 3 / Slice 2 canonical naming or manifest linkage (clean tabular bundles tested via staging validator & Slice 3 byte scanner, plus strict `PMxx_BATCH_YYYYMMDD_NNN_<sha8>.<ext>` copies for manifest & DB batch-log validation).
- **Artificial Surrogate Keys:** `CUST_0001`–`CUST_0040`, `ENG_0001`–`ENG_0012`, `EQ_SYN_0001`–`EQ_SYN_0120`, `TKT_SYN_0001`–`TKT_SYN_0180`, `AMC_SYN_0001`–`AMC_SYN_0064`, `WPOL_SYN_01`–`WPOL_SYN_18`.
- **Documentary `PM04` Banner Policy:** All `PM04` mock documents prominently carry `SYNTHETIC TEST DOCUMENT — NOT AN ACTUAL APE RECORD` and contain **zero** fake signatures, real employee names, personal emails, or company seals.
- **Adversarial PII Policy:** All adversarial PII values use obviously fake non-identifying test patterns (`synthetic.user@example.invalid`, `+91-9000000001`, `ABCDE1234F`, `27ABCDE1234F1Z5`, `2345 6789 0123`, `HDFC0001234`, `422011`).

---

## 1. Authoritative Target Volumes (`Stage3B_Synthetic_Config.json`)

| Source ID | Source Title | Valid Volume Target | Physical Format(s) | Target PG Table(s) |
|---|---|---|---|---|
| `PM01` | Equipment Master / Installed Base Register | `120` equipment rows (`40` unique `CUST_*`, `20` units intentionally `install_date = NULL` per `DEC-009`) | `.csv` + `.xlsx` | `customer_reference`, `equipment_master` |
| `PM04` | Documentary Warranty Terms & Policy | `18` mock documentary files/clauses (`10` `.txt` + `8` `.pdf` FlateDecode) + extracted JSON/CSV | `.txt`, `.pdf`, extracted `.csv`/`.json` | `warranty_reference` |
| `PM05` | AMC Contract Register | `64` AMC contracts (`40` Active, `8` Upcoming, `8` Expired, `4` Cancelled, `4` intentional overlap pairs on `EQ_SYN_0001` & `EQ_SYN_0002` testing `VR-AMC-04`!) | `.csv` + `.xlsx` | `amc_contracts` (verified via `v_equipment_amc_status`) |
| `PM06` | Service Tickets & Breakdown Log | `180` tickets (`10` child tickets linking valid `parent_ticket_id`, `6` tickets >720h downtime? Wait: keep clean valid `0..240h`, test `>720h` warning & all defects in adversarial/DQ pack cleanly!) | `.csv` + `.xlsx` | `service_tickets` (verified via `v_ticket_cost_summary`) |

*(Wait — note for clean reconciliation accuracy: keeping `02_Valid_Datasets/` 100% clean (`0` defects, `0` unmapped enums, `100%` mass balance accepted) while optionally testing `VR-AMC-04` overlap warning in a dedicated DQ/overlap batch or clean active overlap scenario lets us measure BOTH `0`-error valid baseline AND business alert triggers cleanly! Let's include `2` deliberate overlapping active contracts in a labeled overlap scenario or directly inside `PM05` since `VR-AMC-04` is a SQL view alert (`has_overlapping_active_contracts = TRUE`) rather than a DDL rejection! That way `PM05` loads `64/64` rows cleanly into `amc_contracts` AND `v_equipment_amc_status` proves `VR-AMC-04` works on valid SQL data!)*

---

## 2. Controlled Valid vs Adversarial Package Layout

- `01_Source_Files/{PM01,PM04,PM05,PM06}/`: Raw generated synthetic extracts (named with `SYNTHETIC` and clean manifest pairs).
- `02_Valid_Datasets/`: Verified canonical valid bundles (`PM01_SYNTHETIC_VALID.csv`/`.xlsx`, `PM05_SYNTHETIC_VALID.csv`/`.xlsx`, `PM06_SYNTHETIC_VALID.csv`/`.xlsx`, `PM04` `18` documentary files + `PM04_SYNTHETIC_WARRANTY_EXTRACTED.csv`, plus canonical `PMxx_BATCH_20261205_NNN_<sha8>.<ext>` copies & manifest JSONs).
- `03_Adversarial_Datasets/`: Deterministic per-defect and batch-level negative bundles (`DEF-001`..`DEF-034`) exercising every schema, workflow, encoding, OOXML, PDF, PII, entity, and scope control.
- `04_Defect_Register/`: `Defect_Register.csv` + `Defect_Register.md` recording expected vs actual outcomes for every injected defect.
- `05_Expected_Results/`: Matrices, dictionary, config, dataset inventory, expected mass balance & reconciliation ledger.
- `06_Execution_Logs/`: Step-by-step 14-step workflow log, Slice 3 CLI/scanner JSON outputs, PostgreSQL `psql`/`psycopg2` logs, and Docker isolation logs.
- `07_Reports/`: Source discovery, synthetic profiling (`TEMPLATE_Data_Profiling_Report`), DQ (`TEMPLATE_Data_Quality_Report`), PG validation (`TEMPLATE_Data_Validation_Results`), and final comprehensive `AureoleBI_Synthetic_Stage3B_DryRun_Report.md` + `.json`.
- `08_Manifests/`: SHA-256 checksums for every file generated across the isolated dry-run package.
