# [TEMPLATE] Stage 3B — Data Quality Report

**Status:** `TEMPLATE ONLY — DO NOT EXECUTE UNTIL STAGE 3B PREREQUISITES ARE MET`  
**Batch ID:** `<BATCH_YYYYMMDD_001>`  
**Date:** `<YYYY-MM-DD>`  

---

## 1. Executive Data Quality Scorecard

| Dimension | Dataset(s) | Metric / Rule Checked | Observed Result | Severity | Remediation Plan (Stage 4) |
|---|---|---|---|---|---|
| **Completeness** | `PM01` | `% rows missing install_date` (`VR-EQP-04`) | `<x%>` | `<Info/Warn>` | `<Retain in fleet count; exclude from age KPIs>` |
| **Referential Integrity** | `PM06` -> `PM01` | `% tickets missing valid unit_id` (`VR-TKT-02`) | `<x%>` | `<Critical/Warn>` | `<Quarantine orphans; reconcile with Service Head>` |
| **Uniqueness** | `PM01`, `PM06` | Duplicate `unit_id` / `ticket_id` count | `<n>` | `<High>` | `<Deduplicate rule>` |
| **Chronological Validity** | `PM01`, `PM06` | `resolved_at < reported_at` or `install_date < dispatch_date` | `<n>` | `<High>` | `<Quarantine/correct>` |
| **Cost Consistency** | `PM06`, `PM11`, `PM12` | Header vs child cost variances (`VR-TKT-08`) | `<n>` | `<Medium>` | `<Apply v_ticket_cost_summary precedence>` |
| **AMC Overlaps** | `PM05` | `has_overlapping_active_contracts = TRUE` (`VR-AMC-04`) | `<n>` | `<Medium>` | `<Review with Service/Accounts>` |
| **Privacy (`CP-02`)** | All | Residual customer/engineer PII detected | `<0 / n>` | `<Blocker>` | `<Reject & re-anonymise at source>` |

---

## 2. Quarantine & Exception Summary

Document exact counts of records quarantined vs. accepted without exposing confidential client/employee identifiers.
