# Aureole Group — Updated Data Readiness Report (Stage 2)

**Project:** Aureole Group Business Intelligence & Data Science Initiative  
**Date:** 1 December 2026  
**Prepared By:** BI & Data Science Initiative Team  
**Related Deliverables:**
- [Aureole_Data_Inventory.xlsx](file:///D:/AureoleBI/docs/stage2/Aureole_Data_Inventory.xlsx)
- [Available_Data_Report.md](file:///D:/AureoleBI/docs/stage2/Available_Data_Report.md)
- [Missing_Data_Report.md](file:///D:/AureoleBI/docs/stage2/Missing_Data_Report.md)
- [Data_Access_and_Authorisation_Register.xlsx](file:///D:/AureoleBI/docs/stage2/Data_Access_and_Authorisation_Register.xlsx)
- [company-register.md](file:///D:/AureoleBI/docs/registers/company-register.md)

---

## 1. Executive Verdict: Pilot Readiness Assessment

> [!CAUTION]
> ### **FINAL VERDICT: ❌ NO — INSUFFICIENT DATA TO PROCEED WITH PILOT IMPLEMENTATION**
>
> As of **1 December 2026**, the **APE Service Operations Dashboard Pilot** does **NOT** have sufficient confirmed internal data to proceed to SQL ingestion, dashboard development, or predictive modelling.
>
> **Reason:** None of the six prerequisite management confirmations (`MC-01` to `MC-06`) have been received, and **zero internal operational datasets** (`PM01` Installed Base, `PM06` Service Tickets, `PM04` Warranty Terms) have been confirmed or extracted. Only public websites, MCA/trademark registry records, and external benchmark datasets (`UCI AI4I`, `NASA C-MAPSS`) are currently available.

---

## 2. Per-Entity Data Readiness Assessment

| Entity | Group Status | Public Data | Internal ERP / Ops Data | Readiness Rating | Action Required |
|---|---|---|---|---|---|
| **Aureole Process Equipment Pvt. Ltd. (APE)** | `VERIFIED` (Core — Pilot #1 Target) | `VERIFIED` (specs, plant/HQ, MD) | `UNAVAILABLE` (ERP, AMC, service logs unknown) | 🔴 **NOT READY** | Obtain `MC-02`..`MC-06` + 3 anonymised pilot files |
| **Aureole Pharma Tech Pvt. Ltd. (APT)** | `VERIFIED` (Core — Secondary) | `VERIFIED` (chamber specs, ZED Gold) | `UNAVAILABLE` | 🔴 **NOT READY** | Defer to Phase 2 after APE pilot |
| **Mack Auraa Healthcare Pvt. Ltd. (MAH)** | `VERIFIED` (Core — Secondary) | `VERIFIED` (vet catalogue, Sinnar) | `UNAVAILABLE` | 🔴 **NOT READY** | Defer to Phase 2 after APE pilot |
| **Auraazion Lifesciences LLP** | `VERIFIED` (Inc. Apr 2024) | `VERIFIED` (LLP registry only) | `UNAVAILABLE` (ops unclear) | ⚫ **DEFERRED** | Clarify active operations first |
| **Adyukta Foods** | `REQUIRES CONFIRMATION` (Proprietor/geo mismatch) | `VERIFIED` (Trademark: Vishal Surve) | `UNAVAILABLE` | 🚫 **ON HOLD** | Exclude from group scope unless `MC-01` confirms link |
| **Mackea Protech / Horus International** | `REQUIRES CONFIRMATION` (Not on `aureolegroup.com`) | `VERIFIED` (MCA records only) | `UNAVAILABLE` | 🚫 **ON HOLD** | Exclude from group scope unless `MC-01` confirms link |

---

## 3. Traffic-Light Readiness by Dataset Cluster

| Dataset Cluster | Scope IDs | Readiness | Current State & Key Blocker |
|---|---|---|---|
| **Public Websites & Product Catalogues** | `AV-01`–`AV-05` | 🟢 **READY** | Verified from official websites; brochure PDF URL identified |
| **Public Corporate & Trademark Registries** | `AV-06`–`AV-10` | 🟢 **READY** | Verified legal names, directors, and incorporation dates |
| **Public ML Benchmark Datasets** | `PUB-01`–`PUB-02` | 🟢 **READY (DEMO ONLY)** | UCI AI4I & NASA C-MAPSS available for methodology testing only |
| **Group Ownership & Governance** | `G01`–`G09` | 🔴 **BLOCKED** | Pending `MC-01` (entity boundaries) & `MC-05`/`MC-06` (sponsor & data owner) |
| **ERP & IT Infrastructure** | `T01`–`T15` | 🔴 **BLOCKED** | Pending `MC-03` (Tally / SAP B1 / Busy / Excel export capability) |
| **APE Installed Base & Service Logs (Pilot Core)** | `PM01`, `PM04`, `PM05`, `PM06` | 🔴 **BLOCKED (CRITICAL)** | Pending `MC-02` & `MC-06`; existence, format, and `unit_id` linkage unknown |
| **APE PLC Cycle Telemetry (ML Phase)** | `PM14`, `PM15`, `PM17` | 🔴 **BLOCKED** | Likely stored on client sites under 21 CFR Part 11; export feasibility unknown |
| **Finance, Sales, Inventory & Manufacturing** | `F01`–`F15`, `S01`–`S12`, `I01`–`I14`, `M01`–`M18` | 🔴 **BLOCKED** | Not yet requested; deferred behind APE Service Pilot |

---

## 4. Status of the Six Management Confirmations

All six items remain **PENDING MANAGEMENT RESPONSE**:

1. **`MC-01` Ownership & Entity Scope:** Confirm whether Adyukta Foods, Mackea Protech, and Horus International are part of the Aureole Group analytics scope.
2. **`MC-02` APE AMC & Service Logging Process:** Confirm whether APE runs an AMC programme, how service calls are logged (ERP, Excel, Tally, paper, WhatsApp), and whether PLC logs are retained.
3. **`MC-03` ERP / Accounting Systems:** Confirm the exact accounting/ERP software used by APE, APT, MAH, and Auraazion.
4. **`MC-04` Pilot Confirmation:** Confirm **APE Service Operations Dashboard** as Pilot #1.
5. **`MC-05` Management Sponsor:** Name the internal sponsor overseeing the initiative.
6. **`MC-06` Data Authorisation Contact:** Name the data owner(s) authorised to approve and export anonymised datasets.

---

## 5. Minimum Viable Data Request to Unblock Pilot #1

To transition the APE Service Operations Dashboard from **NOT READY** to **READY FOR PILOT**, management only needs to authorise **three anonymised files** (customer names replaced with `CUST_001` IDs):

### Actionable Data Request Template (For Management Sign-Off)

| # | Requested File | Required Columns (Minimum) | Preferred Format | Time Window |
|---|---|---|---|---|
| **1** | **APE Installed Base (`PM01`)** | `unit_id`, `model_type`, `capacity_liters`, `control_type` (PLC/Microprocessor), `client_segment`, `region`, `install_date`, `warranty_end_date`, `amc_status` | CSV or Excel (`.xlsx`) | All active / historical units |
| **2** | **APE Service Call Log (`PM06`)** | `ticket_id`, `unit_id`, `reported_date`, `resolved_date`, `failure_mode`, `is_warranty_claim`, `downtime_hours`, `travel_cost_inr`, `parts_cost_inr`, `repeat_visit_flag` | CSV or Excel (`.xlsx`) | Minimum last 12–24 months |
| **3** | **Warranty Terms Reference (`PM04`)** | Standard warranty duration (months) by model, parts vs labour coverage, exclusions | PDF / Word / 1-page summary | Current policy |

---

## 6. Recommended Next Steps (Before Any Coding or Dashboarding)

1. **Schedule a 30-minute Discovery Call** with the APE Operations / Service Head and Accounts Lead to answer `MC-01`–`MC-06`.
2. **Inspect Sample Exports** (even 20–50 anonymised rows of `PM01` and `PM06`) to verify `unit_id` join quality, date completeness, and failure-mode consistency.
3. **Update Stage 2 Registers** once confirmations arrive, then proceed to **Stage 3: Minimum Viable SQL Architecture** only after `PM01` + `PM06` + `PM04` are verified.
4. *(Optional Demo Track)* If management wishes to preview the dashboard layout before real data is extracted, a **clearly labelled synthetic prototype (`"SYNTHETIC — NOT COMPANY DATA"`)** may be built separately—never as evidence of actual APE performance.
