# [TEMPLATE] Stage 3B — Schema Change Request (SCR)

**Status:** `TEMPLATE ONLY — USE IN STAGE 3B WHEN REAL SAMPLE DATA REQUIRES SCHEMA UPDATES`  
**SCR ID:** `<SCR-3B-001>`  
**Date:** `<YYYY-MM-DD>`  
**Requested By:** `<Data Architect / Engineer>`  
**Approved By:** `<Management Sponsor / Data Owner>`  

---

## 1. Change Summary

- **Affected Table(s) / View(s):** `<e.g., equipment_master, v_equipment_amc_status>`
- **Driver / Evidence:** `<Cite exact Stage 3B Data Profiling finding or MC-02/MC-03 confirmation>`
- **Change Classification:** `<Add Column | Modify Type/Nullability | Add Reference Code | Modify View Logic | Remove Unused Object>`

---

## 2. Proposed SQL Modification

```sql
-- Paste exact ALTER TABLE / CREATE OR REPLACE VIEW migration snippet here
```

---

## 3. Impact Assessment

| Area | Impact Description | Action Required |
|---|---|---|
| **Data Dictionary** | `<Columns/rules to update in Updated_Data_Dictionary.xlsx>` | `<Update>` |
| **Validation Rules** | `<Adjustments to Data_Validation_Rules.md>` | `<Update>` |
| **BI / KPI Definitions** | `<Impact on Stage 5 KPIs>` | `<Review with Sponsor>` |
| **Backward Compatibility** | `<Migration notes for existing dev fixtures>` | `<Document>` |
