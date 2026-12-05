# Workstream B — Remediation Options, Trade-Offs & Approval Requirements

**Classification:** `WORKSTREAM B — FINDINGS VERIFICATION AND REMEDIATION PLANNING`  
**Governance Guardrail:** This document evaluates technical alternatives objectively. **No remediation option requiring owner, architecture, or security approval is selected or implemented here.**

---

## 1. Approval Requirement Categorization Matrix

| Finding ID | Changes Requiring Schema Approval (`SCR` / Architecture) | Changes Requiring Data-Owner Approval (`MC-06` / Ops Head) | Changes Requiring Scope Change Request (`SCR` / `MC-04`) | Changes Requiring Security Review (`CP-01..04`) | Solvable via Documentation Only? |
|---|---|---|---|---|---|
| `CF-01` (`customer_id` `30` vs `20`) | If widening DDL `20 -> 30` | Confirm offline `CUST_*` surrogate ID max length `<=20` | No (if staying `<=20`) | No | **Yes**, ONLY if `MC-06` confirms all IDs `<=20` chars (spec prose edit `30 -> 20`). |
| `CF-02` (`region` `40` vs `50`) | No (DDL already `50`) | No | No | No | **Yes** (`PM01` spec `40 -> 50` in `REM-TECH-02` errata cycle). |
| `CF-03` (`warranty_policy_id` `30` vs `20`) | If widening DDL `20 -> 30` | Confirm/short-code `PM04` `WPOL_*` IDs `<=20` | No | No | **Yes**, ONLY if `PM04` extraction assigns `<=20` char IDs (`PM01` `30 -> 20` doc sync). Also fix attribution vs `PM05`. |
| `CF-04` (`severity` `20` vs `30`) | No (DDL already `30`) | No | No | No | **Yes** (`PM06` spec `20 -> 30` in `REM-TECH-02` errata cycle). |
| `CF-05` (`PM06` inline `engineer_id`) | **Yes** (either add column, route to `service_assignments`, or grant `ape_bi_reader` `SELECT` + check `20` vs `30`) | **Yes** (`MC-02`/`MC-03`: confirm whether `PM06` tracks engineer IDs and timestamps inline vs `PM11`) | **Yes** (if populating `PM11`-tagged `service_assignments`/`engineer_reference` or authorizing `PM11` inline expansion under Gate 3) | **Yes** (`ANON-03` + BI role visibility review) | **No** (unless Data Owner confirms inline `engineer_id` is explicitly out-of-scope / excluded). |
| `CF-06` (`PM04` `.docx` & scanned PDF gap) | **Yes** (if adding `.docx` to `chk_stg_batch_filename_fmt` / `FILENAME_RE`) | **Yes** (confirm actual `PM04` delivery format `.docx` vs `.pdf`/`.xlsx`) | No | **Yes** (bounded XML `.docx` sanitization or OCR policy review) | **Partially** — docs-only (`Template E` requiring `.pdf` FlateDecode / `.txt` / `.xlsx` matrix) ONLY if APE agrees never to deliver `.docx`/scanned PDFs. |
| `CF-07` (Gatekeeper fixture lock vs `data/raw/`) | Possibly (if `chk_stg_batch_rawpath_fmt` convention changes from `'data/raw/...'`) | **Yes** (`MC-06` approved transfer channel) | **Yes** (transition Slice 3 synthetic tool -> Stage 3B production/stage runner) | **Yes (Critical)** (landing zone ACLs, anti-traversal, NTFS junctions, `SYNTHETIC_ONLY_GUARD` split, zero-Git PII) | **No** (requires controlled Python/architecture upgrade when Stage 3B unblocks). |
| `CF-08` (`TRIM(UPPER(unit_id))` canonicalization) | **Recommended** (optional `UNIQUE ((UPPER(TRIM(unit_id))))` functional index + trigger/`CHECK`) | **Yes** (collision resolution policy: reject vs auto-normalize & conflict tie-break) | No (enforces existing `VR-EQP-01` & `ISS-3A-02`) | No | **No** (`TEMPLATE!MAP-046` + repository staging ETL code required). |
| `CF-09` (`MC-06` syntactic check vs approval) | No (syntax check already matches) | **Yes** (`MC-01`–`MC-06` formal sign-offs + custody) | No | **Yes** (authentic release-ref lookup registry for live ingestion) | Wait until `MC-01`–`MC-06` signed; live Stage 3B will add allowlist check. |
| `CF-10` (Slice 2 `staging.*` doc/DDL split) | **Yes** (`SCR` to merge `02_Staging_and_RBAC_Extensions.sql` into `v3.0` when unfrozen) | No | **Yes** (`EXT-01`/`EXT-02` promotion & unfreezing `07` / `DD` protected hashes) | **Yes** (preserve exact RBAC `0`-`PUBLIC` grants & `DRIFT_ABORT` invariants) | **Partially** (short term: runbook ordering `1 -> 2`; long term: schema promotion + DD/ERD/`07` sync). |

