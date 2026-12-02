# Aureole Group — Missing Data Report (Stage 2)

**Project:** Aureole Group Business Intelligence & Data Science Initiative  
**Date:** 1 December 2026  
**Scope:** Gap analysis against `data_requirement_.docx` (135 items) and Stage 1 APE Pilot requirements  

> [!CAUTION]
> **Critical Finding:** All internal operational, financial, and service datasets required to execute the **APE Service Operations Dashboard Pilot** are currently **UNAVAILABLE** (not yet requested/confirmed by management). No dashboard or ML development can begin using real company data until the critical gaps below are resolved.

---

## 1. Missing Data Summary by Criticality (APE Pilot Focus)

| Criticality Tier | Dataset Cluster | Count of Missing Items | Impact on APE Service Pilot |
|---|---|---|---|
| 🔴 **Tier 1: Pilot Blockers** | APE Installed Base, Service Tickets, Warranty/AMC Terms, ERP/System ID | 8 core datasets | **Hard Blocker** — Pilot cannot start without minimum 3 anonymised files |
| 🟠 **Tier 2: High Value (Pilot Phase 2)** | Spare Parts Usage, Failure Modes, FAT Records, Sales & Purchase Registers, Customer Master | 18 datasets | Limits root-cause analysis, parts cost tracking, and AMC margin calculation |
| 🟡 **Tier 3: Medium Value (Group Expansion)** | PLC Cycle Logs, APT & Mack Auraa Sales/Service, Inventory, Manufacturing BOM/QC | 55+ datasets | Required for Predictive Maintenance (ML) and multi-entity Group BI |
| 🟢 **Tier 4: Low / Future Scope** | Budgets, Targets, Energy Consumption, FX, Site Water Hardness | 20+ datasets | Defer until core descriptive BI is operational |

---

## 2. Detailed Missing Datasets — Tier 1 (APE Pilot Blockers)

| Req ID | Missing Dataset | Why Needed | What It Enables | Likely Owner | Est. Effort to Obtain | Risk if Missing |
|---|---|---|---|---|---|---|
| **PM01** | **APE Installed Base / Equipment Master** (`unit_id`, model, capacity, control type, client segment, region, install date, warranty end, AMC status) | Defines the denominator (active fleet size, age, regional distribution) | Fleet ageing analysis, active warranty/AMC coverage %, failure rate per 100 units | APE Service Head / Sales Ops | Medium (may require merging dispatch register + AMC sheet) | Cannot calculate fleet failure rates, regional density, or AMC penetration |
| **PM06** | **APE Service Call / Ticket Log** (`ticket_id`, `unit_id`, reported/resolved dates, fault description, warranty flag, downtime hrs, engineer/parts cost, repeat flag) | Core transactional table for service operations | MTBF, MTTR, First-Time Fix Rate (FTFR), Repeat Visit Rate, Warranty Cost | APE Service Coordinator / Field Service | High (if logged in WhatsApp/paper/unstructured Excel) | **Total Pilot Failure** — no service KPIs can be computed |
| **PM04** | **Warranty Terms & Coverage Reference** (standard warranty duration by model, exclusions, labour vs parts coverage) | Distinguishes warranty cost leakage from billable/AMC work | Accurate Warranty Cost per Unit & claim validation | APE Management / Sales | Low (1-page policy or contract template) | Cannot separate warranty burden from normal servicing |
| **PM05** | **AMC Contract Register** (contract ID, unit ID, start/end date, AMC fee, visit entitlement) | Measures recurring service revenue vs actual servicing cost | AMC Renewal Rate, AMC Profitability (Revenue vs Cost) | APE Service / Accounts | Low–Medium (likely in Excel or Tally) | Cannot compute service contract economics |
| **T01 / T02 / T07** | **ERP & Accounting System Confirmation + Export Capability** | Determines extraction pipeline (Tally XML/ODBC, SQL, CSV, Excel) | Automated or repeatable data ingestion | Accounts / IT Lead | Low (15-min management confirmation) | Manual one-off spreadsheets; risk of incompatible formats |

---

## 3. Detailed Missing Datasets — Tier 2 & 3 (Cross-Entity & Expansion)

