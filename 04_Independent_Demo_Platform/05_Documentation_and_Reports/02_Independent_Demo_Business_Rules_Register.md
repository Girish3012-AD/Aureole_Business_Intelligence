# AureoleBI Independent Demo — Business Rules & Governance Register

- **Classification:** `SYNTHETIC_INDEPENDENT_DEMO` (`INDEPENDENT_DEMO` mode only)
- **Authoritative Status Guard:** Real-company `MC-01`–`MC-06` remain **`PENDING MANAGEMENT RESPONSE`**, `0` real APE files received, and `SCR_AUTHORIZATION_ENABLED = False`. None of the synthetic rules below represent confirmed APE management rulings.

---

## 1. Synthetic Demonstration Business Rules (`DEMO-BR-01`..`DEMO-BR-08`)

| Rule ID | Domain | Demo Rule Adopted for Synthetic Collection | Related Real-Company Gate |
|---|---|---|---|
| **`DEMO-BR-01`** | Entity Scope (`CP-04`) | All clean synthetic records set `target_entity_code = 'APE'` and exclude sibling/disputed entities (`APT`, `MAH`, `Auraazion`, `Adyukta Foods`, `Mackea Protech`, `Horus International`). | `MC-01` (`PENDING`) |
| **`DEMO-BR-02`** | Warranty Trigger (`BA-03`) | Demo `PM01` sets `warranty_start_date = install_date` when installed, falling back to `dispatch_date` when `install_date` is null (`17` units); `warranty_end_date = warranty_start_date + (months * 30 days)` using `PM04` (`12`, `18`, or `24` months). | `MC-02` / `PM04` (`PENDING`) |
| **`DEMO-BR-03`** | AMC Lifecycle & Overlap (`VR-AMC-04` / `ISS-3A-06`) | `PM05` includes `Active`, `Renewed`, `Pending` (Upcoming), `Expired`, and `Cancelled` statuses relative to `2026-12-09`. Cancelled contracts are excluded from active coverage; `EQ_DEMO_0001` & `EQ_DEMO_0002` carry intentional concurrent active contracts to test overlap detection. | `MC-02` (`PENDING`) |
| **`DEMO-BR-04`** | Service Call Grain & Cost Precedence (`BA-07` / `ISS-3A-04`) | `PM06` spans `Breakdown`, `Preventive_Maintenance`, `Warranty`, and `Installation` calls with IST (`+05:30`) timestamps, `12` repeat-visit child tickets linked via `parent_ticket_id`, and `12` open tickets (`resolved_at = NULL`). | `MC-02` (`PENDING`) |
| **`DEMO-BR-05`** | Case-Folded ID Normalization (`CF-08`) | All primary/foreign identifiers (`unit_id`, `ticket_id`, `amc_contract_id`, `customer_id`, `engineer_id`, `warranty_policy_id`) normalize via `UPPER(TRIM(...))` and quarantine case-folded collisions. | Verified in `normalizer.py` |
| **`DEMO-BR-06`** | Inline Engineer Routing (`CF-05`) | `PM06` includes `engineer_id` (`ENG_0001`..`ENG_0015`) for routing tests (`OPT_C3_EXCLUDE` default vs `OPT_C1_ASSIGNMENT_SYNTHESIS`). | `MC-02` / `MC-03` (`PENDING`) |
| **`DEMO-BR-07`** | Optional `PM11` & `PM12` Demo Isolation | `PM11` (`210` assignments) and `PM12` (`95` spare-part consumption records) are enabled **exclusively** in `INDEPENDENT_DEMO` via `independent_demo_registry.json` (`demo_optional_datasets_enabled=true`, `isolated_from_real_scr=true`). `SCR_AUTHORIZATION_ENABLED` remains strictly `False`. | `MC-04` / Real `SCR` (`NOT APPROVED`) |
| **`DEMO-BR-08`** | Strict Mode & Payload Isolation | `INDEPENDENT_DEMO` requires `data_classification = 'SYNTHETIC_INDEPENDENT_DEMO'`, `synthetic_label = 'SYNTHETIC'`, explicit `SYNTHETIC` token inside payload bytes, `demo/raw/...` storage paths, and valid `demo_auth_ref` in `independent_demo_registry.json`. Real `MC06-*` tokens and `STAGE_3B_AUTHORIZED` payloads are unconditionally rejected (`EXIT=3`). | `CP-01`–`CP-04` (`ENFORCED`) |

---

## 2. Adversarial Defect Rules Verified (`DEMO-DEF-001`..`DEMO-DEF-014`)

| Defect Category | Defect IDs | Expected Validation Layer & Outcome |
|---|---|---|
| Duplicate Equipment IDs | `DEMO-DEF-001` | `COLLECTION_SCHEMA_VALIDATOR` -> `CF08_CASE_FOLDED_PK_COLLISION` |
| Case-Insensitive Ticket IDs | `DEMO-DEF-002` | `COLLECTION_SCHEMA_VALIDATOR` -> `CF08_CASE_FOLDED_PK_COLLISION` |
| Orphan Customer / Equipment / Warranty / AMC / Parent / Engineer / SKU FKs | `DEMO-DEF-003`..`006B` | `COLLECTION_SCHEMA_VALIDATOR` -> `FK_ORPHAN` |
| Missing Mandatory Fields | `DEMO-DEF-007A`..`007B` | `COLLECTION_SCHEMA_VALIDATOR` -> `MISSING_MANDATORY_FIELD` |
| Invalid Dates & Chronological Inconsistencies | `DEMO-DEF-008A`..`008D` | `COLLECTION_SCHEMA_VALIDATOR` -> `DATE_CHRONOLOGY_ERROR` |
| Invalid Costs, Numerics & Unmapped Categories | `DEMO-DEF-009A`..`009D` | `COLLECTION_SCHEMA_VALIDATOR` -> `INVALID_NUMERIC_OR_CATEGORY` / `UNMAPPED_CATEGORY` |
| Overlapping AMC Contracts | `DEMO-DEF-010` | `COLLECTION_SCHEMA_VALIDATOR` -> `VR-AMC-04` overlap detection |
| Embedded Email, Mobile & PAN PII | `DEMO-DEF-011` | `GATEKEEPER_PII` -> `FAIL_PII_REJECTED` (`EXIT=2`, `ANON-04`) |
| Non-APE Entity Contamination (`APT` / `Adyukta Foods`) | `DEMO-DEF-012` | `GATEKEEPER_PII` -> `FAIL_PII_REJECTED` (`EXIT=2`, `ANON-05`) |
| Non-`SYNTHETIC` Payload / `STAGE_3B_AUTHORIZED` Classification in Demo Mode | `DEMO-DEF-013` | `GATEKEEPER_RECEIPT` -> `REJECTED_CONTRACT_OR_RECEIPT` (`EXIT=3`) |
| Tampered SHA-256 Checksum | `DEMO-DEF-014` | `GATEKEEPER_RECEIPT` -> `REJECTED_CONTRACT_OR_RECEIPT` (`EXIT=3`) |