---

## 2. Detailed Alternative Remediation Options & Multi-Criteria Trade-Off Comparison

### 2.1 `CF-01` & `CF-03`: Surrogate/Policy ID Width Mismatch (`customer_id`, `warranty_policy_id`)
- **Option W1 (Docs-Only Alignment to DDL `VARCHAR(20)`):** Update `PM01`, `PM05`, and `Batch4_PM_Data_Request_Package.md` (`L43, L46, L104`) from `VARCHAR(30)` to `VARCHAR(20)` during `REM-TECH-02`, and instruct `MC-06` / `PM04` extraction (`Step 7`) to issue `<=20` char IDs (`CUST_0001..`, `WPOL_001..`).
- **Option W2 (DDL Widening to `VARCHAR(30)` via `SCR`):** Alter `customer_reference`, `equipment_master`, `amc_contracts`, and `warranty_reference` to `VARCHAR(30)` in Stage 3B `Updated_Database_Schema.sql v3.0`, syncing `Data_Dictionary.xlsx`, `ERD`, and `07`.

| Criterion | Option W1 (Docs to `VARCHAR(20)`) | Option W2 (Widen DDL to `VARCHAR(30)` via `SCR`) |
|---|---|---|
| Data integrity | Enforces compact standardized surrogate format; requires length check in pre-load staging | Accommodates legacy/descriptive document policy codes up to `30` chars |
| Backward compatibility | **Preserves `10/10` frozen hashes & `Database_Schema.sql v2.0` verbatim** | Breaks `Database_Schema.sql v2.0` freeze; requires new `v3.0` + Slice 2 re-verification (`DRIFT_ABORT` awareness) |
| Database / Ingestion impact | Zero SQL/index/view impact | PK/FK alter across `4` tables + cascading FK columns + DD/ERD/07 sync |
| Security / Governance | Docs-only; needs `MC-06` confirmation IDs fit `<=20` | Requires formal `SCR`, Architecture & Sponsor approval, & PG `16.14` regression |
| Operational complexity / Maintenance | Very low; simple explicit guideline in `Template B/D/E` | Low ongoing, medium one-time migration coordination |
| **Recommendation** | **Recommended default if `MC-06`/`PM04` confirm `<=20` chars.** | **Use only if real `PM04`/`MC-06` IDs empirically exceed `20` chars.** |

*(Likewise, for **`CF-02` (`region` `40` vs `50`)** and **`CF-04` (`severity` `20` vs `30`)**: DDL already exceeds spec prose, so aligning the spec markdown files to DDL `50` and `30` in `REM-TECH-02` is the sole sensible, zero-risk documentation fix.)*

---

### 2.2 `CF-05`: Handling Inline `PM06.engineer_id` Under `PM11` Exclusion
Evaluating all four architectural paths strictly without choosing unilaterally:

