> Snapshot as of 2026-12-02. Current state: see Project_Status.md.

# Aureole BI Initiative — Management Walkthrough Meeting Agenda

- **Suggested Duration:** 40 Minutes (30–45 minute executive briefing & decision review)
- **Objective:** Align leadership on the validated Stage 3A foundation, resolve or assign owners for `MC-01`–`MC-06`, establish data ownership & anonymisation rules, and authorise controlled Stage 3B source collection (`PM01`, `PM06`, `PM05`, `PM04`).
- **Supporting Package:** [Management_Walkthrough_Guide.md](file:///D:/AureoleBI/00_Project_Management/Management_Walkthrough_Guide.md) | [Management_Confirmation_Request.md](file:///D:/AureoleBI/02_Data_Readiness/Management_Confirmation_Request.md) | [Data_Collection_Tracker.xlsx](file:///D:/AureoleBI/02_Data_Readiness/Data_Collection_Tracker.xlsx)
- **Date:** `2026-12-02` *(Meeting date/attendees to be scheduled)*

---

## 1. Timed 40-Minute Meeting Agenda

| Time | Duration | Topic | Presenter / Lead | Purpose & Target Output |
|---|---|---|---|---|
| `00–04 min` | 4 min | **1. Project Overview & Strategic Purpose** | BI Implementation Lead | Explain pilot goals (APE Service Operations, Warranty & AMC visibility) and confirm zero internal data has been accessed yet. |
| `04–09 min` | 5 min | **2. Completed Technical Milestone (Stage 3A)** | Data Architect | Present PostgreSQL `16.14` validation result (`14` tables, `130` cols, `17/17` test groups `PASS`); clarify technical readiness vs. business validation. |
| `09–14 min` | 5 min | **3. Business Scope & Proposed APE Pilot (`MC-01`, `MC-04`)** | Management Sponsor / MD *(proposed)* | Confirm Pilot #1 scope (APE only) and confirm legal entity isolation (`Adyukta Foods`, `Mackea Protech`, `Horus` boundaries). |
| `14–23 min` | 9 min | **4. Management Confirmations Walkthrough (`MC-02`, `MC-03`, `MC-05`)** | APE Operations / Finance / BI Lead | Capture factual answers on AMC existence, service logging, accounting/ERP systems (`Tally`/ERP/Excel), and confirm the Management Sponsor (`MC-05`). |
| `23–28 min` | 5 min | **5. Data Ownership & Authorisation (`MC-06`, `CP-01`)** | Operations Head / Data Governance | Name the Data Owner(s) for `PM01`, `PM06`, `PM05`, `PM04` and agree written authorisation workflow before any extraction. |
| `28–33 min` | 5 min | **6. Priority Source Collection (`PM01`, `PM06`, `PM05`, `PM04`)** | BI Implementation Lead | Agree realistic delivery scope (`20–50` pre-anonymised sample rows for `PM01`/`PM06`/`PM05`; warranty policy docs for `PM04`). |
| `33–37 min` | 4 min | **7. Privacy, Anonymisation & DB Role Security (`CP-02`–`CP-04`)** | Data Governance / IT DBA | Agree offline `CUST_*` / `ENG_*` masking, approved transfer channel, mapping-key custody, and least-privilege DB role setup. |
| `37–40 min` | 3 min | **8. Next Steps, Action Owners & Target Dates** | Meeting Chair / BI Lead | Log real responses and target dates into [Data_Collection_Tracker.xlsx](file:///D:/AureoleBI/02_Data_Readiness/Data_Collection_Tracker.xlsx); confirm Stage 3B remains `BLOCKED` until gates pass. |

---

## 2. Confirmed Facts vs. Open Discussion Questions

To prevent confusion during the meeting, separate **verified baseline facts** from **questions requiring management confirmation**:

### Verified Baseline Facts (Do Not Re-Validate Technically)
- Stage 1–2 public research documented APE's Sinnar/Vasai operations and product portfolio (`Autoclaves`, `Pure Steam Generators`, `ETO Sterilizers`, `Distillation Plants`).
- Stage 3A PostgreSQL `16.14` schema `ape_service` (`14` tables, `130` columns, `16` FKs, `15` reporting indexes, `2` views, `4` triggers) passed `17/17` validation test groups cleanly (`ISS-3A-03 = CLOSED`).
- Track 2 (`AureoleBI_Project_Handover/`) is strictly isolated as a synthetic engineering sandbox and contains zero real company data.

### Discussion Questions for Management (Require Confirmation)
1. **Entity Scope (`MC-01`):** Which legal entities belong inside Aureole Group reporting, and should APT/MAH stay completely excluded during the APE pilot?
2. **Pilot Mandate & Sponsor (`MC-04`, `MC-05`):** Does leadership approve APE Service Operations as Pilot #1, and who will serve as named Management Sponsor?
3. **AMC & Service Logging (`MC-02`):** Does APE operate formal AMC contracts? How are customer complaints, engineer site visits, repeat breakdowns, and spare parts currently logged? Are PLC cycle logs retained internally or only at client sites?
4. **Source Systems (`MC-03`):** Which software tools (`TallyPrime`, ERP, Excel, CRM, paper registers) hold Equipment Master (`PM01`), Service Calls (`PM06`), AMC Contracts (`PM05`), and Spare Parts (`PM12`)?
5. **Warranty Policy Format (`MC-04` / `MC-02` / `PM04`):** Where are standard warranty terms documented (central policy manual, sales quotation template, or individual customer orders), and what date triggers warranty start (dispatch, installation, or SAT)?
6. **Data Owner & Transfer Channel (`MC-06`):** Who holds formal Data Owner authority to sign off sample exports, oversee offline `CUST_*`/`ENG_*` anonymisation, and specify the approved secure file-transfer channel?
7. **Target Timing:** What realistic timeline fits operational teams to provide `MC-01`–`MC-06` responses and initial anonymised samples?
