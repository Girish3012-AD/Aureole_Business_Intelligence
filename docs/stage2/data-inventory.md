# Aureole Group — Stage 2: Data Inventory
**Version:** 1.0 | 1 December 2026  
**Source:** Uploaded data_requirement_.docx + Stage 1 research  

> [!IMPORTANT]
> This inventory separates four distinct categories: **Actual Sources** (data confirmed to exist in some form), **Public Datasets** (available externally for prototype use), **Proposed Schemas** (designed but not yet matched to real data), and **Synthetic Data** (generated for demonstration only). No internal company data has been accessed.

---

## Category 1 — Actual Sources (Potentially Available from Company)

These datasets are expected to exist in some form based on the company's operational activities. Availability, format, and quality must be confirmed.

### 1.1 Group & Entity Master
| ID | Dataset | Expected Format | Entity | Confirmed? |
|---|---|---|---|---|
| G01 | Complete legal entity list | Management document | GROUP | ❓ NO |
| G02 | Legal company names + CIN/LLPIN | MCA records | GROUP | ⚠️ PARTIAL — 4 entities only |
| G03 | Ownership / shareholding structure | Company secretarial docs | GROUP | ❌ NO |
| G04 | Management hierarchy (Directors, HODs) | HR / org chart | GROUP | ❌ NO |
| G05 | Business activities per entity | Management briefing | ALL | ⚠️ PARTIAL — public info only |
| G06 | Locations (offices, factories, warehouses) | — | ALL | ✅ PARTIAL — public addresses |
| G07 | Operating status (active/inactive) | Registry | ALL | ⚠️ PARTIAL — incorporation dates known |
| G08 | Employee count per entity | HR | ALL | ❌ NO |
| G09 | Intercompany business relationships | Finance / management | GROUP | ❌ NO |

### 1.2 Finance & Accounting
| ID | Dataset | Required Fields | Entity | Priority |
|---|---|---|---|---|
| F01 | Sales Register | Invoice ID, date, customer, product, qty, revenue | APE, APT, MAH | 🔴 HIGH |
| F02 | Purchase Register | Vendor, date, product, qty, value | APE, APT, MAH | 🔴 HIGH |
| F03 | P&L Statement | Revenue, expenses, profitability | ALL | 🔴 HIGH |
| F04 | Balance Sheet | Assets, liabilities, equity | ALL | 🟡 MEDIUM |
| F05 | Accounts Receivable | Outstanding payments, ageing | ALL | 🔴 HIGH |
| F06 | Accounts Payable | Outstanding supplier payments | ALL | 🟡 MEDIUM |
| F07 | Customer Payment Records | Invoice date, due date, received date | APE, APT | 🔴 HIGH |
| F08 | Expense Records | Salaries, rent, transport, utilities | ALL | 🟡 MEDIUM |
| F09 | GST / Tax Records | GST filings, HSN codes | ALL | 🟡 MEDIUM |
| F10 | Cash Flow | Inflows / outflows | ALL | 🟡 MEDIUM |
| F11 | Cost Centre Data | Costs by dept / project / BU | APE, APT | 🟡 MEDIUM |
| F12 | Intercompany Transactions | Between group entities | GROUP | ❓ CONFIRM IF IN SCOPE |
| F13 | Product / Service Costing | Direct + indirect costs | APE, APT | 🟡 MEDIUM |
| F14 | Budget vs Actual | Planned vs actual | APE, APT | 🟢 LOW |
| F15 | Currency / FX Records | For international transactions | APE, MAH | 🟢 LOW |

