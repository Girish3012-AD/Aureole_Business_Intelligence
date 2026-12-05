# Batch 4 Slice 3 Synthetic Fixture Corpus

- **Classification:** `SYNTHETIC_FIXTURE` ONLY (zero real company extracts, zero real customers, zero real engineers).
- **Governance:** Authorised under `DEC-022` for testing `scripts/ingestion/` receipt verification and Zero-PII (`ANON-01`..`ANON-05`) scanning.
- **Stage 3B Guardrail:** `MC-01`–`MC-06` remain `PENDING`; `Stage 3B` remains `BLOCKED`.
- **Contents:**
  - `clean/`: Compliant `PM01` (CSV), `PM04` (redacted TXT & FlateDecode PDF), `PM05` (XLSX), and `PM06` (CSV) fixtures expected to yield `PASS_ZERO_PII`.
  - `negative/`: Controlled negative synthetic fixtures:
    - `PM06_pii_manifest.json` (`ANON-03`/`ANON-04` synthetic cell PII)
    - `PM11_unapproved_manifest.json` (`PM11` default scope rejection)
    - `PM04_lzw_filter_manifest.json` (unsupported PDF `/LZWDecode` filter fail-closed regression)
    - `PM04_hex_pii_manifest.json` (PDF hex-encoded PII regression)
    - `PM05_multi_surface_pii_manifest.json` (XLSX formula, comment, hyperlink, sheet title, defined name, footer, and creator metadata synthetic PII regression)
