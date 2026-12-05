# AureoleBI Pre-Ingestion Export Receipt & PII Gatekeeper CLI (`scripts/ingestion/`)

- **Batch / Slice:** Batch 4 — Slice 3 (`DEC-022`: `APPROVED SCOPE — IN PROGRESS`)
- **Governance Guardrail:** Strictly `SYNTHETIC_FIXTURE` validation contained inside `D:\AureoleBI\scripts\ingestion\fixtures` (`0` real company extracts; `MC-01`–`MC-06` `PENDING`; `Stage 3B` `BLOCKED`).

## Security Controls & Scope Enforcement (`AUD-01`–`AUD-07`)

- **Track 1 Scope Only (`AUD-01`, `AUD-03`):** Strictly `PM01`, `PM04`, `PM05`, `PM06`. Both `PM11` and `PM12` are unconditionally rejected across CLI and `scan_file_for_pii` public Python APIs regardless of any `--approved-scr` value (`0` governed approved SCR sources exist). Out-of-scope (`M01`–`M18`, `I01`–`I14`) datasets are always blocked.
- **Filesystem Containment (`AUD-04`):** Both `--base-dir` (required on all commands, including `scan-pii`) and `--manifest` must reside inside `D:\AureoleBI\scripts\ingestion\fixtures` with zero symlinks or Windows NTFS junctions across any path component or ancestor before resolution. Access to `data/raw`, `data/staging`, and `data/processed` is explicitly blocked.
- **Single-Read Immutable Buffer (`AUD-05`):** `gatekeep` reads and SHA-256-hashes the payload once into a bounded byte buffer and passes those exact bytes directly to the PII scanner without reopening the file on disk.
- **Fail-Closed Scanners & Resource Caps (`AUD-02`, `AUD-06`):** Enforces explicit limits (`MAX_MANIFEST_BYTES=256KiB`, `MAX_INPUT_FILE_BYTES=10MiB`, `MAX_PDF_STREAM_BYTES=2MiB`, `MAX_PDF_TOTAL_DECOMPRESSED_BYTES=10MiB`, `MAX_XLSX_TOTAL_DECOMPRESSED_BYTES=20MiB`, `MAX_ARCHIVE_EXPANSION_RATIO=50`, `MAX_EXTRACTED_TEXT_BYTES=10MiB`). Rejects unsupported PDF filters (`/LZWDecode`, `/ASCII85Decode`, etc.), encrypted PDFs, opaque hex encodings, XLSX macros/embeddings/drawings, and scans XLSX formulas, cached values, comments, hyperlinks, sheet names, defined names, and metadata.
- **Zero PII Leakage (`AUD-07`):** Redacts untrusted column headers (`[REDACTED_COLUMN_HEADER]`) in JSON output, maps `sql_quarantine_payload` strictly to SQL allowlisted fields, and returns sanitized deterministic JSON on exceptions with empty `stderr`.

## Deterministic Outcomes & Exit Codes

- `0`: `PASS_ZERO_PII` (manifest/receipt verified and `0` ANON/CP violations detected)
- `2`: `FAIL_PII_REJECTED` (`ANON-01`..`ANON-05`, `CP-02`, `CP-04`, unsupported format/filter, corrupt archive, or resource-limit rejection)
- `3`: `REJECTED_CONTRACT_OR_RECEIPT` (receipt, checksum, Track 1 scope, `--approved-scr`, `SYNTHETIC_FIXTURE`, path-containment, or internal error rejection)

## Usage Examples (Synthetic Fixtures Only)

```powershell
python -m scripts.ingestion.gatekeeper_cli gatekeep --manifest scripts/ingestion/fixtures/clean/PM01_manifest.json --base-dir scripts/ingestion/fixtures
python -m scripts.ingestion.gatekeeper_cli gatekeep --manifest scripts/ingestion/fixtures/negative/PM06_pii_manifest.json --base-dir scripts/ingestion/fixtures
python -m scripts.ingestion.gatekeeper_cli gatekeep --manifest scripts/ingestion/fixtures/negative/PM11_unapproved_manifest.json --base-dir scripts/ingestion/fixtures
python -m pytest -v -p no:cacheprovider scripts/ingestion/tests/test_gatekeeper_cli.py
```
