# Aureole Process Equipment (APE) — PostgreSQL Validation Report (`ISS-3A-03`)

- **Issue Addressed:** `ISS-3A-03` (PostgreSQL 15+/16 Runtime Execution — `HIGH`)
- **Inspection Date:** 2026-12-02
- **Target Version:** PostgreSQL 16 (or PostgreSQL 15+)
- **Final Validation Status:** **`PASS`** — **PostgreSQL `16.14` Runtime Validation Complete (`ISS-3A-03` = `PASS`)**
- **Full Report:** [PostgreSQL_16_Validation_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Validation/PostgreSQL_16_Validation_Report.md)
- **Test Suite:** [PostgreSQL_Validation_Test_Suite.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/PostgreSQL_Validation_Test_Suite.sql) (`PG-T01`–`PG-T11`) + [PostgreSQL_Supplemental_Validation_Tests.sql](file:///D:/AureoleBI/03_Database_Architecture/Validation/PostgreSQL_Supplemental_Validation_Tests.sql) (`PG-S01`–`PG-S06`)
- **Test Results Workbook:** [PostgreSQL_Test_Results.xlsx](file:///D:/AureoleBI/03_Database_Architecture/PostgreSQL_Test_Results.xlsx)
- **Execution Log:** [PostgreSQL_Execution_Log.md](file:///D:/AureoleBI/03_Database_Architecture/PostgreSQL_Execution_Log.md)

---

## 1. Environment Inspection & Resolution Summary

Initial pre-execution audit (`2026-12-02`) confirmed native Windows PostgreSQL binaries (`bin/psql.exe`) were absent (`C:\Program Files\PostgreSQL\18\data` orphaned) and WSL Ubuntu had `no pg in wsl`. Docker Desktop (`29.7.2`) was started cleanly via `docker desktop start --timeout 120`, revealing local image `postgres:16-alpine`.

An isolated container (`aureole_ape_pg16`, port `127.0.0.1:55432->5432`, database `aureole_ape_dev`) running **`PostgreSQL 16.14 on x86_64-pc-linux-musl`** was provisioned without altering pre-existing containers (`aios-db`, `graphguard-ai`, `mock-api-1`, `interviewos-mysql`) or exposing credentials.

> [!NOTE]
> Full object inventory, verbatim SQL execution output, `CP-01`–`CP-04` governance checks, and live `Data_Dictionary.xlsx` parity results (`14/14` tables, `130/130` columns, `0` mismatches) are documented in [PostgreSQL_16_Validation_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Validation/PostgreSQL_16_Validation_Report.md).

---

## 2. Schema & Test Suite Alignment (Step 2 Verification)

Inspected latest project files prior to validation:
- [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) (`v2.0` — 14 tables, 130 columns, 16 FKs, 15 indexes, 4 `BEFORE UPDATE` triggers, 2 views)
- [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx) (`v2.0` — 100% column & constraint parity verified)
- [Database_Architecture.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Database_Architecture.md) (`v2.0`)
- [PostgreSQL_Validation_Test_Suite.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/PostgreSQL_Validation_Test_Suite.sql) (`v2.0`) — Expanded during this review to cover all **12 required test areas** (`PG-T01` through `PG-T11`): schema/object inventory, valid inserts, nullability (`NULL install_date` vs rejected `NULL unit_id`), regex/non-blank `CHECK` rejections, chronological/numeric `CHECK` rejections, FK/self-parent rejections, `uq_ticket_visit_engineer` unique constraint, `v_ticket_cost_summary` precedence, `v_equipment_amc_status` 6 scenarios covering 4 statuses, exact `CURRENT_DATE` boundaries, transaction `ROLLBACK` cleanup, and cross-transaction `updated_at` trigger refresh.

---

## 3. Reproducible PostgreSQL 16 Validation Runbook

### Option A — Docker Desktop PostgreSQL 16 Container (Used in Validation)
1. Ensure **Docker Desktop** engine is running (`docker desktop start --timeout 120`).
2. Start an isolated PostgreSQL 16 container (use a local ephemeral password placeholder `<POSTGRES_PASSWORD>`):
   ```powershell
   docker run -d --name aureole_ape_pg16 -p 127.0.0.1:55432:5432 -e POSTGRES_USER=aureole_ape_admin -e POSTGRES_DB=aureole_ape_dev -e POSTGRES_PASSWORD=<POSTGRES_PASSWORD> postgres:16-alpine
   ```
3. Execute schema DDL, authoritative test suite, and supplemental validation suite inside the container:
   ```powershell
   Get-Content -Raw D:\AureoleBI\03_Database_Architecture\SQL\Database_Schema.sql | docker exec -i aureole_ape_pg16 psql -U aureole_ape_admin -d aureole_ape_dev -v ON_ERROR_STOP=1
   Get-Content -Raw D:\AureoleBI\03_Database_Architecture\SQL\PostgreSQL_Validation_Test_Suite.sql | docker exec -i aureole_ape_pg16 psql -U aureole_ape_admin -d aureole_ape_dev -v ON_ERROR_STOP=1
   Get-Content -Raw D:\AureoleBI\03_Database_Architecture\Validation\PostgreSQL_Supplemental_Validation_Tests.sql | docker exec -i aureole_ape_pg16 psql -U aureole_ape_admin -d aureole_ape_dev -v ON_ERROR_STOP=1
   ```

### Option B — Native Windows PostgreSQL 16 Installation
```powershell
winget install PostgreSQL.PostgreSQL.16
```
Then create `aureole_ape_dev` and run:
```powershell
psql -h localhost -U postgres -d aureole_ape_dev -v ON_ERROR_STOP=1 -f D:\AureoleBI\03_Database_Architecture\SQL\Database_Schema.sql
psql -h localhost -U postgres -d aureole_ape_dev -v ON_ERROR_STOP=1 -f D:\AureoleBI\03_Database_Architecture\SQL\PostgreSQL_Validation_Test_Suite.sql
```

---

## 4. Final Status

- **PostgreSQL 16.14 Runtime Validation:** **`PASS`** (`ISS-3A-03` = **`PASS`** — `11/11` core groups + `6/6` supplemental groups passed, `0` failed)
- **Stage 3A Technical Architecture Status:** **`COMPLETE (Technical Validation — PostgreSQL 16.14 PASS)`**
- **Stage 3B Status:** **`BLOCKED`** *(Pending `MC-01`–`MC-06` and authorised sample exports)*