### 1.3 Sales & Customer Data
| ID | Dataset | Required Fields | Entity | Priority |
|---|---|---|---|---|
| S01 | Customer Master | Customer ID, name, segment, region, credit terms | APE, APT, MAH | 🔴 HIGH |
| S02 | Product Master | Product IDs, categories, specs, pricing | APE, APT, MAH | 🔴 HIGH |
| S03 | Sales History | Min 12–24 months; order date, product, qty, value | APE, APT, MAH | 🔴 HIGH |
| S04 | Sales Orders | Order date, qty, value, status | APE, APT | 🔴 HIGH |
| S05 | Quotation Records | Quoted prices, customer enquiries | APE, APT | 🟡 MEDIUM |
| S06 | Sales Pipeline | Leads, opportunities, deal stages | APE | 🟡 MEDIUM |
| S07 | Customer Returns | Return qty, reasons | APE, APT, MAH | 🟡 MEDIUM |
| S08 | Customer Complaints | Dates, categories | APE, APT | 🟡 MEDIUM |
| S09 | Customer Retention | Repeat purchase, inactive flags | MAH | 🟡 MEDIUM |
| S10 | Sales Targets | Targets vs actual | APE, APT | 🟢 LOW |
| S11 | Salesperson Performance | Orders, conversions, revenue by rep | APE | 🟢 LOW |
| S12 | Credit Terms | Payment terms, credit limits by customer | APE, APT | 🟡 MEDIUM |

### 1.4 Inventory & Procurement
| ID | Dataset | Required Fields | Entity | Priority |
|---|---|---|---|---|
| I01 | Inventory Master | SKU, name, category, unit | APE, APT, MAH | 🔴 HIGH |
| I02–I03 | Opening / Closing Stock | Qty and value | APE | 🟡 MEDIUM |
| I04 | Stock Transactions | Receipts, issues, transfers, adjustments | APE | 🟡 MEDIUM |
| I05 | Purchase Orders | Ordered qty, cost, date | APE, APT | 🟡 MEDIUM |
| I06 | Supplier Master | Supplier ID, location, category | APE, APT | 🟡 MEDIUM |
| I07 | Supplier Lead Times | Order-to-delivery duration | APE | 🟡 MEDIUM |
| I08–I09 | Stockout / Valuation Records | Shortage dates, stock value | APE | 🟢 LOW |
| I10 | Reorder Levels | Existing reorder points, safety stock | APE | 🟢 LOW |
| I11–I12 | Damaged / Expiry Records | Damaged qty; mfg/expiry dates | MAH | 🟡 MEDIUM |
| I14 | Supplier Quality | Rejection rates, quality records | APE | 🟡 MEDIUM |

### 1.5 Manufacturing Data (APE / APT)
| ID | Dataset | Required Fields | Priority |
|---|---|---|---|
| M01 | Product Manufacturing Master | Product ID, model, specs | 🔴 HIGH |
| M02–M04 | Production Orders / Schedule / Output | Order ID, product, planned/actual qty, dates | 🟡 MEDIUM |
| M05–M06 | Raw Material Consumption / BOM | Material, qty, cost; BOM per product | 🟡 MEDIUM |
| M07 | Labour Records | Labour hours, production cost | 🟢 LOW |
| M08–M09 | Machine Records / Downtime | Machine ID; downtime duration and reasons | 🟡 MEDIUM |
| M10–M13 | Quality / Defect / Rework / Rejection | Inspection results, defect type, rework time | 🟡 MEDIUM |
| M14 | FAT Records | Factory Acceptance Test results | 🔴 HIGH — APE pilot relevant |
| M16 | Maintenance Records | Machine maintenance history | 🟡 MEDIUM |
| M17 | Energy Consumption | Electricity, steam, utility usage | 🟢 LOW |
| M18 | Production Capacity | Available vs utilised | 🟢 LOW |

