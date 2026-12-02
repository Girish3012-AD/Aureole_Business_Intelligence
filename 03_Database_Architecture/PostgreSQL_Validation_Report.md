# Aureole Process Equipment (APE) — PostgreSQL Validation Report (`ISS-3A-03`)

**Issue Addressed:** `ISS-3A-03` (PostgreSQL 15+/16 Runtime Execution — `HIGH`)  
**Inspection Date:** 2026-12-02  
**Target Version:** PostgreSQL 16 (or PostgreSQL 15+)  
**Final Validation Status:** **`POSTGRESQL ENVIRONMENT UNAVAILABLE`** (`ISS-3A-03` Remains **`OPEN`**)  
**Test Suite:** [PostgreSQL_Validation_Test_Suite.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/PostgreSQL_Validation_Test_Suite.sql) (`v2.0` — 11 comprehensive test groups `PG-T01`–`PG-T11`)  
**Test Results Workbook:** [PostgreSQL_Test_Results.xlsx](file:///D:/AureoleBI/03_Database_Architecture/PostgreSQL_Test_Results.xlsx)  
**Execution Log:** [PostgreSQL_Execution_Log.md](file:///D:/AureoleBI/03_Database_Architecture/PostgreSQL_Execution_Log.md)

---

## 1. Environment Inspection Summary

A full pre-execution audit was performed on `2026-12-02` across Windows host binaries, services, TCP port `5432`, WSL2 `Ubuntu`, and Docker Desktop:

1. **Host PostgreSQL Installation:** `C:\Program Files\PostgreSQL\18\data\` remains on disk as an orphaned data folder (last server log dated `2026-05-03`), **but `C:\Program Files\PostgreSQL\18\bin\` does not exist**. `psql.exe`, `postgres.exe`, and `pg_ctl.exe` are missing.
2. **Server Status & Port 5432:** No PostgreSQL service exists; `127.0.0.1:5432` is closed (`TcpTestSucceeded = False`).
3. **WSL Ubuntu:** Neither `psql` nor `postgres` is installed (`no pg in wsl`).
4. **Docker Desktop:** CLI `29.7.2` is installed, but `com.docker.service` is `Stopped` (`Manual`), `docker-desktop` WSL2 distro is `Stopped`, and `npipe:////./pipe/dockerDesktopLinuxEngine` is unreachable. Container operations were therefore **not attempted** per Step 1 rules.
5. **Available Client Tools:** Python `psycopg2` and `sqlalchemy 2.0.52` are available locally.

> [!CAUTION]
> **Strict Validation Integrity:** Because no real PostgreSQL 15+/16 connection could be established, **zero tests are marked PASSED** in [PostgreSQL_Test_Results.xlsx](file:///D:/AureoleBI/03_Database_Architecture/PostgreSQL_Test_Results.xlsx). Prior static and SQLite 3.50.4 checks remain supplemental only and do **not** verify PostgreSQL compatibility.

---

## 2. Schema & Test Suite Alignment (Step 2 Verification)

Inspected latest project files prior to validation:
- [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) (`v2.0` — 14 tables, 130 columns, 16 FKs, 15 indexes, 4 `BEFORE UPDATE` triggers, 2 views)
- [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx) (`v2.0` — 100% column & constraint parity verified)
- [Database_Architecture.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Database_Architecture.md) (`v2.0`)
- [PostgreSQL_Validation_Test_Suite.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/PostgreSQL_Validation_Test_Suite.sql) (`v2.0`) — Expanded during this review to cover all **12 required test areas** (`PG-T01` through `PG-T11`): schema/object inventory, valid inserts, nullability (`NULL install_date` vs rejected `NULL unit_id`), regex/non-blank `CHECK` rejections, chronological/numeric `CHECK` rejections, FK/self-parent rejections, `uq_ticket_visit_engineer` unique constraint, `v_ticket_cost_summary` precedence, `v_equipment_amc_status` 6-state matrix, exact `CURRENT_DATE` boundaries, transaction `ROLLBACK` cleanup, and cross-transaction `updated_at` trigger refresh.

---

## 3. Recommended PostgreSQL 16 Setup & Validation Runbook

### Option A — Docker Desktop PostgreSQL 16 Container (Recommended)
1. Launch **Docker Desktop** from Windows and wait until the Engine is running (`docker info` succeeds).
2. Start an isolated PostgreSQL 16 container:
   ```powershell
   docker run --name aureole-pg16 -e POSTGRES_USER=aureole_dev -e POSTGRES_PASSWORD=dev_only_change_me -e POSTGRES_DB=aureole_ape_dev -p 5432:5432 -d postgres:16
   ```
3. Execute schema DDL and the validation suite inside the container:
   ```powershell
   Get-Content D:\AureoleBI\03_Database_Architecture\SQL\Database_Schema.sql | docker exec -i aureole-pg16 psql -U aureole_dev -d aureole_ape_dev -v ON_ERROR_STOP=1
   Get-Content D:\AureoleBI\03_Database_Architecture\SQL\PostgreSQL_Validation_Test_Suite.sql | docker exec -i aureole-pg16 psql -U aureole_dev -d aureole_ape_dev -v ON_ERROR_STOP=1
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

- **PostgreSQL Runtime Validation:** **`POSTGRESQL ENVIRONMENT UNAVAILABLE`** (`ISS-3A-03` remains **`OPEN`**)
- **Stage 3A Architecture Status:** **`READY FOR POSTGRESQL VALIDATION`**
- **Stage 3B Status:** **`BLOCKED`** *(Pending `MC-01`–`MC-06` and authorised sample exports)*
