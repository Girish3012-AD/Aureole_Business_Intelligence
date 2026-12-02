# Decision Log (Track 2 — Synthetic Development Sandbox)

| ID | Decision | Reason |
|---|---|---|
| D1 | Rebuild rather than recover | Earlier cloud workspace and original requirements document unavailable |
| D2 | 20 areas taken from continuation prompt §5 | Original requirements doc missing |
| D3 | Fictional packaging-machinery model (`Series A Packer..Conveyor`) | Sandbox-only placeholder; **NOT** authoritative APE autoclaves/PSGs (`DEC-016`) |
| D4 | Test DB = SQLite; PostgreSQL DDL written separately | No PostgreSQL 15/16 server available; PG remains unverified (`ISS-3A-03`) |
| D5 | Raw defects limited to recoverable kinds + invalid references | Enables exact reconciliation vs canonical |
| D6 | Only one ML model built | Others lack signal/justification on synthetic data |
| D7 | Pushed to `origin/main` as `AureoleBI_Project_Handover/` | Track 2 isolated from Track 1 root directories (`DEC-016`) |
| D8 | Remediate `v_equipment_coverage`, `fn_audit()`, multi-contract AMC + upsert ETL, fresh-clone tests (`15/15`), quarantine count (`38`), `Data_Dictionary.xlsx`, and ROI labelling | Dual-track audit remediation (`DEC-017`); v1 originals preserved in `archive/v1_pre_remediation/` |