| Alternative | Data Integrity | Backward Compat | DB & Ingestion Impact | Security & Governance | Testing Effort & Complexity |
|---|---|---|---|---|---|
| **Opt C1: Route inline `PM06.engineer_id` -> `engineer_reference` + `service_assignments` (`visit_number=1`, `assigned_at := COALESCE(first_response_at, reported_at)`)** | Preserves engineer attribution & matches `PM06:L36` intent; requires `engineer_id <=20` (`VARCHAR(20)`) & explicit timestamp derivation rule (`MC-02`) | Uses existing Stage 3A DDL (`service_assignments` / `engineer_reference`) untouched | Moderate ETL normalization + upsert logic; requires adding `ape_bi_reader` `SELECT` grant on `service_assignments`/`engineer_reference` | Requires **explicit `SCR` / Gate 3 clarification** (populates tables tagged `PM11`); `ANON-03` already active | High (unit + FK + `v_ticket_cost_summary` double-counting check + BI RBAC) |
| **Opt C2: Retain in Controlled Staging Only (`staging` raw-mapped audit or Stage 4 hold)** | Avoids premature insertion into `PM11` tables; preserves lineage cleanly (`0` silent drops) | Keeps `ape_service` DDL & `02_Staging_and_RBAC_Extensions.sql` untouched | Requires staging holding column/table if queryable (otherwise not queryable by BI) | Respects Gate 3 strict `PM11` exclusion; `ANON-03` enforces `^ENG_*` | Medium (staging schema check + replay) |
| **Opt C3: Exclude `engineer_id` from Stage 3B `PM06` Extraction with Written Justification** | Zero partial/synthetic timestamp guessing (`assigned_at`); clean `1:1` alignment with `service_tickets` (`21` cols) | Zero DDL, RBAC, or Slice 4 impact; matches `Batch4_PM_Data_Request_Package.md` excluding `PM11` | Update `PM06` spec & Request Package to remove `engineer_id` until `PM11` `SCR` | Strongest Gate 3 `CP-03` minimization compliance | Low (docs + ETL verify) |
| **Opt C4: Add Nullable `engineer_id VARCHAR(20)` on `service_tickets` (`SCR` Schema Extension)** | Simpler flat fact schema (`1` row/`ticket_id`), loses multi-visit normalization unless child table later syncs | Modifies `Database_Schema.sql v2.0` (`21 -> 22` cols), `Data_Dictionary.xlsx`, `ERD`, `07`, Slice 2 grants/allowlist | High cross-artifact refactor (Slice 2 `DRIFT_ABORT` if `v2.0` table/cols change!) | Requires `SCR`, Architecture approval, `MC-02` confirmation | Very high across all 5 QA suites |

- **Advisory Guidance (Owner Decision Required):** Do not silently discard `engineer_id` in production (`Workstream A` defect). Present **Opt C3** (clean Stage 3B exclusion pending `PM11` `SCR`) vs **Opt C1** (governed `SCR` + `MC-02` `assigned_at`/`engineer_id VARCHAR(20)` routing + `ape_bi_reader` grant) to Management Sponsor & APE Service Head at `MC-02`/`MC-06`.

---

### 2.3 `CF-06`: `PM04` Formats (`.docx` & Scanned PDFs vs Slice 3 Gatekeeper)
- **Option F1 (Document Delivery Standardization — Zero Code Change):** Clarify in `PM04_Warranty_Document_Extraction_Checklist.md`, `Batch4_PM_Data_Request_Package.md`, and `Template E` that `PM04` deliverables must be provided as text-layer `.pdf` (`FlateDecode`), UTF-8 `.txt`, or structured redacted `.xlsx`/`.csv` summary matrix (or converted/redacted by Data Owner before submission).
- **Option F2 (Add Bounded `.docx` XML Scanner + Widen Regexes via `SCR` & Security Audit):** Extend `contracts.SUPPORTED_DATASET_FORMATS["PM04"]`, `FILENAME_RE`, `02_Staging_and_RBAC_Extensions.sql` (`chk_stg_batch_filename_fmt` / `rawpath`), and `pii_scanner.py` with a safe ZIP/XML `.docx` parser blocking macros/embeddings/DOCTYPE (`AUD-02` parity). Note: scanned image-only PDFs still cannot be verified without offline OCR + Data Owner textual transcription.
- **Trade-Off:** **Opt F1** preserves security boundaries (`0` parser attack surface, `0` Slice 2 SQL `DRIFT_ABORT`), whereas **Opt F2** reduces Data Owner conversion friction if `.docx` boilerplate is standard at APE. Decide based on `MC-03` / `MC-06` response.

---

### 2.4 `CF-07`: Live Stage 3B Landing Architecture vs Slice 3 Fixture Containment Lock
*(Must NOT weaken existing fixture containment while Stage 3B is `BLOCKED`.)*
- **Option L1 (Explicit Authorized Out-of-Repo Landing Mode via Governed Config Profile — Recommended Future Design):**
  - Keep default `gatekeeper_cli.py` mode as `SYNTHETIC_FIXTURE_ONLY` locked to `scripts/ingestion/fixtures/`.
  - For authorized Stage 3B execution (only after `Gates 1–5, 7–10` clear), introduce an explicit, separately audited runtime mode (`--profile stage3b-authorized` or environment-configured `AUREOLE_STAGE3B_LANDING_ROOT` pointing outside the Git working tree, e.g., dedicated read-only service-account directory ACL-locked on host, **never** inside tracked repo or `data/raw` inside Git), keeping: (1) full ancestor symlink/NTFS junction rejection (`_assert_no_links_in_chain`), (2) POSIX relpath containment, (3) `O_NOFOLLOW`/single-read TOCTOU-safe hashing, (4) strict allowlist of verified landing directory, (5) verified non-placeholder `mc06_release_ref`, and (6) immutable audit logging of operator + SHA-256 + mode! Align `Stage_3B_Ingestion_Workflow.md` Steps 1 & 4 + `chk_stg_batch_rawpath_fmt` naming/relpath policy consistently.
