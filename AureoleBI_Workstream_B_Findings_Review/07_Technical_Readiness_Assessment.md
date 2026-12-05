# Workstream B — Technical Readiness Assessment (Separated from Governance)

**Classification:** `WORKSTREAM B — FINDINGS VERIFICATION AND REMEDIATION PLANNING`  
**Audit Basis:** Verified Track 1 source code, SQL schemas, Slice 3 gatekeeper tests, Workstream A synthetic execution logs, and Workstream B source audit findings (`CF-01`–`CF-10`).  
**Important:** Technical readiness measures engineering capability on synthetic/dev environments ONLY and does **not** override or unblock governance gates (`stage_3b = BLOCKED`).

---

## 1. Component-by-Component Technical Readiness Scorecard

| Domain Evaluated | Current Status | Evidence Summary | Key Gaps / Pre-Live Prerequisites |
|---|---|---|---|
| **1. Schema Compatibility (`ape_service v2.0` + `Slice 2`)** | `READY FOR DEV / STAGE 3B PROFILING` | `14` base tables (`130` cols), `16` FKs, `38` CHECKs, `15` indexes, `4` triggers, `2` views (`PostgreSQL 16.14 PASS`) + `2` `staging.*` tables validated cleanly together in `PG 16.14`. | Spec width harmonization (`CF-01`, `CF-03`), explicit `02_Staging_and_RBAC_Extensions.sql` provisioning order (`CF-10`), and any `MC-02` `SCR` adjustments discovered in real samples. |
| **2. Source Specification Compatibility (`PM01`/`PM04`/`PM05`/`PM06`)** | `PARTIAL — SPEC SYNC PENDING` | Core structures align; `DEC-009` nullable `install_date` validated (`20/120` in WA). | Spec width mismatches (`CF-01`..`04`), inline `PM06.engineer_id` ambiguity (`CF-05`), and `.docx`/scanned PDF gap on `PM04` (`CF-06`). |
| **3. Field Mapping Completeness (`TEMPLATE` & `07`)** | `PARTIAL — TEMPLATE SKELETON READY` | All `130` base target cols exist in `TEMPLATE_Source_to_Target_Mapping.xlsx` & `07!FLD-001..174`. | Source-system columns (`Col E`) remain placeholders pending `MC-03` & real samples (`Gate 6`); `MAP-046` omits `UPPER()` (`CF-08`); `PM06.engineer_id` maps only to blocked `PM11` (`CF-05`). |
| **4. Identifier Normalization (`VR-EQP-01`)** | `REQUIRES FIX BEFORE LIVE STAGE 3B` | `Database_Schema.sql` PKs use binary equality with non-blank CHECK only; `TRIM(UPPER)` only existed ad-hoc in WA script. | Fix `MAP-046`, build generic repo staging `TRIM(UPPER)` normalizer + intra/cross-batch collision detection (`CF-08`), confirm owner tie-break rule (`MC-06`), optionally enforce DB functional unique index. |
| **5. PII & Scope Controls (`ANON-01..05`, `CP-01..04`)** | `TECHNICAL CONTROLS STRONG` | Slice 3 `62/62 pytest` + WA `24/24` clean + `100%` adversarial PII/scope rejection (`PM11`/`PM12` blocked even with `--approved-scr`). | Add bounded `.docx` scanning or standardize `PM04` accepted formats (`CF-06`); ensure offline key-custody sign-off (`MC-06`). |
| **6. File Landing Architecture (`gatekeeper_cli.py`)** | `BLOCKED FOR LIVE INGESTION BY DESIGN` | Intentional Slice 3 `SYNTHETIC_FIXTURE_ONLY` lock to `scripts/ingestion/fixtures/` + `PROHIBITED_DATA_DIRS` prevents unapproved repo ingestion today (`CF-07`). | Must engineer & security-approve an isolated authorized Stage 3B landing profile (`Opt L1`, external ACL landing dir + registry-backed `MC-06` check `CF-09`) **before** real `PM01`/`04`/`05`/`06` files are processed. |
| **7. Database Permissions & Least-Privilege RBAC** | `DEV VALIDATED / SHARED PROD PENDING` | `ape_ddl_owner`, `ape_etl_writer`, `ape_bi_reader` (`0` `PUBLIC` grants) verified in Slice 2 + WA PG (`42501` denial tested on `ape_bi_reader`). | `Gate 8`: provision login roles/credentials via `.env`/secret manager (`CP-01`) in target Stage 3B/prod instance; decide `ape_bi_reader` `SELECT` on `service_assignments` if `CF-05 Opt C1` selected. |
| **8. Audit Logging (`staging.ingestion_batch_log` & `dq_quarantine`)** | `VALIDATED (SLICE 2)` | Lifecycle trigger state machine (`RECEIVED -> DRY_RUN_PASS -> COMMITTED`), 6-key `PII_BLOCK` JSONB validation, and `DELETE` lock verified cleanly in PG `16.14`. | Consolidate/document `02_Staging_and_RBAC_Extensions.sql` deployment dependency (`CF-10`) and implement Stage 3B/4 ETL wrapper in tracked `scripts/` repo. |
| **9. Reconciliation & Views** | `VALIDATED (SYNTHETIC ZERO VARIANCE)` | `v_ticket_cost_summary` (`0.00` INR variance against `1,567,543.68` INR source) & `v_equipment_amc_status` (`2` overlap alerts `VR-AMC-04`) verified on synthetic data. | Calibrate against real APE financial/GST rules (`OQ-14`), AMC grace periods (`MC-02`), and warranty triggers (`PM04`). |
| **10. Rollback & Idempotency** | `VALIDATED (SYNTHETIC PASS)` | `BEGIN..ROLLBACK` (`0` residual rows), `INSERT..ON CONFLICT DO UPDATE` (`0` Pass 2 inserts), `updated_at > created_at`, and Slice 2 `IDENTICAL_RERUN` all verified in WA PG. | Build transactional batch-level `ROLLED_BACK` automation in production Track 1 Stage 4 ETL wrapper (`Stage_3B_Ingestion_Workflow.md §2`). |
| **11. Regression Coverage** | `PARTIAL (SYNTHETIC COVERED; REMEDIATIONS PLANNED)` | Repo has `178` PM QA, `148+11` Slice 4 QA, `91` Batch 3 QA, and `62` Slice 3 `pytest`. | Workstream A omitted `CF-02`/`03`/`04` length boundaries, intra-batch `CF-08`, and `CF-06` `.docx`; `30` `PLANNED` tests (`REG-001`–`REG-030`) defined for execution post-fix. |

---

## 2. Overall Technical Readiness Verdict

- **Synthetic / Pre-Stage 3B Technical Readiness:** **CAPABLE FOR ISOLATED TESTING** — core PG `16.14` schema, staging/RBAC SQL, and Slice 3 PII scanner work cleanly on controlled synthetic fixtures.
- **Production / Live Stage 3B Execution Readiness:** **NOT READY YET** (`REQUIRES TECHNICAL REMEDIATION + OWNER DECISIONS ON CF-05, CF-06, CF-07, CF-08`, plus creation of a tracked Stage 3B/4 ETL loader implementing `Step 6`–`Step 12` cleanly without bypassing Slice 3 security).
