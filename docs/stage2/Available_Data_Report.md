# Aureole Group — Available Data Report (Stage 2)

**Project:** Aureole Group Business Intelligence & Data Science Initiative  
**Date:** 1 December 2026  
**Classification Standard:** `VERIFIED` | `PRELIMINARY` | `PROPOSED` | `UNAVAILABLE` | `REQUIRES CONFIRMATION`  

> [!IMPORTANT]
> **Current Status:** Management has **not yet provided** the six Stage 2 confirmations (ownership links, APE AMC/service logging details, ERP/accounting systems, pilot sponsor, and data authorisation contacts). Consequently, **no internal company operational datasets have been accessed or confirmed**. This report documents all currently available public, registry, and prototype datasets, and explicitly flags all internal datasets as `REQUIRES CONFIRMATION`.

---

## 1. Executive Summary of Available Data

| Category | Count of Sources | Status | Usable for Pilot Execution? |
|---|---|---|---|
| **Public Company Websites & Catalogues** | 4 sources | `VERIFIED` / `PRELIMINARY` | Reference only (master metadata, product families) |
| **Public Corporate & Trademark Registries** | 5 records | `VERIFIED` | Reference only (entity verification, directors, locations) |
| **Public Benchmark ML Datasets** | 2 datasets | `VERIFIED` (External) | Prototype/methodology demonstration only — **not company data** |
| **Internal Company Operational Data** | 0 confirmed | `REQUIRES CONFIRMATION` | **No** — pending management confirmation & extraction |

---

## 2. Confirmed Available External & Public Data Sources

### 2.1 Group & Entity Websites

| ID | Entity | Dataset / Source | URL / Origin | Format | Time Coverage | Key Fields Available | Quality Assessment | Access Method & Permissions | Status |
|---|---|---|---|---|---|---|---|---|---|
| **AV-01** | Group | Aureole Group Official Website | `https://aureolegroup.com` | HTML Web Pages | Current (inspected Dec 2026) | 11 listed entity names, business sector descriptions, group overview | High for entity listing; lacks legal suffixes, ownership %, and financials | Public web access | `VERIFIED` |
| **AV-02** | APE | Aureole Process Equipment Website & Product Pages | `https://aureoleproequip.com` | HTML Web Pages | Current (2005–2026 claims) | Product categories, material specs (SS 304/316/316L), standards (ASME, BPE, cGMP, 21 CFR Part 11), office & plant addresses, MD name, client logos/names, self-claimed stats (2,000+ units, 1,422+ installations, 558+ clients) | High for technical product specs & addresses; `PRELIMINARY` for client/install counts (marketing claims) | Public web access | `VERIFIED` (specs) / `PRELIMINARY` (counts) |
| **AV-03** | APE | APE Product Brochure PDF | `https://aureoleproequip.com/Aureole_Process_Equipment.pdf` | PDF Document | Current | Detailed autoclave, sterilizer, pure steam generator, fermenter, and PLC specifications | Not yet downloaded/parsed locally | Public URL (requires download to `source_docs/`) | `VERIFIED` (URL) |
| **AV-04** | APT | Aureole Pharma Tech Website | `https://aureolepharmatech.com` | HTML Web Pages | Current | Stability/walk-in chamber specs (8-point sensors, person-trap alarm, ICH Q1A/Q1B, DQ/IQ/OQ/PQ), ISO 9001:2015, ZED Gold, plant address | High for product capabilities | Public web access | `VERIFIED` |
| **AV-05** | MAH | Mack Auraa Healthcare Website | `https://mackauraahealthcare.com` | HTML Web Pages | Current | Veterinary product catalogue (Agrocal Gold AD3, Recomin Gold AD3, tonics, boluses), Sinnar MIDC address, B2B/export focus | High for product catalogue; export scale unquantified | Public web access | `VERIFIED` |

### 2.2 Public Corporate, Registry & Trademark Records

