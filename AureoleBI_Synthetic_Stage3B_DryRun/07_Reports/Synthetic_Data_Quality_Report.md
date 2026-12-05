# [SYNTHETIC DRY-RUN] Stage 3B — Data Quality Report

**Classification:** `WORKSTREAM A — SYNTHETIC STAGE 3B DRY RUN`

| Dimension | Dataset(s) | Metric / Rule Checked | Observed Result | Severity | Finding |
|---|---|---|---|---|---|
| **Completeness** | `PM01` | `% rows missing install_date` (`VR-EQP-04`, `DEC-009`) | `20/120 (16.67%)` | `Info` | Accepted into `equipment_master` cleanly (`NULL install_date` preserved). |
| **Referential Integrity** | `PM06`, `PM05`, `PM01` | Orphan FKs (`VR-TKT-02`, `VR-AMC-01`, `DEF-007/008/009`) | `7/7` orphan FK rows caught (`23503`) | `Critical` | Quarantined cleanly into `staging.dq_quarantine`. |
| **Uniqueness** | `PM01`, `PM05`, `PM06` | Duplicate PKs & canonical `TRIM(UPPER)` (`DEF-005/006`) | `4/4` duplicate keys caught | `High` | `CF-08` staging canonicalization caught `' eq_syn_0002 '`. |
| **Chronological Validity** | `PM01`, `PM04`, `PM05`, `PM06` | Inverted & invalid dates (`DEF-010`..`DEF-013`) | `9/9` date errors caught (`23514`/parser) | `High` | Quarantined without corrupting `ape_service`. |
| **Cost Consistency** | `PM06` | `v_ticket_cost_summary` vs CSV source totals (`VR-TKT-08`) | Delta `0.00` INR (`1567543.68` INR) | `Pass` | Exact arithmetic match (`0.00` discrepancy). |
| **AMC Overlaps** | `PM05` | `has_overlapping_active_contracts = TRUE` (`VR-AMC-04`) | `2` units (`EQ_SYN_0001`, `EQ_SYN_0002`) | `Warning` | Surfaced accurately via `v_equipment_amc_status`. |
| **Privacy (`CP-02`)** | All | Clean vs adversarial PII detection (`DEF-025`..`033`) | `24/24` clean PASS; `100%` adversarial PII rejected | `Blocker` | Slice 3 blocked every email, mobile, PAN, GSTIN, Aadhaar, IFSC, PIN, and non-APE entity leak. |

## Quarantine Distribution in `staging.dq_quarantine`
- **Severity Counts:** `{'ERROR': 34, 'PII_BLOCK': 1, 'WARNING': 3}`
