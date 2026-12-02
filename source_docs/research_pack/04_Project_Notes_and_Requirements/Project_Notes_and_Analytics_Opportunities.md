# Project Notes and Analytics Opportunities
**Source basis:** Prior ChatGPT project discussions and the uploaded Gemini research file. This is a consolidated working note, not a company-approved scope.

## 1. Project objective

Develop a practical Aureole business intelligence and data science initiative that:
- Understands each in-scope business and its workflows.
- Identifies measurable operational and financial opportunities.
- Assesses available data and data readiness.
- Builds a group-level BI layer only if management authorises cross-entity reporting.
- Builds company-specific analytics pilots based on evidence and available data.
- Produces a management proposal and realistic implementation roadmap.

## 2. Candidate analytics opportunities

| Business / vertical | Candidate opportunity | Data likely required | Status |
|---|---|---|---|
| Group-wide (if authorised) | Executive BI / company-wise performance | Sales, purchases, P&L, AR/AP, inventory, entity master | Proposed; no internal data supplied |
| Aureole Process Equipment | Installed-fleet service, warranty and AMC analytics | Installed base, service tickets, warranty, AMC, spare usage | Researched concept; internal data unavailable |
| Aureole Process Equipment | Predictive maintenance from PLC cycle data | Time-stamped PLC logs, alarms, maintenance/failure history | Proposed; requires adequate linked histories |
| Aureole Process Equipment | Factory acceptance testing / quality analytics | QA sheets, FAT records, test outcomes, rework | Proposed; internal data unavailable |
| Aureole Process Equipment | BOM and material-cost variance | BOM, purchase orders, vendor quotes, job costing | Proposed; internal data unavailable |
| Aureole Pharma Tech | Stability chamber performance / service analytics | Equipment register, calibration, temperature/humidity logs, service records | Proposed; validate data availability |
| Mack Auraa | Demand, distributor, batch and expiry analytics | Product, batch, sales, distributor, returns, expiry | Preliminary; verify operations and data |
| Food/agri business | Procurement, commodity price, inventory and spoilage analytics | Commodity purchases, supplier, grade, stock, sales, spoilage | Preliminary; verify business model |
| Export/trade entity | Shipment landed-cost and export profitability | Orders, freight, customs, currency, shipment and payment data | Preliminary; entity and operations unverified |

## 3. Recommended initial pilot

The most developed candidate from existing research is:

**Aureole Process Equipment: Installed-Fleet Predictive Maintenance, Warranty Cost Control and AMC Optimization.**

Start with service-ticket and installed-base analytics before attempting predictive ML or live PLC integration.

Suggested sequence:
1. Validate installed equipment register and service history.
2. Build service and warranty KPIs in SQL/Power BI.
3. Analyse failure modes, repeat visits, downtime and service cost.
4. Check whether sufficient time-stamped PLC data can be linked to known failure events.
5. Establish a simple rules/statistical baseline.
6. Only then evaluate predictive modelling.

Do not claim that the company currently has the failure modes or cost problems hypothesised in the Gemini research. Confirm them through interviews and data.

## 4. Candidate source datasets for a prototype

- UCI AI4I 2020 Predictive Maintenance dataset: https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset
- NASA C-MAPSS turbofan degradation data: https://data.nasa.gov/

These are generic industrial benchmarks, not autoclave-specific datasets. They can support demonstration of analytical methods but cannot validate Aureole equipment failure prediction.

Synthetic autoclave-like data may be used for UI and pipeline demonstrations, clearly labelled synthetic. Do not represent synthetic data as company data.

## 5. Internal data request checklist

### Group and company structure
- Complete in-scope legal entity list.
- Ownership and management relationships.
- Company-wise locations, business activities and departments.
- Management sponsor and data owners.

### Finance and commercial
- Anonymised sales and purchase register samples.
- Receivables and payables ageing.
- Expense and cost-centre extracts.
- Inventory valuation and stock movement.
- Intercompany transaction policy, if consolidation is in scope.

### Manufacturing and quality
- Product master and BOM.
- Production orders and output.
- Material consumption and labour.
- Machine downtime and maintenance.
- Quality inspection, FAT, rejection and rework records.

### Process Equipment service pilot
- Installed Base Register (ideally 3–5 years).
- Service and warranty logs.
- AMC contract and renewal history.
- Spare-parts master and usage.
- Anonymised PLC cycle exports from a small number of customer units, if available.
- Failure and replacement timestamps.

### Pharma Tech pilot
- Equipment register.
- Calibration and validation records.
- Temperature/humidity monitoring logs.
- Service and complaint records.
- Product/model master.

## 6. Data and confidentiality principles

- Begin with anonymised samples, not full database access.
- Obtain written permission before processing company or customer data.
- Keep each legal entity's data segregated unless authorised otherwise.
- Apply role-based access and row-level security where appropriate.
- Do not upload confidential customer, patient, employee, financial or operational data to external AI services without approval.
- Keep a data dictionary, provenance, refresh frequency and owner for every dataset.

## 7. Prioritisation criteria

Score each opportunity on:
- Business impact
- Data availability
- Data quality
- Implementation feasibility
- Time to first useful result
- Management sponsorship
- Risk / compliance
- Ability to measure baseline and outcome

Avoid selecting a machine-learning project simply because it sounds impressive. A well-built KPI dashboard that changes a purchasing or service decision is more valuable than a model nobody can operationalise.

## 8. Proposed 90-day sequence

**Days 1–15: Research and business understanding**
- Verify entities and portfolio.
- Interview stakeholders.
- Map processes and reporting.
- Build evidence register and data inventory.

**Days 16–30: Data readiness and pilot definition**
- Inspect anonymised sample data.
- Create data dictionary and quality report.
- Select one pilot with a named business owner and measurable baseline.

**Days 31–60: Prototype**
- Build the approved data model.
- Develop SQL KPIs and Power BI report.
- Add statistical/ML work only if data supports it.

**Days 61–90: Validation and management review**
- Validate findings with process owners.
- Compare results against baseline.
- Document limitations, expected value and production requirements.
- Present next-phase roadmap.

This is a proposed planning framework, not a commitment or a forecast of delivery outcomes.
