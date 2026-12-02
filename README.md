# Data_Science_Practical_Implementation — Aureole Group Business Intelligence & Data Science Initiative

- **Workspace:** `D:\AureoleBI\`
- **Proposed Pilot:** Aureole Process Equipment Pvt. Ltd. (APE) — Service Operations Analytics
- **Authoritative Phase (Track 1):** Stage 3A Technical Validation **`COMPLETE` (`PostgreSQL 16.14 PASS`; `aureole_ape_dev` / `ape_service`; `ISS-3A-03` Closed)** | **Stage 3B: `BLOCKED`** *(Complete BI solution NOT finished; production least-privilege `ROLE` config & business calibration pending)*

---

## Dual-Track Repository Structure (`DEC-016`)

This repository contains **two strictly separated tracks**:

### Track 1 — Authoritative APE Project (Root Directories)
Ground-truth business research, governance, and pilot SQL architecture for **Aureole Process Equipment Pvt. Ltd.** (autoclaves, Pure Steam Generators, ETO sterilizers, distillation plants).

| Folder | Purpose | Current Status |
|---|---|---|
| `00_Project_Management/` | Charter, status tracker, decision log (`DEC-001`–`DEC-019`), master roadmap, walkthrough guide, agenda, responsibility matrix & remaining-work register | `ACTIVE` — see [Project_Status.md](file:///D:/AureoleBI/00_Project_Management/Project_Status.md) |
| `02_Data_Readiness/` | Formal `MC-01`–`MC-06` dependency register, `PM01`/`PM06`/`PM05`/`PM04` specs, collection execution guide, comm templates & unified tracker workbook | `PENDING MANAGEMENT RESPONSE` |
| `03_Database_Architecture/` | Authoritative `ape_service` schema (`14` tables, `130` cols, `2` views, `4` triggers), PG `16.14` validation report, 130-col mapping, 14-step workflow & 10-gate review | `COMPLETE (Technical PG 16.14 PASS)`; Stage 3B `BLOCKED` |
| `docs/` | Stage 1 & Stage 2 Company Register, Evidence Register, Opportunity Matrix, Data Inventory & Readiness Reports | `COMPLETE` |
| `source_docs/` | Verbatim recovered 6-file Research Pack (`SHA-256` verified) & Source Index | `RECOVERED` — see [SOURCE_INDEX.md](file:///D:/AureoleBI/source_docs/SOURCE_INDEX.md) |

### Track 2 — Isolated Synthetic Development Sandbox (`AureoleBI_Project_Handover/`)
An isolated synthetic engineering sandbox (`aureole_synth`, 29 tables, 14,861 synthetic records across fictional packaging machinery) used strictly for pipeline/UI/test prototyping. **Not** authoritative APE architecture or real company data.
- Boundary rules: [TRACK_BOUNDARY_AND_GOVERNANCE.md](file:///D:/AureoleBI/AureoleBI_Project_Handover/00_README/TRACK_BOUNDARY_AND_GOVERNANCE.md)
- Sandbox overview: [AureoleBI_Project_Handover/00_README/README.md](file:///D:/AureoleBI/AureoleBI_Project_Handover/00_README/README.md)

---

## Key Governance Rules

1. **No Internal Data Without Authorisation (`MC-06`):** Stage 3B and Stage 4 remain `BLOCKED` until management confirms `MC-01`–`MC-06` and supplies anonymised pilot exports (`PM01`/`DS-APE-01`, `PM06`/`DS-APE-02`, `PM04`/`DS-APE-03`).
2. **Strict Track Isolation (`DEC-016`):** Never merge `AureoleBI_Project_Handover/` synthetic data or its 29-table `aureole_synth` schema into Track 1 (`ape_service`), and never cite illustrative sandbox ROI figures as Aureole estimates.
3. **Entity Isolation (`CP-04`) & Mandatory Anonymisation (`CP-02`):** Keep APE isolated in `ape_service`; enforce surrogate keys (`CUST_*`, `ENG_*`).
