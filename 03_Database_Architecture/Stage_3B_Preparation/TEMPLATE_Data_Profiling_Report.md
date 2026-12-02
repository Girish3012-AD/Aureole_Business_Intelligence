# [TEMPLATE] Stage 3B — Data Profiling Report

**Status:** `TEMPLATE ONLY — DO NOT EXECUTE UNTIL STAGE 3B PREREQUISITES ARE MET`  
**Receipt Batch ID:** `<BATCH_YYYYMMDD_001>`  
**Dataset ID(s) Profiled:** `<e.g., PM01, PM06, PM04, PM05>`  
**Profiled By:** `<Name>` | **Date:** `<YYYY-MM-DD>`  

---

## 1. Source File Inventory & Anonymisation Check

| Dataset ID | Filename | Source System (`MC-03`) | Row Count | Column Count | PII Check Passed (`CP-02`)? | SHA-256 Prefix |
|---|---|---|---|---|---|---|
| `PM01` | `<filename>` | `<Tally/ERP/Excel>` | `<count>` | `<count>` | `<YES/NO>` | `<hash>` |

---

## 2. Schema & Column-Level Profile

For each inspected file, record observed column types, formats, null %, distinct counts, and sample value patterns (anonymised only):

| Source Column | Inferred Type | Null Count / % | Distinct Count | Observed Format / Values (Anonymised) | Notes |
|---|---|---|---|---|---|
| `<col_1>` | `<text/date/numeric>` | `<0 / 0%>` | `<n>` | `<e.g., DD/MM/YYYY>` | `<notes>` |

---

## 3. Cross-Dataset Linkage & Grain Check

- **Unique `unit_id` count in `PM01`:** `<n>` (duplicates found: `<n>`)
- **Service tickets in `PM06` with valid `unit_id` match in `PM01`:** `<n / total (%)>`
- **Unmatched / orphan `ticket_id` rows:** `<n>` — root cause (`<missing serial, typo, legacy unit>`)
- **AMC contracts in `PM05` matching `PM01` `unit_id`:** `<n / total (%)>`

---

## 4. Category & Vocabulary Discovery (`ISS-3A-02` Validation)

- **Observed `client_segment` values:** `<list actual values>`
- **Observed `ticket_type` values:** `<list actual values>`
- **Observed `failure_mode` / fault categories:** `<list actual values>`
- **Observed `contract_type` & `renewal_status` values:** `<list actual values>`
- **Observed `control_type` & `lifecycle_status` values:** `<list actual values>`
