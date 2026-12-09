# Stage 3B Documentary Source Checklist — `PM04` (`DS-APE-03`): Warranty Terms & Policy

- **Document Status:** `PREPARATION ONLY — BLOCKED PENDING MC-02, MC-03 & MC-06`
- **Source Nature:** **Documentary / Policy Source** *(NOT a 20–50 row transactional table)*
- **Target Table(s):** `ape_service.warranty_reference` (plus warranty trigger/eligibility rules for `equipment_master` & `service_tickets`)
- **Authoritative Schema Version:** `v2.0` (PostgreSQL `16.14` validated on `aureole_ape_dev`)

---

## 1. Clarification on Source Format (`PM04` vs. Tabular Datasets)

Unlike `PM01`, `PM06`, and `PM05` (which are transactional/master registers expecting 20–50 row anonymised extracts for Stage 3B profiling), **`PM04` is a business-rule and policy specification** extracted from authoritative APE commercial/service documents:

- **Expected Documentary Artifacts (`CF-04` Opt F1):** Standard Equipment Warranty Policy **`PDF` or `.txt`** document (if authored in Word/`.docx`, export to `.pdf` or `.txt` before Stage 3B Gatekeeper submission, as `SUPPORTED_DATASET_FORMATS['PM04'] = {'pdf', 'txt'}`).
- **Pending Format Clarification:** Exact storage/format of APE warranty rules (central manual vs. offer-by-offer contract clauses vs. ERP item-master attribute) is currently **UNKNOWN — PENDING `MC-02` / `MC-03` / Sales Head confirmation**.
- **Privacy Guard (`CP-02` / `ANON-02`):** If standard warranty terms are supplied using an existing customer order/contract as reference, client names, pricing rebates, addresses, and signatures **must be redacted** prior to sharing.

---

## 2. Mandatory Document Extraction Checklist

During Stage 3B documentary review, inspect every approved `PM04` document/clause and record verbatim source evidence for all nine areas below before populating `ape_service.warranty_reference`:

| # | Policy Attribute to Extract | Specific Clarifications Required | Target Column(s) / Rule Impact (`ape_service`) | Observed Value (`To Fill in Stage 3B`) | Source Document, Page/Clause & Evidence (`Pending MC-06`) | Status |
|---|---|---|---|---|---|---|
| **1** | **Warranty Duration** | Standard warranty duration (in months — e.g., `12`, `18`, `24`) and whether any extended multi-year policies exceed `120` months (`BA-08`). Also confirm operating-hour caps (if any). | `warranty_reference.standard_warranty_months` (`CHECK 0..120` -> widen if `>120` exists) | `<Pending document inspection>` | `<Doc title, version, clause #>` | `PENDING` |
| **2** | **Warranty Start-Date Trigger Rules** | Confirm exact contractual trigger date (`BA-03`): **dispatch date** vs. **installation/commissioning date** vs. **SAT date** vs. **"12 months from installation or 18 months from dispatch, whichever is earlier"**. | `equipment_master.warranty_start_date`, `install_date`, `dispatch_date`, `sat_date`; ETL derivation rule if `warranty_start_date` absent in `PM01`. | `<Pending MC-02 & PM04>` | `<Clause reference>` | `PENDING` |
| **3** | **Warranty End-Date Calculation Rules** | Confirm exact expiry calculation (calendar months `- 1 day` vs. `+ N months`), grace-period allowances, and pause/extension rules for delayed commissioning. | `equipment_master.warranty_end_date`; Stage 4/5 warranty claim eligibility check. | `<Pending document inspection>` | `<Clause reference>` | `PENDING` |
| **4** | **Coverage Conditions (Parts / Labour / Travel)** | Verify separately whether **spare parts** (`parts_covered`), **engineer labour** (`labour_covered`), and **travel/TA-DA/lodging** (`travel_covered`) are covered free of charge during standard warranty. | `warranty_reference.parts_covered`, `labour_covered`, `travel_covered` (`BOOLEAN`). | `<Pending document inspection>` | `<Clause reference>` | `PENDING` |
| **5** | **Exclusions & Voiding Conditions** | Extract explicit exclusions: consumables (`consumables_excluded`: gaskets, O-rings, heaters, fuses, lamps), wear parts, utilities (raw water/steam/power quality), improper operation, third-party repairs, and calibration. | `warranty_reference.consumables_excluded`, `exclusions_summary`; `spare_parts_usage.is_warranty_covered`. | `<Pending document inspection>` | `<Clause reference>` | `PENDING` |
| **6** | **Product-Specific & Model Variations** | Confirm whether warranty duration or exclusions differ by product family (`Autoclave`, `PSG`, `ETO`, `Distillation`) or sub-assemblies (e.g., pressure vessel vs. PLC/instrumentation vs. bought-out vacuum pumps/boilers). | `warranty_reference.model_type` (`VARCHAR(60)`), `warranty_policy_id` (`VARCHAR(20)` per `CF-03`) granularity (one row per model/policy variant). | `<Pending document inspection>` | `<Clause reference>` | `PENDING` |
| **7** | **Policy Amendment History** | Check whether standard warranty durations or exclusions changed across historical periods (e.g., 2022 vs. 2024–2026) so legacy `equipment_master` units evaluate under the policy in force at purchase/dispatch time. | `warranty_reference.effective_from`, `effective_to` (`chk_warranty_eff_dates`: `effective_to IS NULL OR effective_to >= effective_from`). | `<Pending historical policy check>` | `<Prior version date / circular>` | `PENDING` |
| **8** | **Document Version, Ownership & Effective Date** | Record official policy document ID, revision number, approval authority, effective date, and `active_flag` (`TRUE` for current policy, `FALSE` for superseded). | `warranty_reference.warranty_policy_id` (`VARCHAR(20)`), `effective_from`, `effective_to`, `active_flag`. | `<Pending MC-06 release>` | `<Document metadata header>` | `PENDING` |
| **9** | **Source Evidence & Exception/Override Rules** | Document who can approve goodwill/warranty exceptions (`is_warranty_claim = TRUE` on out-of-warranty units) and retain a verified trace linking each `warranty_reference` row back to approved documentary evidence. | `service_tickets.is_warranty_claim` reconciliation rule (`Stage 3B/4` DQ flag for out-of-warranty claims). | `<Pending Sales/Service Head>` | `<Approved policy summary sign-off>` | `PENDING` |

---

## 3. Acceptance Criteria for Closing `PM04` in Stage 3B

1. At least one written/approved warranty policy source (`PDF` or `TXT` per `CF-04` Opt F1; `.docx` exported to `PDF`/`TXT` prior to ingestion) is received with `MC-06` authorisation.
2. Every item #1–#9 above has either verified documentary values or an explicitly confirmed `Pending / Not Applicable` note signed off by the APE Sales/Service Owner.
3. Extracted policy rules cleanly populate `ape_service.warranty_reference` (`warranty_policy_id VARCHAR(20)` per `CF-03`) in `aureole_ape_dev` without violating `chk_warranty_months` or `chk_warranty_eff_dates` (or raise a `SCR` if `>120` months exists).
