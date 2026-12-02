# [TEMPLATE] Stage 3B — Data Validation Results

**Status:** `TEMPLATE ONLY — DO NOT EXECUTE UNTIL STAGE 3B PREREQUISITES ARE MET`  
**PostgreSQL Target:** `aureole_ape_dev` (`PostgreSQL 15+`)  
**Schema Version Tested:** `<Updated_Database_Schema.sql vX.Y>`  
**Date:** `<YYYY-MM-DD>`  

---

## 1. PostgreSQL DDL & Load Test Results

| Test Case ID | Target Object / Rule | Test Description | Expected Outcome | Actual Outcome | Pass/Fail |
|---|---|---|---|---|---|
| `VAL-01` | `Database_Schema.sql` | Execute DDL on PostgreSQL 15+ | Clean creation of tables, triggers, views | `<Pending>` | `<PASS/FAIL>` |
| `VAL-02` | `ref_*` tables | Load confirmed `MC-02` categories | 100% source values mapped | `<Pending>` | `<PASS/FAIL>` |
| `VAL-03` | `equipment_master` | Load `PM01` sample (incl. `NULL install_date`) | Zero constraint rejections on valid fleet rows | `<Pending>` | `<PASS/FAIL>` |
| `VAL-04` | `service_tickets` | Load `PM06` sample (`unit_id` linked vs quarantined) | Linked rows load cleanly; orphans logged | `<Pending>` | `<PASS/FAIL>` |
| `VAL-05` | `v_ticket_cost_summary` | Reconcile sample ticket costs against source totals | Exact match; 0 double-counting | `<Pending>` | `<PASS/FAIL>` |
| `VAL-06` | `v_equipment_amc_status` | Compare `derived_amc_status` vs APE AMC register | 100% alignment with confirmed `MC-02` rules | `<Pending>` | `<PASS/FAIL>` |
| `VAL-07` | `trg_*_set_updated_at` | Execute cross-transaction `UPDATE` on mutable tables | `updated_at > created_at` | `<Pending>` | `<PASS/FAIL>` |

---

## 2. Sign-Off Readiness

- **Technical Validation Complete?:** `<YES/NO>`
- **Business Validation Complete (Sponsor Sign-Off)?:** `<YES/NO>`
