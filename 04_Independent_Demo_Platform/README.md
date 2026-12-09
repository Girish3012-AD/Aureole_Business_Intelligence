# AureoleBI Independent Demo Data Collection Environment (`04_Independent_Demo_Platform`)

- **Classification:** `SYNTHETIC_INDEPENDENT_DEMO` (`synthetic_label = SYNTHETIC`)
- **Governance Mode:** `INDEPENDENT_DEMO` (isolated from `SYNTHETIC_FIXTURE_ONLY` and `STAGE3B_AUTHORIZED`)
- **Authoritative Real-Company Posture:** `MC-01`–`MC-06` remain `PENDING MANAGEMENT RESPONSE`; `0` real APE files received; `SCR_AUTHORIZATION_ENABLED = False`; Stage 3B real-data ingestion remains `BLOCKED`.

## Directory Layout

- `01_Synthetic_Source_Datasets/` — Deterministic Track 1 synthetic source files (`PM01`, `PM04`, `PM05`, `PM06`) plus demo-isolated optional datasets (`PM11`, `PM12`), all labeled `SYNTHETIC`.
- `02_Adversarial_Datasets/` — Deterministic adversarial test files covering duplicate IDs, case-folded duplicates, orphan FKs, missing mandatory fields, invalid/inverted dates, invalid costs/categories, overlapping AMCs, PII leakage, non-APE entities, non-synthetic payload rejection, and manifest tampering, indexed in `Adversarial_Defect_Register.csv` / `.json`.
- `03_Manifests/` — Per-bundle Gatekeeper manifests, `SHA256_Manifest.csv` / `.json`, `Collection_Summary.json`, and `Verification_Results.json`.
- `04_Demo_Registry/` — Dedicated `independent_demo_registry.json` (`real_company_data_permitted: false`, `real_mc01_to_mc06_status: "PENDING"`).
- `05_Documentation_and_Reports/` — Synthetic Dataset Dictionary, Independent Demo Business Rules Register, Data Collection Execution Report, and Automated Test Evidence.
- `scripts/` — `generate_demo_collection.py` and `verify_demo_collection.py`.
- `tests/` — `test_independent_demo_collection.py` (`pytest` verification suite).

## Commands

```bash
python 04_Independent_Demo_Platform/scripts/generate_demo_collection.py
python 04_Independent_Demo_Platform/scripts/verify_demo_collection.py
python -m pytest 04_Independent_Demo_Platform/tests/test_independent_demo_collection.py -v
```
