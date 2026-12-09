"""Pre-Ingestion Export Receipt & PII Gatekeeper package (Batch 4, Slice 3).

Authorised under DEC-022 for synthetic-fixture validation prior to Stage 3B execution.
Restricts dataset scope strictly to Track 1 approved datasets (PM01, PM04, PM05, PM06)
and rejects PM11/PM12 unconditionally until an authoritative SCR approval source is implemented.
"""

from .contracts import (
    ALLOWED_SQL_FIELD_IDS,
    APPROVED_TRACK1_DATASETS,
    DATA_CLASSIFICATION_INDEPENDENT_DEMO,
    EXIT_PASS_ZERO_PII,
    EXIT_PII_REJECTED,
    EXIT_RECEIPT_OR_SCOPE_REJECTED,
    MODE_INDEPENDENT_DEMO,
    MODE_STAGE3B_AUTHORIZED,
    MODE_SYNTHETIC_FIXTURE,
    OPTIONAL_SCR_DATASETS,
    OUTCOME_FAIL_PII_REJECTED,
    OUTCOME_PASS_ZERO_PII,
    OUTCOME_REJECTED_CONTRACT,
    PERMITTED_FIXTURES_DIR,
    RECEIPT_REGISTER_COLUMNS,
)
from .pii_scanner import PiiScanResult, scan_file_for_pii
from .receipt_verifier import ReceiptValidationResult, compute_sha256, verify_receipt_manifest

__all__ = [
    "ALLOWED_SQL_FIELD_IDS",
    "APPROVED_TRACK1_DATASETS",
    "DATA_CLASSIFICATION_INDEPENDENT_DEMO",
    "EXIT_PASS_ZERO_PII",
    "EXIT_PII_REJECTED",
    "EXIT_RECEIPT_OR_SCOPE_REJECTED",
    "MODE_INDEPENDENT_DEMO",
    "MODE_STAGE3B_AUTHORIZED",
    "MODE_SYNTHETIC_FIXTURE",
    "OPTIONAL_SCR_DATASETS",
    "OUTCOME_FAIL_PII_REJECTED",
    "OUTCOME_PASS_ZERO_PII",
    "OUTCOME_REJECTED_CONTRACT",
    "PERMITTED_FIXTURES_DIR",
    "PiiScanResult",
    "RECEIPT_REGISTER_COLUMNS",
    "ReceiptValidationResult",
    "compute_sha256",
    "scan_file_for_pii",
    "verify_receipt_manifest",
]
