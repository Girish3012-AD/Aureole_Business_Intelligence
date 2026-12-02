# Data_Science_Practical_Implementation — Aureole Group Business Intelligence & Data Science Initiative

**Workspace:** `D:\AureoleBI\`  
**Proposed Pilot:** Aureole Process Equipment Pvt. Ltd. (APE) — Service Operations Analytics  
**Current Phase:** Stage 3A — Minimum Viable Database Architecture (`v2.0` Remediated; Pending Live PostgreSQL 15+ Execution & Stage 3B Management Validation)  

---

## Project Directory Overview

| Folder | Purpose | Current Status |
|---|---|---|
| `00_Project_Management/` | Project charter, status tracker, decision log, master roadmap, v1 archives | `ACTIVE` — see [Project_Status.md](file:///D:/AureoleBI/00_Project_Management/Project_Status.md) |
| `03_Database_Architecture/` | Stage 3A SQL DDL, Mermaid ERD, Data Dictionary, audit & remediation docs | `PROPOSED` (`v2.0`) — see [Database_Architecture.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Database_Architecture.md) |
| `docs/registers/` | Stage 1 & 2 Company Register and Evidence Register | `COMPLETE` |
| `docs/analysis/` | Stage 1 Business Process Map & Analytics Opportunity Matrix | `COMPLETE` |
| `docs/stage1/` | Stage 1 recovery status note (original `aureole_stage1_report.md` unavailable) | `COMPLETE` (see [RECOVERY_STATUS.md](file:///D:/AureoleBI/docs/stage1/RECOVERY_STATUS.md)) |
| `docs/stage2/` | Stage 2 Data Inventory, Authorisation Register, Readiness Reports | `COMPLETE` (Verdict: NO internal data yet) |
| `source_docs/` | Verbatim recovered 6-file Research Pack & Source Index | `RECOVERED` — see [SOURCE_INDEX.md](file:///D:/AureoleBI/source_docs/SOURCE_INDEX.md) |

---

## Key Governance Rules

1. **No Internal Data Without Authorisation (`MC-06`):** Stage 3B and Stage 4 remain `BLOCKED` until management confirms `MC-01`–`MC-06` and supplies anonymised pilot exports (`PM01`/`DS-APE-01`, `PM06`/`DS-APE-02`, `PM04`/`DS-APE-03`).
2. **No Fabrication:** Never present synthetic or benchmark data as verified Aureole Group company performance.
3. **Entity Isolation (`CP-04`):** Keep APE isolated in `ape_service` schema; exclude unconfirmed entities until `MC-01` is resolved.