### 1.6 Equipment Service & Predictive Maintenance (APE — PILOT FOCUS)
| ID | Dataset | Required Fields | Priority |
|---|---|---|---|
| PM01 | **Installed Base Register** | Unit ID, model type, chamber capacity, control type, client, region, install date, warranty end, AMC status | 🔴 CRITICAL |
| PM02 | **Equipment Model Master** | Model type, specs, expected cycle life | 🔴 HIGH |
| PM03 | **Installation Records** | Install date, SAT date, site conditions | 🔴 HIGH |
| PM04 | **Warranty Records** | Warranty start/end, terms, coverage | 🔴 HIGH |
| PM05 | **AMC Records** | Contract status, AMC revenue, renewal history | 🔴 HIGH |
| PM06 | **Service Tickets** | Ticket ID, unit ID, reported date, resolved date, failure mode, warranty claim flag, downtime hrs, engineer cost, parts cost, repeat visit flag | 🔴 CRITICAL |
| PM07 | **Failure Mode Records** | Failed component, root cause | 🔴 HIGH |
| PM08 | Downtime Records | Equipment downtime duration | 🔴 HIGH |
| PM09 | Repair Records | Repair activity, resolution | 🟡 MEDIUM |
| PM10 | Repeat Visit Records | Repeat service incidents | 🔴 HIGH |
| PM11 | Engineer Records | Technician time, travel expenses (TA/DA) | 🟡 MEDIUM |
| PM12 | **Spare Parts Usage** | Part SKU, category, qty replaced, cost, ticket ID | 🔴 HIGH |
| PM13 | Component Replacement History | Replacement dates, cumulative cycles | 🟡 MEDIUM |
| PM14 | **PLC Cycle Logs** | Unit ID, cycle timestamp, cycle type, peak temp, peak pressure, vacuum leak rate, come-up time, alarm codes | 🟡 MEDIUM — requires PLC export capability |
| PM15 | Equipment Cycle Count | Total operating cycles | 🟡 MEDIUM |
| PM16 | Maintenance Schedule | Planned vs actual preventive maintenance | 🟡 MEDIUM |
| PM17 | Healthy Operating Periods | Periods without failure (critical for ML) | 🟡 MEDIUM |
| PM18 | Failure Timestamps | Accurate occurrence dates/times | 🔴 HIGH |
| PM19 | Customer Site Conditions | Operating environment, water hardness, usage pattern | 🟢 LOW |
| PM20 | Service Contract Economics | AMC revenue vs actual servicing cost | 🔴 HIGH |

### 1.7 Pharma / Veterinary Specific (Mack Auraa)
| ID | Dataset | Priority |
|---|---|---|
| P01–P02 | Product Catalogue / Batch Master | 🔴 HIGH |
| P03–P06 | Manufacturing / Expiry / Quality / Rejection Records | 🟡 MEDIUM |
| P07–P10 | Distributor Master / Sales / Returns / Regional Demand | 🔴 HIGH |
| P13 | Raw Material Records | 🟡 MEDIUM |

### 1.8 Export & Trade Data
| ID | Dataset | Entity | Priority |
|---|---|---|---|
| E01–E04 | Export customer master, orders, shipping bills, shipment records | APE, MAH | 🟡 MEDIUM |
| E05–E08 | Freight invoices, customs, currency, exchange rates | APE, MAH | 🟡 MEDIUM |
| E11–E12 | Country-wise sales, shipment profitability | APE, MAH | 🟡 MEDIUM |

### 1.9 Technology & Infrastructure
| ID | Requirement | Priority |
|---|---|---|
| T01 | Accounting Software (Tally, SAP B1, Busy, other) | 🔴 CRITICAL |
| T02 | ERP name and modules | 🔴 CRITICAL |
| T04 | Existing Excel reporting templates | 🔴 HIGH |
| T07 | Data export capability (CSV / Excel / SQL / API) | 🔴 CRITICAL |
| T09 | PLC connectivity — can logs be exported? | 🔴 HIGH |
| T10 | Data storage (server / cloud / local) | 🟡 MEDIUM |
| T11 | Power BI environment / licensing | 🟡 MEDIUM |
| T15 | Data retention policy | 🟡 MEDIUM |

---

## Category 2 — Public Datasets (Available for Prototype)

| Dataset | Source URL | Use Case | Limitation |
|---|---|---|---|
| AI4I 2020 Predictive Maintenance Dataset | https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset | Benchmarking failure classification | Generic industrial — not autoclave-specific |
| NASA C-MAPSS Turbofan Degradation Data | https://data.nasa.gov/ | Remaining Useful Life (RUL) modelling prototype | Turbofan context — not autoclave |

> [!WARNING]
> These datasets support demonstration of analytical methods only. They cannot validate Aureole equipment failure patterns or service economics.

---

## Category 3 — Proposed Schemas (Designed; Not Yet Matched to Real Data)

Based on the original Gemini research and adapted for Aureole context:

