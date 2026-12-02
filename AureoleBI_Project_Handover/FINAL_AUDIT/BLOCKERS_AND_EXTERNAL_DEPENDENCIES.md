# Blockers and External Dependencies
SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA

## Genuine blockers
| Item | Needed from | Impact |
|---|---|---|
| Original requirements document | You | Cannot confirm KPI list, 20-area definition, original REQ IDs |
| Earlier-session files (scripts, datasets, workbooks, PG dump) | You / GitHub repo ZIP | Rebuild differs from earlier work; no true recovery possible |
| GitHub push | You (credentials) | Commits exist locally only — see bundle |
| PostgreSQL 15/16 server | Infrastructure | DDL/views/triggers/load unverified |
| Real company data & management validation | Aureole management | Synthetic ≠ actual; no real KPIs |
| Approvals for production access, security, group-entity expansion | Management | Real implementation blocked |
| Verified cost/benefit inputs for ROI | Finance | ROI remains illustrative |

## Can still be done independently
Persisted raw/staging/curated layers and upsert logic; KPI catalogue expansion; business descriptions in the data dictionary; charter/user docs; ER render; more tests; fixing the two synthetic-data artefacts (collection timing, AMC attach); dashboard review.