### 3.1 Finance & Accounting (`F01`–`F15`) — Status: `UNAVAILABLE`
- **Missing:** Sales Register (`F01`), Purchase Register (`F02`), P&L (`F03`), Balance Sheet (`F04`), AR/AP Ageing (`F05`–`F06`), Customer Payment Records (`F07`), Expenses (`F08`), GST/HSN (`F09`), Cash Flow (`F10`), Cost Centres (`F11`), Intercompany Transactions (`F12`), Costing (`F13`), Budget (`F14`), FX (`F15`).
- **Why Needed:** Required for Group Executive Dashboard, working capital/DSO analysis, and product/service margin analysis.
- **Likely Owner:** Group Finance / Chartered Accountant / Entity Accounts Teams (APE, APT, MAH).
- **Risk if Missing:** Analytics remains operational-only; financial ROI of service and manufacturing improvements cannot be quantified.

### 3.2 Sales & Customer Data (`S01`–`S12`) — Status: `UNAVAILABLE`
- **Missing:** Customer Master (`S01`), Product Master (`S02`), 12–24 Month Sales History (`S03`), Sales Orders (`S04`), Quotations (`S05`), Pipeline (`S06`), Returns/Complaints (`S07`–`S08`), Retention (`S09`), Targets/Rep Performance (`S10`–`S11`), Credit Terms (`S12`).
- **Why Needed:** Links equipment sales to downstream service demand and customer lifetime value.
- **Risk if Missing:** Cannot correlate equipment batch/model sales volume with post-sale warranty claims.

### 3.3 Manufacturing, QA & FAT (`M01`–`M18`) — Status: `UNAVAILABLE`
- **Missing:** Manufacturing Master (`M01`), Production Orders/Output (`M02`–`M04`), BOM & Raw Materials (`M05`–`M06`), Machine Downtime (`M08`–`M09`), Quality/Rework/Rejections (`M10`–`M13`), **Factory Acceptance Test (FAT) Records (`M14`)**.
- **Special Note on `M14` (FAT Records):** For APE autoclaves and pure steam generators, FAT records capture baseline performance before dispatch. Missing FAT data prevents correlating manufacturing test anomalies with early field failures.

### 3.4 PLC Cycle Logs & Telemetry (`PM14`, `PM15`, `PM17`, `T09`) — Status: `UNAVAILABLE`
- **Missing:** Cycle timestamps, cycle types (Bowie-Dick, Porous, Liquid, Waste), peak temp/pressure, vacuum leak rates, come-up times, alarm codes, healthy operating periods.
- **Why Needed:** **Mandatory prerequisite for any Predictive Maintenance ML model.**
- **Data Quality / Engineering Risk:** Even though APE PLCs support 21 CFR Part 11 audit trails, those logs typically reside on the client's local equipment/SCADA at pharma plants. Unless APE collects logs during commissioning/service or has remote telemetry, `PM14` may be practically unavailable for historical ML.

### 3.5 Mack Auraa Healthcare (`P01`–`P13`) & Export Data (`E01`–`E12`) — Status: `UNAVAILABLE`
- **Missing:** Batch master, expiry/damaged stock (`I11`–`I12`), distributor sales/returns (`P07`–`P10`), export shipping bills & country-wise revenue (`E01`–`E12`).
- **Risk if Missing:** Secondary entities (APT, MAH) cannot be onboarded to Group BI.

---

## 4. Known Data-Quality & Governance Risks (Pre-Inspection)

1. **Unstructured Service Logs:** In mid-sized Indian equipment manufacturers, field service is often tracked across fragmented Excel sheets, Tally service invoices, and engineer WhatsApp messages — high risk of missing `unit_id` links, inconsistent failure-mode naming, and unrecorded minor visits.
2. **Entity Boundary Ambiguity:** **Adyukta Foods** (sole proprietor Vishal Satish Surve, Ulhasnagar) and unverified entities (**Mackea Protech**, **Horus International**) must not be merged into group financials until ownership/control is confirmed.
3. **Customer Confidentiality:** Named pharma clients (Sun Pharma, Cipla, Dr. Reddy's, etc.) are under strict NDA/GMP expectations; raw customer names must be anonymised (`CUST_001`) before external analytical processing.

---

## 5. Required Approvals to Unblock Missing Data

| Approval | Approver Role | Unlocks | Status |
|---|---|---|---|
| **Pilot Scope & Sponsor Sign-off** | Managing Director / Operations Head | Official project mandate for APE | `PENDING CONFIRMATION` |
| **Anonymised Data Extraction Approval** | Data Owner (APE Service / Accounts Head) | Export of `PM01`, `PM06`, `PM04` (CSV/Excel) | `PENDING CONFIRMATION` |
| **NDA / Data Handling Sign-off** | Management / Legal | Secure local storage & anonymisation rules | `PENDING CONFIRMATION` |
