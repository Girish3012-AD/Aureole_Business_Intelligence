# Aureole Process Equipment (APE) — Data Governance & Anonymisation Checklist

- **Document Status:** `ACTIVE GOVERNANCE GATE — REQUIRED BEFORE STAGE 3B DATA RECEIPT`
- **Governance Basis:** `CP-01` to `CP-04` ([Data_Access_and_Authorisation_Register.xlsx](file:///D:/AureoleBI/docs/stage2/Data_Access_and_Authorisation_Register.xlsx)) | `ANON-01` to `ANON-05` ([Initial_Data_Request_Checklist.xlsx](file:///D:/AureoleBI/02_Data_Readiness/Initial_Data_Request_Checklist.xlsx))
- **Date:** `2026-12-02`

---

## 1. Core Confidentiality Principles (`CP-01` to `CP-04`) Checklist

| Principle ID | Principle Name | Mandatory Control Check | Verification Method | Status |
|---|---|---|---|---|
| **`CP-01`** | **Explicit Written Authorisation** | No company export extracted, viewed, or ingested without signed `MC-06` Data Owner approval; `PUBLIC` has `0` privileges in PostgreSQL. | Verify signed `MC-06` release + `information_schema.role_table_grants` (`grantee='PUBLIC'` = 0 rows). | **`BLOCKED (Awaiting MC-06)`** |
| **`CP-02`** | **Mandatory Anonymisation** | Zero legal customer names, contacts, emails, phone numbers, GST/PAN, street addresses, or employee names/bank codes leave APE source systems unmasked. | Pre-staging regex scan + PostgreSQL DDL `chk_customer_id_format` (`^CUST_`) & `chk_engineer_id_format` (`^ENG_`). | **`TECHNICAL CHECKS PASS / EXPORT PENDING`** |
| **`CP-03`** | **Minimum Necessary Data** | Limit Stage 3B pilot scope strictly to `PM01`, `PM06`, `PM05`, `PM04` (plus optional `PM11`/`PM12` if separate); exclude unrelated payroll, vendor bank, or client rebate sheets. | Column diff against `TEMPLATE_Source_to_Target_Mapping.xlsx` during Stage 3B profiling. | **`ENFORCED IN SPECS`** |
| **`CP-04`** | **Strict Entity Isolation** | Restrict Stage 3B extraction solely to **Aureole Process Equipment Pvt. Ltd. (`APE`)**. Exclude `APT`, `MAH`, `Auraazion`, `Adyukta Foods`, `Mackea Protech`, and `Horus International`. | Dedicated `ape_service` schema + `ANON-05` pre-export entity filter check (`MC-01`). | **`ENFORCED IN DDL`** |

---

## 2. Pre-Export & Pre-Ingestion Anonymisation Protocol (`ANON-01`–`ANON-05`)

Before ANY Stage 3B file enters `data/raw/` or PostgreSQL staging:

- [ ] **`ANON-01` Customer Pseudonymisation:** Replace every customer trading/legal name offline with deterministic surrogate `CUST_0001`, `CUST_0002`, ... consistent across `PM01` (Equipment Master) and `PM05` (AMC Register).
- [ ] **`ANON-02` Customer Contact & Location Scrub:** Remove street addresses, PIN codes, phone numbers, email addresses, GSTINs, and contact person names; keep coarse `region` and `state_or_country` only (`chk_cust_geo_nonblank`).
- [ ] **`ANON-03` Engineer Pseudonymisation:** Replace every technician/engineer name and payroll/employee code offline with deterministic surrogate `ENG_001`, `ENG_002`, ... across `PM06` / `PM11`.
- [ ] **`ANON-04` Free-Text PII Scrubber:** Scan `resolution_summary`, fault descriptions, and `PM04` sample warranty clauses for embedded 10-digit mobile numbers, `@` email strings, or client/person names prior to landing.
- [ ] **`ANON-05` Entity Boundary Check:** Confirm extract originates strictly from APE ledgers/registers (no sibling/unconfirmed entities).
- [ ] **Mapping-Key Custody:** Original `customer_name <-> CUST_xxxx` and `engineer_name <-> ENG_xxx` cross-walk files MUST remain exclusively in the Data Owner's secure internal folder and **MUST NEVER** enter Git, BI models, or staging folders.

---

## 3. PostgreSQL Least-Privilege Role Hardening Checklist (Pre-Production Gate)

Stage 3A PostgreSQL `16.14` validation executed cleanly using isolated container admin `aureole_ape_admin` in dev database `aureole_ape_dev`. Before Stage 3B multi-user access or any production deployment:

- [ ] **DDL Admin Role (`ape_ddl_owner`):** Owns `ape_service` schema and executes version-controlled DDL / `SCR` migrations only.
- [ ] **ETL Writer Role (`ape_etl_writer`):** Granted `USAGE` on `ape_service` + `SELECT, INSERT, UPDATE` only (no `DROP`/`TRUNCATE`/`ALTER` DDL rights) for Stage 3B/4 curated ingestion (`SELECT` on sequences for `BIGSERIAL` tables `service_assignments`, `spare_parts_usage`).
- [ ] **BI Read-Only Role (`ape_bi_reader`):** Granted `USAGE` on `ape_service` + `SELECT` solely on approved reporting views (`v_equipment_amc_status`, `v_ticket_cost_summary`) and non-PII dimension/reference tables (`equipment_master`, `customer_reference`, `ref_*`); zero write privileges.
- [ ] **Credential & Git Hygiene (`DEC-016` / Part 7):** Passwords stored only via secret manager / `.env` (git-ignored); zero real DB credentials, raw extracts (`data/raw/`), or runtime `.sqlite`/dump artifacts ever committed to Git.