### equipment_master
```sql
CREATE TABLE equipment_master (
    unit_id         VARCHAR(20) PRIMARY KEY,
    model_type      VARCHAR(60),   -- e.g. Horizontal Automatic, Vertical, ETO, PSG
    chamber_capacity_liters INT,
    control_type    VARCHAR(20),   -- PLC / Microprocessor / Manual
    client_segment  VARCHAR(30),   -- Pharma / Hospital / Research / Chemical
    region          VARCHAR(40),
    install_date    DATE,
    warranty_end_date DATE,
    amc_status      VARCHAR(20)    -- Active / Expired / None
);
```

### service_tickets
```sql
CREATE TABLE service_tickets (
    ticket_id           VARCHAR(20) PRIMARY KEY,
    unit_id             VARCHAR(20) REFERENCES equipment_master(unit_id),
    reported_date       DATE,
    resolved_date       DATE,
    failure_mode        VARCHAR(50), -- Gasket / Valve / Vacuum Pump / Sensor / PLC / Other
    is_warranty_claim   BOOLEAN,
    downtime_hours      NUMERIC(6,2),
    travel_cost_inr     NUMERIC(10,2),
    parts_cost_inr      NUMERIC(10,2),
    repeat_visit_flag   BOOLEAN
);
```

### plc_cycle_logs
```sql
CREATE TABLE plc_cycle_logs (
    log_id              BIGSERIAL PRIMARY KEY,
    unit_id             VARCHAR(20) REFERENCES equipment_master(unit_id),
    cycle_timestamp     TIMESTAMP,
    cycle_type          VARCHAR(30), -- Bowie-Dick / Porous / Liquid / Waste
    peak_temp_c         NUMERIC(5,2),
    peak_pressure_bar   NUMERIC(4,2),
    vacuum_leak_rate    NUMERIC(5,3), -- mbar/min; threshold: 1.3 per EN 285
    come_up_time_min    NUMERIC(5,2),
    alarm_code          VARCHAR(20)
);
```

### spare_parts_usage
```sql
CREATE TABLE spare_parts_usage (
    usage_id    BIGSERIAL PRIMARY KEY,
    ticket_id   VARCHAR(20) REFERENCES service_tickets(ticket_id),
    part_sku    VARCHAR(30),
    part_category VARCHAR(40), -- Gasket / Valve / Sensor / Pump / Electronics
    quantity    INT,
    unit_cost_inr NUMERIC(10,2),
    lead_time_days INT
);
```

> [!NOTE]
> These schemas are **PROPOSED** based on domain research. They must be validated against the actual data the company holds. Column names, data types, and relationships will change once real data is inspected.

---

## Category 4 — Synthetic Data (For Demonstration Only)

Synthetic data may be generated to demonstrate pipeline architecture and dashboard design. Must be clearly labelled "SYNTHETIC — NOT COMPANY DATA" on all outputs.

| Synthetic Dataset | Purpose | Generation Method |
|---|---|---|
| Synthetic equipment fleet (~500 units) | Service dashboard prototype | Python: domain-calibrated parameters (121°C/134°C cycles, INR costs, Nashik/Mumbai regions) |
| Synthetic service tickets (~2,000 rows) | MTBF/MTTR/FTFR KPI demonstration | Python: Weibull-distributed inter-failure times |
| Synthetic PLC cycle logs (~50,000 rows) | Sensor drift demonstration | Python: EWMA-based drift patterns before failure events |
| Synthetic spare parts usage | Demand forecasting demonstration | Python: Poisson-distributed consumption |

---

## Data Readiness Summary

| Cluster | Readiness | Blocker |
|---|---|---|
| Group & entity structure | LOW | Management confirmation needed |
| Finance & accounting | UNKNOWN | ERP/Tally access needed |
| Sales & customer | UNKNOWN | Access needed |
| Equipment service (PM01–PM06) | UNKNOWN | Most critical — confirm existence and format |
| PLC logs (PM14) | UNKNOWN | Requires PLC export capability confirmation |
| Manufacturing / QA | UNKNOWN | Access needed |
| Veterinary / Mack Auraa | UNKNOWN | Access needed |
| Public prototype datasets | ✅ AVAILABLE | UCI AI4I; NASA C-MAPSS |
| Synthetic data | ✅ GENERATABLE | Python scripts — after schema validation |
