# Data_Science_Practical_Implementation — Aureole Group Business Intelligence & Data Science Initiative

- **Workspace:** `D:\AureoleBI\`
- **Proposed Pilot:** Aureole Process Equipment Pvt. Ltd. (`CR-01` / APE) — Service Operations, Warranty, AMC & Spare Parts Analytics
- **Authoritative Phase (Track 1):** Stage 3A Technical Validation **`COMPLETE` (`PostgreSQL 16.14 PASS`; `aureole_ape_dev` / `ape_service`; `ISS-3A-03` Closed)** | **Batches 1–3 `COMPLETE`** (`0/52` reqs approved; `0` files received) | **Batch 4 Slices 1–4 `ACCEPTED & CLOSED`** (`DEC-021`–`DEC-024`; `0/9` KPIs approved; `DEC-025` documentation errata approved) | **Stage 3B: `BLOCKED`** | **Stages 4–9: `NOT STARTED`** *(Complete BI solution NOT finished; production least-privilege `ROLE` config & business calibration pending)*

---

## Dual-Track Repository Structure (`DEC-016`)

This repository contains **two strictly separated tracks**:

### Track 1 — Authoritative APE Project (Root Directories)
Ground-truth business research, governance, and pilot SQL architecture for **Aureole Process Equipment Pvt. Ltd.** (autoclaves, Pure Steam Generators, ETO sterilizers, distillation plants).

| Folder | Purpose | Current Status |
|---|---|---|
| `00_Project_Management/` | Charter, status tracker, decision log (`DEC-001`–`DEC-025`), master roadmap, `2026-12-02` snapshots (`Immediate_Execution_Summary.md`, `Workspace_Inspection_Report.md`, `Management_Walkthrough_Guide.md`, `Management_Meeting_Agenda.md`, `Stakeholder_Responsibility_Matrix.md`), audit reports & remaining-work register | `ACTIVE` — see [Project_Status.md](00_Project_Management/Project_Status.md) |
| `01_Requirements_and_Stakeholders/` | Batch 1: simulated personas, interviews & `REQ-SIM-01`–`24` (evidence `E4`, none approved) | `COMPLETE` (`0` approved) |
| `02_Business_Problems_and_Requirements/` | Batch 2: business-problem/opportunity register & `52`-requirement catalogue | `COMPLETE` (`0/52` approved) |
| `02_Data_Readiness/` | Formal `MC-01`–`MC-06` dependency register, `PM01`/`PM06`/`PM05`/`PM04` specs, collection execution guide, comm templates & unified tracker workbook | `PENDING MANAGEMENT RESPONSE` (`0` received) |
| `03_Data_Requirements/` | Batch 3: enterprise source inventory (`SRC-01`–`30`, `195` active `SMAP` rows w/ `SMAP-123` & `SMAP-125` retired) & field-level data requirements (`174` fields) | `COMPLETE` (`91/91` QA; `0` files received) |
| `03_Database_Architecture/` | Authoritative `ape_service` schema (`14` tables, `130` cols, `2` views, `4` triggers), Slice 2 staging/RBAC SQL, Slice 4 pre-validation KPI spec (`0/9` approved), PG `16.14` validation reports, `130`-col mapping, `14`-step workflow & `10`-gate review | `COMPLETE (Technical PG 16.14 PASS)`; Stage 3B `BLOCKED` |
| `scripts/` | `qa/` validators (`validate_pm_consistency.py`, `validate_slice4_kpi_spec.py`, `validate_batch3_remediation.py`) and `ingestion/` pre-ingestion receipt & PII gatekeeper (synthetic fixtures only; `PM11`/`PM12` rejected absent `SCR`) | Batch 4 Slices 1–4 `CLOSED` (`DEC-020`–`DEC-024`; `DEC-025` doc QA synced) |
| `docs/` | Stage 1 & Stage 2 Company Register, Evidence Register, Opportunity Matrix, Data Inventory & Readiness Reports | `COMPLETE` |
| `source_docs/` | Verbatim recovered 6-file Research Pack (`SHA-256` verified) & Source Index | `RECOVERED` — see [SOURCE_INDEX.md](source_docs/SOURCE_INDEX.md) |

### Track 2 — Isolated Synthetic Development Sandbox (`AureoleBI_Project_Handover/`)
An isolated synthetic engineering sandbox (`aureole_synth`, `29` tables, `14,861` synthetic records across fictional packaging machinery) used strictly for pipeline/UI/test prototyping. **Not** authoritative APE architecture or real company data.
- Boundary rules: [TRACK_BOUNDARY_AND_GOVERNANCE.md](AureoleBI_Project_Handover/00_README/TRACK_BOUNDARY_AND_GOVERNANCE.md)
- Sandbox overview: [AureoleBI_Project_Handover/00_README/README.md](AureoleBI_Project_Handover/00_README/README.md)

---

## Key Governance Rules

1. **No Internal Data Without Authorisation (`MC-06`):** Stage 3B remains `BLOCKED` and Stage 4 remains `NOT STARTED` until management confirms `MC-01`–`MC-06` (`0/6`) and supplies authorised anonymised pilot exports (`PM01`/`DS-APE-01`, `PM06`/`DS-APE-02`, `PM05`/`DS-APE-03`, plus documentary warranty terms `PM04`/`DS-APE-03`; optional `PM11`/`PM12` require formal `SCR`).
2. **Pre-Validation KPI & BI Guard (`DEC-023` / `DEC-024`):** Batch 4 Slice 4 delivered proposed technical specifications only — **`0/9` KPIs are management-approved** (`7` `PROPOSED — TECHNICAL SPEC ONLY`, `REQ-KPI-03` [`MTBF`] = `BLOCKED — PENDING DEFINITION` with zero SQL, and `REQ-KPI-09` = `CONDITIONAL TIER 2` disabled pending `PM12` & `SCR`), and Stage 5 dashboards remain `NOT STARTED`.
3. **Strict Track Isolation (`DEC-016`):** Never merge `AureoleBI_Project_Handover/` synthetic data or its 29-table `aureole_synth` schema into Track 1 (`ape_service`), and never cite illustrative sandbox ROI figures as Aureole estimates.
4. **Entity Isolation (`CP-04`) & Mandatory Anonymisation (`CP-02`):** Keep APE isolated in `ape_service`; enforce surrogate keys (`CUST_*`, `ENG_*`) and preserve `SMAP-123` & `SMAP-125` permanently retired without reuse.



<img width="1886" height="957" alt="Screenshot 2026-12-14 222938" src="https://github.com/user-attachments/assets/efa68726-74fd-41bb-8f04-8ff170cc8614" />
<img width="1902" height="960" alt="Screenshot 2026-12-14 223006" src="https://github.com/user-attachments/assets/e6d5c551-9b24-4f07-b883-c5d46f900d08" />
<img width="1866" height="967" alt="Screenshot 2026-12-14 222952" src="https://github.com/user-attachments/assets/b832960b-dff6-46cc-9a17-dbd4f583f694" />

