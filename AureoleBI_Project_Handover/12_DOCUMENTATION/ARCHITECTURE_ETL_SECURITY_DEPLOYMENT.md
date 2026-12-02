# Architecture, ETL, Security & Deployment (design status noted per section)
SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA
## Architecture (implemented for test DB)
Sources (CSV) → `02_raw_messy_exports` → ETL (strip/dedupe/parse dates/normalise case/recover recoverable blanks/quarantine unrecoverable) → curated tables → SQLite test DB → SQL KPIs → dashboard/workbooks. PostgreSQL schema `aureole_synth` is the intended target (unverified). Synthetic data stays in its own schema; production data must use a separate database/schema.
## ETL rules (verified)
Dedupe on PK after normalisation; dates accept ISO, DD/MM/YYYY, DD-Mon-YYYY; `site_city` recovered from customer; `warranty_months`/`term_months` from dates; `coverage_type` from warranty/AMC windows; currency prefix stripped; tickets with unknown `equipment_id` quarantined (`_runtime/quarantine_*.csv`) with dependent rows. Load = `INSERT OR IGNORE` ⇒ idempotent, but changed source rows are NOT updated (gap).
## Security design (NOT implemented)
Roles: `bi_reader` (SELECT), `etl_writer` (INSERT on curated), `dba`. Secrets via environment/secret manager, never in repo. TLS in transit; disk/volume encryption at rest; `audit_log` trigger (written, unexecuted). Row-level separation by `entity_id` for group entities.
## Deployment & recovery (plan only)
Dev→test→prod environments; nightly `pg_dump` + WAL archiving; restore drill quarterly; monitoring on ETL run status, row-count reconciliation, quarantine volume, DQ test failures. Requires infrastructure and approvals not available here.
