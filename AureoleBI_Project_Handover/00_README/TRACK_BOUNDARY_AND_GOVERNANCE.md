# Track Boundary & Dual-Track Governance Rules (`AureoleBI_Project_Handover/`)

**Effective Date:** 2026-12-02  
**Formal Decision Reference:** `DEC-016` & `DEC-017` in [Decision_Log.md](file:///D:/AureoleBI/00_Project_Management/Decision_Log.md)  
**Classification:** **`TRACK 2 — ISOLATED SYNTHETIC DEVELOPMENT SANDBOX`**

---

## 1. Dual-Track Repository Structure

| Attribute | Track 1: Authoritative APE Project | Track 2: Synthetic Development Sandbox (`This Folder`) |
|---|---|---|
| **Directories** | `00_Project_Management/`, `02_Data_Readiness/`, `03_Database_Architecture/`, `docs/`, `source_docs/` | `AureoleBI_Project_Handover/` |
| **Business Model** | Verified public research for **Aureole Process Equipment Pvt. Ltd.** (autoclaves, Pure Steam Generators, ETO sterilizers, distillation plants) | Fictional packaging-machinery prototype (`Series A Packer`, `Series B Filler`, `Series C Labeler`, etc.) |
| **PostgreSQL Schema** | **`ape_service`** (14 tables, 130 columns, 2 views, 4 triggers) | **`aureole_synth`** (29 tables, 208 columns, 3 views, 2 triggers) |
| **Data Contents** | Zero internal data; public metadata & anonymised request specs (`PM01`, `PM04`, `PM05`, `PM06`) | **100% synthetic** (29 CSVs, 14,861 rows, 6 raw exports, 1,107 injected defects) |
| **Governance Status** | Stage 3A `READY FOR POSTGRESQL VALIDATION` (`ISS-3A-03` Open); **Stage 3B `BLOCKED`** | Synthetic prototype remediated & validated in SQLite; PostgreSQL DDL/triggers **NOT EXECUTED** |

---

## 2. Mandatory Separation Rules

1. **No Schema Substitution:** Do **not** replace `03_Database_Architecture/SQL/Database_Schema.sql` (`ape_service`) with `aureole_synth` (`04_DATABASE/schema/01_schema_postgres.sql`).
2. **No Data Mixing:** Never load synthetic CSVs from `03_SYNTHETIC_DATA/` into any `ape_service` production or Stage 3B database, and never store real company extracts inside `AureoleBI_Project_Handover/`.
3. **No Taxonomy Confusion:** Fictional packaging-machinery products (`PRD01`–`PRD10`), 15 fictional departments, and 3 synthetic entities (`ENT01`–`ENT03`) are **not** an approved Aureole Group entity list or APE taxonomy.
4. **No Illustrative ROI Misrepresentation:** Figures in `10_FINANCIAL_ANALYSIS/Sizing_and_ROI_Workbook.xlsx` (INR 3.0M–3.5M development cost, NPV, payback) are **hypothetical placeholders**, not Aureole financial estimates.
5. **PostgreSQL & SQLite Separation:** SQLite test passes inside `05_DATA_ENGINEERING/_runtime/` verify Python ETL logic only; they do **not** validate `01_schema_postgres.sql`, `02_views_functions_triggers_postgres.sql`, or `ape_service` on PostgreSQL 15+.
6. **Stage 3B Gate Preserved:** Stage 3B remains **`BLOCKED`** pending `MC-01`–`MC-06` and authorised anonymised company exports.
