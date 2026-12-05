# [SYNTHETIC DRY-RUN] Stage 3B — Data Validation Results

**Classification:** `WORKSTREAM A — SYNTHETIC STAGE 3B DRY RUN`
**PostgreSQL Target Tested:** `PostgreSQL 16.14 on x86_64-pc-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit` (ephemeral loopback container `aureole_ape_pg16_dryrun`, destroyed post-test)
**Schema Version Tested:** `Database_Schema.sql v2.0` + `02_Staging_and_RBAC_Extensions.sql` (Slice 2)

| Test Case ID | Target Object / Rule | Expected Outcome | Actual Outcome | Pass/Fail |
|---|---|---|---|---|
| `VAL-01` | `Database_Schema.sql` + Slice 2 SQL | Clean creation & `IDENTICAL_RERUN` guard | `14` `ape_service` + `2` `staging` tables; `3` roles; `IDENTICAL_RERUN` notice | `PASS` |
| `VAL-02` | `ref_*` tables & unmapped fallback | 100% mapped / `'UNCLASSIFIED'` fallback logged | `DEF-019` & `DEF-019B` logged `WARNING` & mapped `'UNCLASSIFIED'` | `PASS` |
| `VAL-03` | `equipment_master` | Load 120 rows incl. `20` `NULL install_date` | Loaded `120` rows (`20` `NULL install_date`); `0` rejections | `PASS` |
| `VAL-04` | `service_tickets` | Load 180 valid rows & quarantine orphans | Loaded `180` (`10` children); `DEF-009` quarantined | `PASS` |
| `VAL-05` | `v_ticket_cost_summary` | Exact reconciliation (`0.00` variance) | CSV `1567543.68` == View `1567543.68` (delta `0.00`) | `PASS` |
| `VAL-06` | `v_equipment_amc_status` | Derive statuses + flag active overlaps | `120` units evaluated; `2` active overlap flags (`VR-AMC-04`) | `PASS` |
| `VAL-07` | `trg_*_set_updated_at` | `updated_at > created_at` on Pass 2 update | `120/120` rows updated with `updated_at > created_at` | `PASS` |

## Sign-Off Readiness (Track 1 Governance Unchanged)
- **Synthetic Technical Dry Run Complete?:** `YES`
- **Real Stage 3B Business Validation Complete (Sponsor Sign-Off)?:** `NO — BLOCKED (MC-01..MC-06 PENDING; 0 real APE files received)`
