# Aureole Group — Business Process Map & Analytics Opportunity Matrix
**Stage:** 1 — Research & Business Understanding  
**Date:** November 2026  
**Classification:** Inferred from verified public sources; not yet confirmed by internal stakeholders  

---

## Entity Business Process Summaries

### APE — Aureole Process Equipment (Primary Focus Entity)

**Value Chain (Inferred):**
```
Enquiry/Sales Order
      ↓
Engineering Design (custom sterilizers, PSGs per client specs)
      ↓
Procurement (raw materials: SS316L, valves, gaskets, PLC components)
      ↓
Fabrication & Assembly (Sinnar MIDC plant)
      ↓
Quality Control & Validation (cGMP, ASME, BPE compliance testing)
      ↓
Factory Acceptance Test (FAT) with client
      ↓
Dispatch & Installation (at client site — pharma plant/hospital)
      ↓
Site Acceptance Test (SAT) & Commissioning
      ↓
Post-Sale: AMC / Service / Spare Parts (assumed — REQUIRES CONFIRMATION)
```

**Likely Operational Departments:**
- Sales & Applications Engineering
- Design & R&D
- Procurement & Stores
- Production / Fabrication
- Quality Assurance / QC
- Dispatch & Logistics
- After-Sales Service / Field Service

---

### APT — Aureole Pharma Tech

**Value Chain (Inferred):**
```
Customer enquiry (R&D labs, QC depts, pharma plants)
      ↓
Product configuration (standard / custom stability chambers)
      ↓
Manufacturing (environmental chambers, freezers, ovens)
      ↓
Calibration & Validation (temperature mapping, ISO compliance)
      ↓
Dispatch to customer
      ↓
Installation & Qualification (IQ/OQ/PQ for regulated clients)
      ↓
AMC & Calibration services (assumed recurring revenue)
```

---

### MAH — Mack Auraa Healthcare

**Value Chain:**
```
Raw material sourcing (minerals, herbal extracts, APIs for vet use)
      ↓
Formulation & Blending (at Sinnar MIDC plant)
      ↓
Packaging (bottles, boluses, sachets)
      ↓
Regulatory (veterinary drug licence compliance)
      ↓
Sales → Distributors / Stockists / C&F agents (India)
         → Export agents (Africa, SE Asia)
      ↓
Collection & AR management
```

---

### MKP — Mackea Protech

**Value Chain (Inferred):**
```
Cleanroom design consultation
      ↓
Material procurement (partition panels, AHU components)
      ↓
Manufacturing / fabrication
      ↓
Installation at pharma/hospital client site
      ↓
Qualification and handover
```

---

## Analytics Opportunity Matrix

**Scoring:**  
- **Business Value:** 1 (Low) → 5 (Very High)  
- **Data Availability:** 1 (Unknown/Low) → 5 (Known/High)  
- **Implementation Difficulty:** 1 (Hard) → 5 (Easy)  
- **Priority Score** = Avg of three dimensions  

| OPP-ID | Opportunity | Entity | Business Value | Data Availability | Ease | Priority Score | Classification |
|---|---|---|---|---|---|---|---|
| OPP-01 | **Installed-Fleet Predictive Maintenance & AMC Optimisation** | APE | 5 | 2 | 2 | 3.0 | ML/Analytics |
| OPP-02 | **Service Operations Dashboard** (MTBF, MTTR, repeat visits, field engineer KPIs) | APE | 5 | 2 | 3 | 3.3 | SQL/BI |
| OPP-03 | **Sales Pipeline & Order Analytics** (enquiry→order conversion, customer segment, repeat business) | APE / APT | 4 | 2 | 3 | 3.0 | SQL/BI |
| OPP-04 | **Spare Parts Demand Forecasting** (inventory optimisation for service stock) | APE | 4 | 2 | 2 | 2.7 | ML/Analytics |
| OPP-05 | **Quality & Warranty Cost Analytics** (defect rates, rework, warranty claims by product/batch) | APE / APT | 5 | 2 | 3 | 3.3 | SQL/BI |
| OPP-06 | **Group Executive Dashboard** (consolidated KPIs across entities) | GROUP | 5 | 1 | 2 | 2.7 | SQL/BI |
| OPP-07 | **Customer Profitability Analysis** (revenue, margin, cost-to-serve per key account) | APE / APT | 4 | 2 | 3 | 3.0 | SQL/Analytics |
| OPP-08 | **Export & Shipment Profitability** (margin by country, product, Incoterm) | APE / APT / MAH | 4 | 2 | 3 | 3.0 | SQL/BI |
| OPP-09 | **Veterinary Product Sales & Distribution Analytics** (channel performance, stockist ranking, territory) | MAH | 4 | 2 | 3 | 3.0 | SQL/BI |
| OPP-10 | **Demand Forecasting — Veterinary Products** (seasonal patterns, batch planning) | MAH | 4 | 2 | 3 | 3.0 | ML |
| OPP-11 | **Procurement & Supplier Analytics** (lead time, price variance, vendor performance) | APE / APT | 3 | 2 | 3 | 2.7 | SQL/BI |
| OPP-12 | **Production Throughput & OEE** (output per machine, downtime, cycle times) | APE | 4 | 1 | 2 | 2.3 | Analytics |
| OPP-13 | **Cleanroom Project Pipeline Analytics** | MKP | 3 | 1 | 3 | 2.3 | SQL/BI |
| OPP-14 | **Accounts Receivable Aging & Collections** | APE / APT / MAH | 4 | 2 | 4 | 3.3 | SQL/BI |
| OPP-15 | **Food Product Channel Analytics** (D2C vs wholesale, SKU margin, platform performance) | Adyukta | 3 | 1 | 3 | 2.3 | SQL/BI |

