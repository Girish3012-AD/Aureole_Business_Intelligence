# Aureole Process Equipment (APE) — Data Import & Anonymisation Strategy (`v2.0`)

**Status:** `PROPOSED` (Remediated per `ISS-3A-01`, `ISS-3A-02`, `ISS-3A-04`, `ISS-3A-05`, `ISS-3A-06`; pending `MC-02`, `MC-03`, `MC-06`)  
**Target Schema:** `ape_service` (PostgreSQL 15+)  
**Date:** 2026-12-01  

---

## 1. Three-Layer Import Architecture

1. **Raw Layer (`data/raw/` — Immutable Landing):**
   - Stores authorised, pre-anonymised CSV/XLSX exports received from the designated APE Data Owner (`MC-06`).
   - Stamped with `batch_id`, `source_dataset_id` (`PM01`, `PM06`, etc.), and `extracted_at` metadata.
2. **Staging Layer (`staging` schema in PostgreSQL):**
   - Permissive `TEXT` columns absorb messy dates (`DD/MM/YYYY`, `DD-MM-YYYY`, ISO), Indian currency formatting (`₹`, commas), and free-text failure descriptions.
   - Standardises category text against the 5 `ref_*` tables (mapping unrecognised labels to `'UNCLASSIFIED'` with a DQ audit log entry rather than crashing).
   - Quarantines orphan `service_tickets` lacking a matching `unit_id` into `staging.dq_quarantine` for Stage 3B/4 reconciliation.
3. **Curated Layer (`ape_service` schema in PostgreSQL):**
   - Enforces all `Database_Schema.sql` (`v2.0`) types, PKs, FKs, non-blank/chronological `CHECK`s, and `BEFORE UPDATE` `updated_at` triggers.
   - Exposes `v_equipment_amc_status` and `v_ticket_cost_summary` as the sole BI reporting entry points.

---

## 2. Mandatory Topological Load Order

Because `v2.0` adds 5 reference tables, the load order is:

1. **Reference Lookup Tables (no FKs):** `ref_client_segments`, `ref_ticket_types`, `ref_failure_modes`, `ref_amc_contract_types`, `ref_part_categories`
2. **Independent Masters (no FKs):** `customer_reference`, `warranty_reference`, `engineer_reference`, `spare_parts_master`
3. **Equipment Master:** `equipment_master` (depends on `customer_reference`, `warranty_reference`; `install_date` may be `NULL`)
4. **AMC Contracts:** `amc_contracts` (depends on `equipment_master`, `customer_reference`, `ref_amc_contract_types`)
5. **Service Tickets:** `service_tickets` (depends on `equipment_master`, `amc_contracts`, `ref_ticket_types`, `ref_failure_modes`; insert root tickets with `parent_ticket_id IS NULL` before child repeat-visit tickets)
6. **Ticket Line Items:** `service_assignments` and `spare_parts_usage`

---

## 3. Cost Ingestion & Double-Counting Prevention (`ISS-3A-04`)

- **If `PM06` provides summary costs only:** Load `travel_cost_inr`, `labour_cost_inr`, `parts_cost_inr` into `service_tickets`; leave child expense columns at `0.00` (or unpopulated). `v_ticket_cost_summary` selects header figures automatically.
- **If `PM11` / `PM12` provide line-item expenses:** Load detailed travel/allowance into `service_assignments` and part lines into `spare_parts_usage` (`line_cost_inr` computed automatically). Keep imported header figures in `service_tickets` unmodified for auditability; `v_ticket_cost_summary` automatically prioritises child totals (`> 0`) over header summaries and reports `travel_cost_variance_inr` / `parts_cost_variance_inr`.

---

## 4. Anonymisation Strategy (`CP-02` & `CP-04` Compliance)

| Field / Entity | Anonymisation Method | Governance Verification |
|---|---|---|
| Customer Legal Name | Replace offline with deterministic surrogate `CUST_0001`..`CUST_NNNN` | Enforced in SQL via `^CUST_[A-Za-z0-9_-]+$` |
| Customer Contact / Street Address | Drop completely; retain `region` and `state_or_country` only | Pre-ingestion PII scrubber |
| Engineer Name / Phone / Email | Replace offline with deterministic surrogate `ENG_001`..`ENG_NNN` | Enforced in SQL via `^ENG_[A-Za-z0-9_-]+$` |
| Free-text `resolution_summary` / `exclusions_summary` | Regex scrub phone numbers, email addresses, and client names prior to staging | Stage 4 Python scrubber |

---

## 5. Incremental Refresh, Triggers & Idempotency (`ISS-3A-05`)

- **Mutable Tables (`customer_reference`, `equipment_master`, `amc_contracts`, `service_tickets`):** On `INSERT ... ON CONFLICT (pk) DO UPDATE`, the PostgreSQL `BEFORE UPDATE` triggers (`trg_*_set_updated_at`) automatically refresh `updated_at := CURRENT_TIMESTAMP` without modifying `created_at`.
- **Append/Detail Tables (`service_assignments`, `spare_parts_usage`):** Replace per `ticket_id` batch or upsert on `(ticket_id, visit_number, engineer_id)`.
- **Environment Separation:** Synthetic test fixtures live exclusively in an isolated development schema (`ape_service_dev`) labelled `"SYNTHETIC — NOT COMPANY DATA"`.
