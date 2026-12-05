# Aureole Process Equipment (APE) — `updated_at` Trigger Implementation Report (`ISS-3A-05`)

- **Issue Addressed:** `ISS-3A-05` (`updated_at` Automatic Refresh Missing — `MEDIUM`)
- **Date:** 2026-12-02
- **Schema File:** [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) (`v2.0`, Section 4)
- **Design Status:** `COMPLETE` (`PL/pgSQL` runtime execution **PASS** on PostgreSQL `16.14` — `ISS-3A-03` Closed)

---

## 1. Trigger Function Definition (validated on PostgreSQL 16.14)

```sql
CREATE OR REPLACE FUNCTION ape_service.fn_set_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at := CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$;
```

- **Insert Behaviour:** On `INSERT`, `BEFORE UPDATE` triggers do not fire; `created_at` and `updated_at` retain their declared `DEFAULT CURRENT_TIMESTAMP`.
- **Update Behaviour:** On `UPDATE`, `fn_set_updated_at()` executes `BEFORE UPDATE` for each row and sets `NEW.updated_at := CURRENT_TIMESTAMP`, leaving `created_at` untouched.

---

## 2. Trigger Inventory & Affected Tables

Triggers are applied **consistently and exclusively** to the 4 mutable tables containing an `updated_at` column:

| Trigger Name | Target Table | Timing & Event | Trigger Function |
|---|---|---|---|
| `trg_customer_reference_set_updated_at` | `ape_service.customer_reference` | `BEFORE UPDATE FOR EACH ROW` | `ape_service.fn_set_updated_at()` |
| `trg_equipment_master_set_updated_at` | `ape_service.equipment_master` | `BEFORE UPDATE FOR EACH ROW` | `ape_service.fn_set_updated_at()` |
| `trg_amc_contracts_set_updated_at` | `ape_service.amc_contracts` | `BEFORE UPDATE FOR EACH ROW` | `ape_service.fn_set_updated_at()` |
| `trg_service_tickets_set_updated_at` | `ape_service.service_tickets` | `BEFORE UPDATE FOR EACH ROW` | `ape_service.fn_set_updated_at()` |

### Tables Intentionally Excluded (No `updated_at` Column)
To avoid unnecessary trigger overhead on append-only, versioned, or static reference tables:
- `ref_client_segments`, `ref_ticket_types`, `ref_failure_modes`, `ref_amc_contract_types`, `ref_part_categories`
- `warranty_reference` (versioned by `effective_from` / `effective_to`)
- `engineer_reference`, `spare_parts_master`
- `service_assignments`, `spare_parts_usage` (transactional line-item detail tables)

---

## 3. Validation Status

- **Static Verification (`PASS`):** Verified via external agent-scratch script `verify_stage3a_v2.py` (`C:\Users\Lenovo\.gemini\antigravity\brain\0fda65d3-89b2-413f-84a8-f6ae814550a1\scratch\verify_stage3a_v2.py`, not archived in `D:\AureoleBI\`) that the exact 4 tables containing `updated_at` match the 4 `BEFORE UPDATE` triggers in `Database_Schema.sql`, with 0 extra triggers on tables without `updated_at`.
- **SQLite Behavioural Simulation (`PASS`):** Tested an equivalent SQLite trigger in-memory (`verify_stage3a_v2.py`, external agent scratch); confirmed `UPDATE` refreshes `updated_at` while preserving `created_at`.
- **PostgreSQL 16.14 Runtime (`PASS — ISS-3A-03` Closed):** Native `PL/pgSQL` compilation and cross-transaction `BEFORE UPDATE` trigger execution verified across **all 4 triggers** (`trg_customer_reference_set_updated_at`, `trg_equipment_master_set_updated_at`, `trg_amc_contracts_set_updated_at`, `trg_service_tickets_set_updated_at`) in `aureole_ape_dev` (`PG-T11` + `PG-S04`; see [PostgreSQL_16_Validation_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Validation/PostgreSQL_16_Validation_Report.md)).
