# Aureole Process Equipment (APE) — PostgreSQL Execution Log

- **Log Date:** 2026-12-02T12:45+05:30
- **Target:** PostgreSQL 16 (`aureole_ape_pg16` / `PostgreSQL 16.14 on x86_64-pc-linux-musl`)
- **Outcome:** **`PASS`** — Executed `Database_Schema.sql` (`DDL_EXIT=0`, `IDEM_EXIT=0`), `PostgreSQL_Validation_Test_Suite.sql` (`SUITE_EXIT=0`, `PG-T01`–`PG-T11` PASS), and `PostgreSQL_Supplemental_Validation_Tests.sql` (`SUPP_EXIT=0`, `PG-S01`–`PG-S06` PASS). See [PostgreSQL_16_Validation_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Validation/PostgreSQL_16_Validation_Report.md).

---

## 1. Environment Inspection Commands & Raw Observed Outputs

### 1.1 Host PostgreSQL Directory & Registry Check
```powershell
Get-ChildItem "C:\Program Files\PostgreSQL" -Recurse -Depth 2
```
- **Observed:** `C:\Program Files\PostgreSQL\18\data` exists (`PG_VERSION` = `18`, `postmaster.opts` = `C:/Program Files/PostgreSQL/18/bin/postgres.exe "-D" "C:\Program Files\PostgreSQL\18\data"`, last log file `postgresql-2026-05-03_000000.log`).
- **Critical Gap:** `C:\Program Files\PostgreSQL\18\bin` **does not exist** (`psql.exe`, `postgres.exe`, `pg_ctl.exe`, `initdb.exe` are missing; `Get-Command psql, pg_ctl, postgres` exited with code `1`).

### 1.2 Windows Service & Port 5432 Check
```powershell
Get-Service | Where-Object { $_.Name -like '*post*' -or $_.DisplayName -like '*PostgreSQL*' }
Test-NetConnection -ComputerName 127.0.0.1 -Port 5432
```
- **Observed Services:** Zero PostgreSQL services registered.
- **Observed Port 5432:** `TcpTestSucceeded = False`.

### 1.3 WSL2 & Docker Desktop Daemon Check
```powershell
wsl -l -v
wsl -d Ubuntu -- bash -lc "which psql postgres pg_ctl 2>/dev/null; psql --version 2>/dev/null || echo 'no pg in wsl'"
Get-Service *docker*
docker version
```
- **Observed WSL2:**
  - `docker-desktop` — `Stopped` (Version 2)
  - `Ubuntu` — `Stopped` -> started transiently for check -> output: `no pg in wsl`
- **Observed Docker:**
  - Windows service `com.docker.service`: `Status = Stopped`, `StartType = Manual`
  - Docker CLI `29.7.2` installed (`context = desktop-linux`)
  - Daemon connection error: `failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine; check if the path is correct and if the daemon is running: open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.`

### 1.4 Python Client Driver Check
```powershell
python -c "import psycopg2; print('psycopg2')"
python -c "import sqlalchemy; print('sqlalchemy', sqlalchemy.__version__)"
```
- **Observed:** `psycopg2` and `sqlalchemy 2.0.52` are installed. (Cannot connect without a server.)

---

## 2. Live PostgreSQL 16.14 Schema & Test Suite Execution (2026-12-02 12:38–12:45 IST)

Following sanctioned startup via `docker desktop start --timeout 120` (Engine `29.7.2`, pre-cached `postgres:16-alpine`), an isolated container `aureole_ape_pg16` was started on `127.0.0.1:55432->5432` with empty database `aureole_ape_dev`.

1. **Schema Execution (`Database_Schema.sql`):** `DDL_EXIT=0` (and idempotent re-run `IDEM_EXIT=0`) — created schema `ape_service`, `14` base tables (`5` `ref_*` seeded `7/7/9/5/9`; `9` core/operational), `130` columns, `14` PKs, `16` FKs, `1` `UNIQUE`, `38` `CHECK`s, `15` `idx_*` indexes (`30` total), `fn_set_updated_at()`, `4` triggers, `2` views.
2. **Authoritative Test Suite (`PostgreSQL_Validation_Test_Suite.sql`):** `SUITE_EXIT=0` — all `11/11` test groups (`PG-T01`–`PG-T11`) reported `PASS`.
3. **Supplemental Validation Suite (`PostgreSQL_Supplemental_Validation_Tests.sql`):** `SUPP_EXIT=0` — all `6/6` supplemental groups (`PG-S01`–`PG-S06`) reported `PASS` (including all 4 `BEFORE UPDATE` triggers cross-transaction and duplicate PK rejections).
4. **Post-Cleanup Check:** Confirmed `0` residual rows across all 9 operational/core tables and preserved `37` reference seed rows across 5 `ref_*` tables. Exact workbook log in [PostgreSQL_Test_Results.xlsx](file:///D:/AureoleBI/03_Database_Architecture/PostgreSQL_Test_Results.xlsx).
5. **Safe Environment Shutdown:** Deleted transient scratch password file and cleanly stopped the isolated container (`docker stop aureole_ape_pg16`) and Docker Desktop daemon wrapper. No real company data or synthetic sandbox records entered `aureole_ape_dev`.