---

## Top 5 Prioritised Opportunities

### 🥇 PRIORITY 1: Service Operations Dashboard (OPP-02 + OPP-05)
**Entity:** Aureole Process Equipment  
**Why First:**  
- High business value: Sterilizers and autoclaves are critical assets in pharma manufacturing. Downtime = regulatory risk + production loss for clients. Service quality is a key competitive differentiator.  
- Moderate data requirements: Service tickets, engineer logs, and warranty claims are operational records that most equipment companies maintain even informally (Excel / ERP).  
- Manageable scope: SQL + Power BI solution. No ML needed initially.  
- Clear KPIs: MTBF, MTTR, First-Time Fix Rate, Warranty Cost per Unit, Repeat Visit Rate.  
- Directly actionable: Management can act on engineer scheduling, spare parts pre-positioning, and warranty clause review.

**Key Data Required (request anonymised samples first):**  
- Service call log (equipment ID, call date, fault type, engineer, resolution date, parts replaced)  
- Equipment master (model, serial, install date, customer, location)  
- Warranty terms per equipment type  

---

### 🥈 PRIORITY 2: Sales & Customer Profitability Analytics (OPP-03 + OPP-07)
**Entity:** Aureole Process Equipment / Pharma Tech  
**Why Second:**  
- Direct revenue impact: Identifying which customers, product lines, and geographies generate the most margin.  
- Data is typically available in accounting systems (Tally, SAP B1, or even Excel order registers).  
- SQL + Power BI solution — no ML needed.

---

### 🥉 PRIORITY 3: Installed-Fleet Predictive Maintenance (OPP-01)
**Entity:** Aureole Process Equipment  
**Why Third (not First despite high value):**  
- Highest business value but lowest data availability — PLC logs may not be systematically captured.  
- Requires PLC/SCADA log data or at minimum structured breakdown history.  
- Best approached AFTER the Service Operations Dashboard confirms data quality.  
- If PLC logs are available, this becomes the most valuable and differentiated analytics product.

---

### 4️⃣ PRIORITY 4: Veterinary Products Distribution Analytics (OPP-09)
**Entity:** Mack Auraa Healthcare  
**Why Fourth:**  
- Well-defined sales data likely exists (invoices, distributor orders, territory).  
- Channel performance, territory gaps, stockist ranking all actionable.  
- Good standalone analytics story separate from equipment business.

---

### 5️⃣ PRIORITY 5: Accounts Receivable Analytics (OPP-14)
**Entity:** Cross-entity  
**Why Fifth:**  
- Very high practicality — AR data typically available from accounting software.  
- Working capital impact is universally understood by management.  
- Quick win with SQL + Power BI.

---

## Recommended Pilot Project

### → Service Operations Dashboard for Aureole Process Equipment

**Rationale:**
1. ✅ **Verifiable data exists:** Equipment companies generate service tickets, engineer dispatches, spare parts orders, and warranty claims as routine operations — even if tracked in Excel or Tally.
2. ✅ **High management visibility:** Equipment reliability directly affects pharma customer satisfaction and regulatory standing.
3. ✅ **Measurable KPIs:** MTBF, MTTR, First-Time Fix Rate, Cost per Service Call — all quantifiable and reportable.
4. ✅ **Clear upgrade path:** Once service data is clean, it feeds directly into Predictive Maintenance (the highest-value ML opportunity).
5. ✅ **Appropriate technology:** SQL schema + Python data pipeline + Power BI dashboard — practical and proportionate to company scale.
6. ✅ **Manageable data request:** Only anonymised service logs and equipment master needed initially — no sensitive financial data required.
7. ✅ **Differentiator:** Few Indian SME equipment manufacturers have formal service analytics. This creates a genuine competitive and operational advantage.