- **Option L2 (Allow Project-Local Git-Ignored `data/raw/` Only After Code & Security Unlock):** Remove `data/raw` from `PROHIBITED_DATA_DIRS` and redirect `PERMITTED_ROOT` to `D:\AureoleBI\data\raw` under service-account ACLs once real Stage 3B starts. High operational risk of accidental Git leakage (`CP-02`) even with `.gitignore`, and breaks multi-environment portability.
- **Trade-Off:** **Opt L1** maximizes security isolation (zero chance real PII enters `D:\AureoleBI\` repo tree) while preserving clean compatibility with `AUD-04`/`AUD-05` security guarantees; requires Security + Architecture + `MC-06` transfer-channel sign-off.

---

### 2.5 `CF-08`: Identifier Canonicalization (`TRIM(UPPER(unit_id))`) & Collision Handling
- **Option N1 (Staging Canonicalization + Intra/Cross-Batch Collision Reject + Optional Functional Unique Index via `SCR` — Recommended Technical Design, Pending Owner Rule):**
  1. Fix `TEMPLATE_Source_to_Target_Mapping.xlsx` (`MAP-046`, `MAP-052`, `MAP-062`, `MAP-063`, `MAP-079`, `MAP-080`, `MAP-081`) from `"TRIM whitespace"` to explicit canonical `"TRIM & UPPER"` normalization + collision rule.
  2. Implement generic pre-load staging canonicalization checking **intra-batch** collisions (`"eq_syn_0002"` + `" EQ_SYN_0002 "` in the same delivery) AND cross-batch lookups (`PM05`/`PM06` -> normalized `equipment_master`).
  3. Require **Data Owner rule (`MC-06`)** on whether colliding case/whitespace duplicates with identical keys should be **(a) auto-merged/normalized**, **(b) quarantined (`VR-EQP-01` both rows quarantined for Data Owner review — safest for ambiguity)**, or **(c) fail-batch**.
  4. Optionally add `CREATE UNIQUE INDEX uq_equip_unit_canonical ON ape_service.equipment_master (UPPER(TRIM(unit_id)))` + `CHECK (unit_id = UPPER(TRIM(unit_id)))` in `Updated_Database_Schema.sql v3.0` (`SCR`) so the database enforces invariant protection directly.
- **Option N2 (Auto-Clean Silent Uppercase in ETL Only Without Collision Halt):** Overwrites duplicate last-row-wins (`ON CONFLICT`) silently — **REJECTED/UNSAFE** because conflicting attributes (`model_type`, `customer_id`) across case-colliding rows would silently corrupt asset records without audit trace!

---

### 2.6 `CF-09` & `CF-10`: Governance Release Verification & Slice 2 Consolidation
- **`CF-09` Live Stage 3B Enhancement:** Keep `MC06_REF_RE` syntactic guard intact now; at live Stage 3B go-live, require `gatekeeper_cli` to cross-check `mc06_release_ref` against an approved `mc06_authorizations.json` / database registry populated from signed `Template F` releases (so fake syntactic strings like `FAKE_REF_9999` cannot pass real-mode intake).
- **`CF-10` Two-Phase Governance Sync:**
  - **Now (Freeze Intact):** Add zero edits to protected `07`/`Database_Schema.sql`; keep `Stage_3B_Execution_Procedure.md` / `Stage_3B_Readiness_Checklist.md` referencing sequential execution `Database_Schema.sql -> 02_Staging_and_RBAC_Extensions.sql` (`Gate 8`).
  - **At Stage 3B `Updated_*` Unfreeze (`SCR`):** Consolidate `staging.*` + `3` RBAC roles into `Updated_Database_Schema.sql v3.0` (or formally retire `PROPOSED_SCHEMA_EXTENSION` tag in updated `07!ALN-17`, `Data_Dictionary.xlsx`, and `Database_ERD.mmd` together under full QA re-verification).
