# Aureole Group BI & Data Science Initiative — Management Confirmation Request

**Document Purpose:** Concise executive briefing requesting the six prerequisite confirmations (`MC-01` to `MC-06`) required to move from technical preparation (Stage 3A) into authorised data validation (Stage 3B).  
**Date:** 2026-12-02  
**Overall Status:** **`PENDING MANAGEMENT RESPONSE`** *(No internal systems or datasets have been accessed)*  
**Proposed Pilot:** Aureole Process Equipment Pvt. Ltd. (APE) — Service Operations, Warranty & AMC Analytics

---

## 1. Purpose of This Request

Public research and technical architecture preparation for the **APE Service Operations Analytics Pilot** are ready for review. Before inspecting any company exports, building ETL pipelines, or creating dashboards, management confirmation is required on **six governance and operational questions (`MC-01`–`MC-06`)**.

---

## 2. Confirmation Items (`MC-01` to `MC-06`)

| ID | Confirmation Topic | Why Needed | Specific Information Requested | Requested From | Decision / Work Unlocked | Remains Blocked Until Answered |
|---|---|---|---|---|---|---|
| **MC-01** | **Entity Ownership & Group Boundaries** | Public records show **Adyukta Foods** is registered to a different proprietor/location (Vishal Surve, Ulhasnagar), while **Mackea Protech** and **Horus International** do not appear on `aureolegroup.com`. | 1. Confirm which legal entities belong to the Aureole Group analytics scope.<br>2. Clarify operational/ownership status of Adyukta Foods, Mackea Protech, and Horus International.<br>3. Confirm whether entity data must remain segregated. | Group Managing Director / Company Secretary | Approved entity boundary register (`CP-04` entity isolation). | Any cross-entity consolidation or Stage 9 Group-wide expansion. |
| **MC-02** | **APE AMC Programme & Service Logging Process** | Public claims imply pharma/cGMP service support, but internal service-call workflows, AMC existence, and PLC log availability are unconfirmed. | 1. Confirm whether APE runs a formal AMC programme and its contract tiers.<br>2. Describe how service calls, engineer visits, warranty claims, and spare parts are logged (ERP, Excel, Tally, WhatsApp, paper).<br>3. Clarify whether PLC cycle logs are retained by APE or only at client sites. | APE Operations Head / Service Head | Finalisation of Stage 3B schema, cost rules, AMC status logic, and repeat-visit definitions. | Stage 3B schema finalisation (`ISS-3A-02` taxonomy, `ISS-3A-04` cost rule, `ISS-3A-06` AMC rules) and Stage 6 predictive ML assessment. |
| **MC-03** | **Accounting, ERP & Operational Systems** | Extraction pipelines and refresh schedules depend on actual source software across confirmed entities. | Identify exact software used for accounting, invoicing, inventory, and service tracking at APE (and secondary entities APT, MAH, Auraazion — e.g., TallyPrime, SAP B1, Busy, Zoho, Excel). | Group Finance / Accounts Lead / IT Lead | Stage 4 ETL connector architecture & repeatable export format specification (`T01`–`T07`). | Stage 4 ETL pipeline design & automation. |
| **MC-04** | **Formal Confirmation of APE as Pilot #1** | Stage 1–2 research recommends APE Service Operations as the highest-value, lowest-risk pilot, but formal mandate is required. | Formally confirm **APE Service Operations Analytics** as Pilot #1 (and confirm priority KPIs: MTTR, MTBF, FTFR, repeat visits, warranty cost, AMC coverage). | Group Managing Director / APE Leadership | Official Stage 3B/4/5 pilot mandate. | Production pilot execution and Stage 5 Power BI dashboard build. |
| **MC-05** | **Internal Management Sponsor** | An accountable sponsor is needed to resolve operational blockers, approve KPI definitions, and evaluate pilot business impact. | Name the internal management sponsor overseeing the pilot initiative. | Group Managing Director | Governance escalation path & Stage 7 KPI sign-off authority. | Stage 7 pilot evaluation & Stage 8 executive proposal sign-off. |
| **MC-06** | **Data Owner & Anonymised Extraction Authoriser** | Governance rule `CP-01`/`CP-02` prohibits extracting or reviewing internal files without written Data Owner approval and customer/employee anonymisation. | Name the authorised Data Owner(s) for APE (`PM01`, `PM06`, `PM04`, `PM05`) and confirm approval for anonymised sample exports (`CUST_001`, `ENG_001`). | Managing Director / Legal / APE Operations Head | Authorised delivery of anonymised 20–50 row sample files (`Initial_Data_Request_Checklist.xlsx`). | **All Stage 3B profiling, mapping, and real-data analytics.** |

---

## 3. Proposed Next Step (30-Minute Confirmation Review)

Schedule a brief 30-minute walkthrough with the Managing Director, APE Service Head, and Accounts Lead to record responses to `MC-01`–`MC-06` and authorise the initial anonymised sample package in [Initial_Data_Request_Checklist.xlsx](file:///D:/AureoleBI/02_Data_Readiness/Initial_Data_Request_Checklist.xlsx).