| ID | Entity | Dataset / Source | Source / Origin | Format | Time Coverage | Key Fields Available | Quality Assessment | Access Method | Status |
|---|---|---|---|---|---|---|---|---|---|
| **AV-06** | APE, APT, MAH | MCA / Corporate Registry Summaries (via ZaubaCorp) | Public MCA filings / `zaubacorp.com` | HTML / Structured Registry | Incorporation through latest public filing | Legal names, incorporation dates (e.g., MAH Nov 2014), registered/plant addresses, Director names (Dr. Kiran Chhagan Badgujar) | High for legal identity & directorship; financial statements not pulled | Public registry search | `VERIFIED` |
| **AV-07** | Auraazion | Auraazion Lifesciences LLP Registry Record | Public MCA LLP filings | HTML / Registry | Incorporated 26 Apr 2024 | Legal name, incorporation date, partners (Kiran Chhagan Badgujar, Sapna Kiran Badgujar), Nashik location | High for legal existence; operational activity unknown | Public registry search | `VERIFIED` |
| **AV-08** | Adyukta Foods | Trademark / Business Listing | Public Trademark Registry | Registry Record | Current | Trading name, Sole Proprietorship, Proprietor: Vishal Satish Surve, Ulhasnagar (Thane) address, FMCG product lines | High — reveals critical ownership/geography discrepancy vs Badgujar cluster | Public registry search | `VERIFIED` |
| **AV-09** | Mackea Protech | MCA Corporate Record | Public MCA filings | Registry Record | Incorporated Jun 2022 | Legal name, NIC 291, Sinnar MIDC location, cleanroom manufacturing | High for existence; group membership unconfirmed | Public registry search | `VERIFIED` |
| **AV-10** | Horus International | MCA Corporate Record | Public MCA filings | Registry Record | Incorporated 2025 | Legal name, CIN `U10801MH2025PTC449065`, B-85 Sinnar MIDC, animal health/agrochem/textile | High for existence; group membership unconfirmed | Public registry search | `VERIFIED` |

### 2.3 Public Benchmark Datasets (For Prototype & Method Demonstration Only)

> [!WARNING]
> These datasets are external public benchmarks. They **do not** represent Aureole equipment, failure rates, or financial performance, and must never be presented as company evidence.

| ID | Dataset Name | Source URL | Format | Size / Coverage | Key Fields | Quality & Limitations | Intended Use | Status |
|---|---|---|---|---|---|---|---|---|
| **PUB-01** | UCI AI4I 2020 Predictive Maintenance Dataset | `https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset` | CSV | 10,000 rows, 14 features | UDI, Product ID, Type, Air/Process temp [K], Rotational speed, Torque, Tool wear, Machine failure, Failure modes (TWF, HDF, PWF, OSF, RNF) | Clean, labelled synthetic industrial milling benchmark. **Limitation:** Generic milling context, not pharmaceutical autoclaves or steam sterilizers | Testing failure classification pipelines & model evaluation code | `VERIFIED` (Public) |
| **PUB-02** | NASA C-MAPSS Turbofan Degradation Dataset | `https://data.nasa.gov/` | Text / CSV | Multiple sub-datasets (FD001–FD004), multivariate time-series | Unit number, time cycles, 3 operational settings, 21 sensor measurements | Clean run-to-failure time-series benchmark. **Limitation:** Aerospace turbofan engines, not pressure/temperature sterilization cycles | Testing Remaining Useful Life (RUL) & drift-detection architecture | `VERIFIED` (Public) |

---

## 3. Internal Company Data Status (Pending Management Confirmation)

At this stage, **zero internal operational datasets** have been confirmed, inspected, or extracted. Based on `data_requirement_.docx` (135 line items) and Stage 1 research, the following internal systems and processes are **hypothesised / pending confirmation**:

1. **APE Service & AMC Operations (`PM01`–`PM20`):**
   - **AMC Programme:** `REQUIRES CONFIRMATION` — Website indicates pharma/hospital clients requiring 21 CFR Part 11 / cGMP compliance, which strongly implies calibration/AMC contracts, but existence, contract count, and revenue tracking are unconfirmed.
   - **Service-Call Logging:** `REQUIRES CONFIRMATION` — Unknown whether service tickets are logged in an ERP/CRM module, Excel spreadsheets, Tally, email/WhatsApp, or paper job cards.
   - **PLC Cycle Logs (`PM14`):** `REQUIRES CONFIRMATION` — Equipment features PLC/microprocessor controls with 21 CFR Part 11 audit trails, meaning cycle data is technically generated on-site, but whether APE retains remote/service copies or field engineers export logs during visits is unknown.
2. **ERP & Accounting Systems (`T01`–`T02`):**
   - `REQUIRES CONFIRMATION` across all entities (APE, APT, Mack Auraa, Auraazion). Common Indian SME stack (e.g., TallyPrime, Busy, SAP B1, Zoho Books, or custom ERP) has not yet been confirmed by management.
3. **Sales, Finance, Manufacturing & Inventory (`F01`–`F15`, `S01`–`S12`, `I01`–`I14`, `M01`–`M18`):**
   - All marked `REQUIRES CONFIRMATION` / `UNAVAILABLE` until management identifies the data owner and authorises anonymised CSV/Excel exports.

---

## 4. Synthetic Data Capability (Standby Only)

- **Status:** `PROPOSED` / Generatable via Python (`Faker`, `numpy`, `scipy` Weibull/Poisson distributions) once schema validation occurs.
- **Constraint:** Strictly prohibited from use as evidence of company performance; may only be used for pipeline/UI demonstration if explicitly approved and labelled `"SYNTHETIC — NOT COMPANY DATA"`.
