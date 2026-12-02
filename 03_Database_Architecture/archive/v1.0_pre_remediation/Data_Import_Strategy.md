# Aureole Process Equipment (APE) — Data Import & Anonymisation Strategy (Stage 3A)

**Status:** `PROPOSED` (Pending `MC-02`, `MC-03`, `MC-06` and Stage 3B Sample Inspection)  
**Target Schema:** `ape_service` (PostgreSQL 15+)  
**Date:** 2026-12-01  

---

## 1. Three-Layer Import Architecture

Regardless of whether APE's source systems (`MC-03`) turn out to be TallyPrime, Busy, SAP B1, custom ERP, or Excel/CSV trackers, all ingestion will follow a three-layer architecture:

1. **Raw Layer (`data/raw/` — Immutable Landing):**
   - Stores exact authorised CSV/XLSX exports as received from APE Data Owner (`MC-06`).
   - **Pre-landing requirement (`CP-02`):** Source exports must already be anonymised at source (or scrubbed via a local pre-ingestion anonymisation script in a restricted zone before entering the analytics workspace).
   - Files are stamped with `batch_id` and `extracted_at` metadata; never modified in place.

2. **Staging Layer (`staging` schema in PostgreSQL):**
   - Mirrors raw file columns as `TEXT` / permissive types so malformed dates, Indian currency formatting (`₹`, commas), or unexpected categories never crash initial ingestion.
   - Applies:
     - Date parsing standardisation (`DD/MM/YYYY`, `DD-MM-YYYY`, `YYYY-MM-DD` -> ISO `DATE`/`TIMESTAMPTZ`).
     - Controlled vocabulary mapping (e.g., `failure_mode`, `client_segment`, `control_type`).
     - Deduplication and quarantine of orphan `unit_id` or `ticket_id` rows into an error log table.

3. **Curated Layer (`ape_service` schema in PostgreSQL):**
   - Enforces all `Database_Schema.sql` types, `PRIMARY KEY`, `FOREIGN KEY`, and `CHECK` constraints.
   - Serves as the single source of truth for Stage 5 Power BI dashboards and Stage 6 analytics.

---

## 2. Mandatory Table Load Order (Referential Integrity)

To satisfy foreign key constraints without disabling checks, tables must be loaded in strict topological order:

1. `customer_reference` (no FKs)
2. `warranty_reference` (no FKs)
3. `engineer_reference` (no FKs)
4. `spare_parts_master` (no FKs)
5. `equipment_master` (depends on `customer_reference`, `warranty_reference`)
6. `amc_contracts` (depends on `equipment_master`, `customer_reference`)
7. `service_tickets` (depends on `equipment_master`, `amc_contracts`; load root tickets before repeat-visit rows with `parent_ticket_id`)
8. `service_assignments` (depends on `service_tickets`, `engineer_reference`)
9. `spare_parts_usage` (depends on `service_tickets`, `spare_parts_master`)

---

## 3. Anonymisation Strategy (`CP-02` & `CP-04` Compliance)

| Entity / Field | Sensitivity | Anonymisation Method | Retained Analytical Value |
|---|---|---|---|
| **Customer Name / Legal Name** | Confidential (NDA / Pharma clients) | Replace with deterministic surrogate `CUST_0001`..`CUST_NNNN` via secure salted hash or offline mapping table retained *only* by APE Data Owner (`MC-06`). | Account-level repeat calls & key-account flagging without exposing client identity. |
| **Customer Contact / Address** | PII / Confidential | **Drop completely.** Retain only `region` and `state_or_country`. | Regional service density & travel planning. |
| **Engineer Name / Mobile / Email** | Employee PII | Replace with surrogate `ENG_001`..`ENG_NNN`. | Engineer workload, FTFR, and regional dispatch analysis. |
| **Unit Serial / Client PO** | Internal / Semi-sensitive | Retain internal `unit_id` (or mask client PO tag if embedded). | Deterministic join between `PM01`, `PM06`, `PM05`. |
| **Commercial Pricing / Costs** | Confidential | Store in `ape_service` with role-based access (`CP-01`); never publish raw extracts to public repos. | Warranty cost, AMC margin, parts cost KPIs. |

---

## 4. Incremental Refresh & Idempotency Strategy

- **Master Tables (`customer_reference`, `equipment_master`, `spare_parts_master`, `warranty_reference`, `engineer_reference`):** `UPSERT` (`INSERT ... ON CONFLICT (pk) DO UPDATE`) keyed on primary key.
- **Transactional Tables (`service_tickets`, `amc_contracts`):** `UPSERT` on `ticket_id` / `amc_contract_id` so open tickets that transition to `Closed` are updated cleanly.
- **Append/Detail Tables (`service_assignments`, `spare_parts_usage`):** Replace per `ticket_id` batch or `UPSERT` on natural key `(ticket_id, visit_number, engineer_id)` to ensure idempotent re-runs.

---

## 5. Environment Separation

- **Development / Synthetic (`ape_service_dev`):** Isolated schema/database for pipeline testing using synthetic fixtures clearly labelled `"SYNTHETIC — NOT COMPANY DATA"`.
- **Production (`ape_service`):** Populated **only** after `MC-01`–`MC-06` sign-off and Stage 3B validation.
