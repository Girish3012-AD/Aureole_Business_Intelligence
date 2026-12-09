"""Canonical contracts, resource limits, containment boundaries, and governance rules for Batch 4 Slice 3.

Constants align 1:1 with:
- 03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql
- 02_Data_Readiness/Batch4_PM_Data_Request_Package.md
- 03_Database_Architecture/Stage_3B_Preparation/TEMPLATE_Dataset_Receipt_Register.xlsx
- AUD-01..AUD-07 Security Remediation Controls
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, FrozenSet, Pattern, Tuple

# Outcome statuses & CLI exit codes (deterministic)
OUTCOME_PASS_ZERO_PII = "PASS_ZERO_PII"
OUTCOME_FAIL_PII_REJECTED = "FAIL_PII_REJECTED"
OUTCOME_REJECTED_CONTRACT = "REJECTED_CONTRACT_OR_RECEIPT"

EXIT_PASS_ZERO_PII = 0
EXIT_PII_REJECTED = 2
EXIT_RECEIPT_OR_SCOPE_REJECTED = 3

# Authoritative filesystem containment & dual-mode governance (AUD-04, CF-07, CF-09)
REPO_ROOT: Path = Path(__file__).resolve().parents[2]
PERMITTED_FIXTURES_DIR: Path = REPO_ROOT / "scripts" / "ingestion" / "fixtures"
PROHIBITED_DATA_DIRS: Tuple[Path, ...] = (
    REPO_ROOT / "data" / "raw",
    REPO_ROOT / "data" / "staging",
    REPO_ROOT / "data" / "processed",
)

MODE_SYNTHETIC_FIXTURE = "SYNTHETIC_FIXTURE_ONLY"
MODE_STAGE3B_AUTHORIZED = "STAGE3B_AUTHORIZED"
MODE_INDEPENDENT_DEMO = "INDEPENDENT_DEMO"
ALL_GOVERNANCE_MODES: FrozenSet[str] = frozenset({
    MODE_SYNTHETIC_FIXTURE,
    MODE_STAGE3B_AUTHORIZED,
    MODE_INDEPENDENT_DEMO,
})
DATA_CLASSIFICATION_SYNTHETIC = "SYNTHETIC_FIXTURE"
DATA_CLASSIFICATION_STAGE3B = "ANONYMISED_STAGE3B_EXTRACT"
DATA_CLASSIFICATION_INDEPENDENT_DEMO = "SYNTHETIC_INDEPENDENT_DEMO"
DEMO_SYNTHETIC_CLASSIFICATIONS: FrozenSet[str] = frozenset({
    "SYNTHETIC",
    DATA_CLASSIFICATION_INDEPENDENT_DEMO,
})
DEMO_PLATFORM_DIR: Path = REPO_ROOT / "04_Independent_Demo_Platform"

# Resource limits to prevent memory exhaustion / zip bombs (AUD-06)
MAX_MANIFEST_BYTES: int = 256 * 1024                # 256 KiB JSON manifest limit
MAX_INPUT_FILE_BYTES: int = 10 * 1024 * 1024        # 10 MiB max payload file size
MAX_PDF_STREAM_BYTES: int = 2 * 1024 * 1024         # 2 MiB max per decompressed PDF stream
MAX_PDF_TOTAL_DECOMPRESSED_BYTES: int = 10 * 1024 * 1024  # 10 MiB total decompressed PDF streams
MAX_XLSX_TOTAL_DECOMPRESSED_BYTES: int = 20 * 1024 * 1024  # 20 MiB total decompressed XLSX XML entries
MAX_XLSX_ZIP_ENTRIES: int = 200                     # Maximum entries permitted inside an XLSX archive
MAX_ARCHIVE_EXPANSION_RATIO: int = 50               # Maximum decompression ratio for streams / ZIP members
MAX_EXTRACTED_TEXT_BYTES: int = 10 * 1024 * 1024    # 10 MiB total extracted text scan budget

# Approved Track 1 scope under DEC-022 / Gate 3 (AUD-01: 0 approved SCRs active)
APPROVED_TRACK1_DATASETS: FrozenSet[str] = frozenset({"PM01", "PM04", "PM05", "PM06"})
OPTIONAL_SCR_DATASETS: FrozenSet[str] = frozenset({"PM11", "PM12"})
SCR_AUTHORIZATION_ENABLED: bool = False  # Must remain False until an approved, governed SCR source is implemented

SUPPORTED_DATASET_FORMATS: Dict[str, FrozenSet[str]] = {
    "PM01": frozenset({"csv", "xlsx"}),
    "PM04": frozenset({"pdf", "txt", "xlsx", "csv"}),
    "PM05": frozenset({"csv", "xlsx"}),
    "PM06": frozenset({"csv", "xlsx"}),
}

# Isolated INDEPENDENT_DEMO scope (never activates real Track 1 SCR_AUTHORIZATION_ENABLED)
DEMO_ALL_DATASETS: FrozenSet[str] = APPROVED_TRACK1_DATASETS | OPTIONAL_SCR_DATASETS
DEMO_DATASET_FORMATS: Dict[str, FrozenSet[str]] = {
    **SUPPORTED_DATASET_FORMATS,
    "PM11": frozenset({"csv", "xlsx"}),
    "PM12": frozenset({"csv", "xlsx"}),
}
DEMO_AUTH_REF_RE: Pattern[str] = re.compile(r"^DEMO-[A-Z0-9_-]{4,115}$")
DEMO_FORBIDDEN_PROD_SOURCE_TAGS: FrozenSet[str] = frozenset({
    "APE_ERP_PROD",
    "APE_STAGE3B",
    "APE_ERP_STAGE3B",
    "PROD_EXTRACT",
    "REAL_APE_ERP",
})

DATASET_DISPLAY_IDS: Dict[str, str] = {
    "PM01": "PM01 / DS-APE-01",
    "PM04": "PM04 / DS-APE-03 (Doc)",
    "PM05": "PM05 / DS-APE-03",
    "PM06": "PM06 / DS-APE-02",
    "PM11": "PM11 / DS-APE-11 (REJECTED)",
    "PM12": "PM12 / DS-APE-12 (REJECTED)",
}

TARGET_ENTITY_CODE = "APE"

# SQL DDL regexes from 02_Staging_and_RBAC_Extensions.sql
BATCH_ID_RE: Pattern[str] = re.compile(r"^BATCH_[0-9]{8}_[0-9]{3,}$")
FILENAME_RE: Pattern[str] = re.compile(
    r"^(PM01|PM04|PM05|PM06|PM11|PM12)_BATCH_[0-9]{8}_[0-9]{3,}_[0-9a-f]{8}\.(csv|xlsx|pdf|txt)$"
)
SHA256_RE: Pattern[str] = re.compile(r"^[0-9a-f]{64}$")
MC06_REF_RE: Pattern[str] = re.compile(r"^[A-Z0-9][A-Z0-9_-]{3,119}$")
SOURCE_SYSTEM_TAG_RE: Pattern[str] = re.compile(r"^[A-Z0-9][A-Z0-9_]{2,59}$")
ISO_DATE_RE: Pattern[str] = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")

# ANON-01 & ANON-03 surrogate identifier regexes
CUSTOMER_SURROGATE_RE: Pattern[str] = re.compile(r"^CUST_[A-Za-z0-9_-]+$")
ENGINEER_SURROGATE_RE: Pattern[str] = re.compile(r"^ENG_[A-Za-z0-9_-]+$")

# ANON-02 direct-PII column keys (superset of v_forbidden_keys in SQL DDL)
FORBIDDEN_HEADER_KEYS: FrozenSet[str] = frozenset({
    "customer_name",
    "company_name",
    "client_name",
    "client",
    "cust_name",
    "engineer_name",
    "technician_name",
    "contact_name",
    "contact_person",
    "employee_name",
    "email",
    "e_mail",
    "email_id",
    "email_address",
    "phone",
    "phone_no",
    "phone_number",
    "mobile",
    "mobile_no",
    "mobile_number",
    "telephone",
    "contact_number",
    "address",
    "street",
    "street_address",
    "pincode",
    "pin_code",
    "postal_code",
    "zip",
    "gst",
    "gstin",
    "gst_no",
    "pan",
    "pan_no",
    "pan_number",
    "aadhaar",
    "bank_account",
    "bank_account_no",
    "account_number",
    "ifsc",
    "payroll_id",
    "employee_id",
    "emp_id",
})

# Columns whose values represent customer or engineer surrogate keys if present
CUSTOMER_KEY_COLUMNS: FrozenSet[str] = frozenset({"customer_id"})
ENGINEER_KEY_COLUMNS: FrozenSet[str] = frozenset({"engineer_id", "assigned_engineer", "technician_id"})
ENTITY_COLUMNS: FrozenSet[str] = frozenset({"entity", "entity_code", "target_entity_code", "company_code"})
GEO_OR_TEXT_COLUMNS: FrozenSet[str] = frozenset({
    "region",
    "state_or_country",
    "home_base_region",
    "resolution_summary",
    "exclusions_summary",
    "notes",
    "remarks",
    "location",
    "site_location",
})

# ANON-04 embedded PII patterns (aligned with fn_stg_quarantine_guards + Aadhaar/IFSC/PIN extensions)
EMAIL_PII_RE: Pattern[str] = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", re.IGNORECASE)
INDIAN_MOBILE_PII_RE: Pattern[str] = re.compile(r"(?<![0-9])(?:(?:\+91|91)[\s-]?)?[6-9][0-9]{9}(?![0-9])")
PAN_PII_RE: Pattern[str] = re.compile(r"(?<![A-Z0-9])[A-Z]{5}[0-9]{4}[A-Z](?![A-Z0-9])")
GSTIN_PII_RE: Pattern[str] = re.compile(r"(?<![A-Z0-9])[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z](?![A-Z0-9])")
AADHAAR_PII_RE: Pattern[str] = re.compile(
    r"(?<![0-9])[2-9][0-9]{3}[\s-][0-9]{4}[\s-][0-9]{4}(?![0-9])|(?<![0-9])[2-9][0-9]{11}(?![0-9])"
)
IFSC_PII_RE: Pattern[str] = re.compile(r"(?<![A-Z0-9])[A-Z]{4}0[A-Z0-9]{6}(?![A-Z0-9])")
PINCODE_PII_RE: Pattern[str] = re.compile(r"(?<![0-9])[1-9][0-9]{5}(?![0-9])")

PII_VALUE_DETECTORS: Tuple[Tuple[str, str, Pattern[str]], ...] = (
    ("ANON-04", "EMBEDDED_EMAIL", EMAIL_PII_RE),
    ("ANON-04", "EMBEDDED_INDIAN_MOBILE", INDIAN_MOBILE_PII_RE),
    ("ANON-04", "EMBEDDED_GSTIN", GSTIN_PII_RE),
    ("ANON-04", "EMBEDDED_PAN", PAN_PII_RE),
    ("ANON-04", "EMBEDDED_AADHAAR", AADHAAR_PII_RE),
    ("ANON-04", "EMBEDDED_IFSC", IFSC_PII_RE),
)

# ANON-05 / CP-04 non-APE sister/disputed entity tokens (Acronyms APT/MAH uppercase, allowing underscores as separators)
NON_APE_ENTITY_ACRONYM_RE: Pattern[str] = re.compile(r"(?<![A-Za-z0-9])(?:APT|MAH)(?![A-Za-z0-9])")
NON_APE_ENTITY_NAME_RE: Pattern[str] = re.compile(
    r"\b(?:AURAAZION|ADYUKTA(?:\s+FOODS)?|MACKEA(?:\s+PROTECH)?|HORUS(?:\s+INTERNATIONAL)?)\b",
    re.IGNORECASE,
)
NEGATED_ENTITY_CONTEXT_RE: Pattern[str] = re.compile(
    r"\b(?:exclud(?:e|ed|es|ing)|not\s+includ|outside|prohibit|only\s+APE|non-?APE)\b",
    re.IGNORECASE,
)

# 86 allowlisted field identifiers from v_allowed_field_ids in 02_Staging_and_RBAC_Extensions.sql
ALLOWED_SQL_FIELD_IDS: FrozenSet[str] = frozenset({
    "active_flag", "actual_lead_time_days", "allowance_inr", "amc_contract_id",
    "annual_fee_inr", "assigned_at", "assignment_id", "chamber_capacity_liters",
    "classification_status", "client_segment", "consumables_excluded", "contract_type",
    "contract_type_code", "control_type", "created_at", "criticality_tier",
    "customer_id", "dispatch_date", "display_name", "downtime_hours",
    "effective_from", "effective_to", "employment_type", "end_date",
    "engineer_id", "entitled_pm_visits", "exclusions_summary", "failure_mode",
    "failure_mode_code", "first_response_at", "first_time_fix_flag", "home_base_region",
    "install_date", "is_key_account", "is_warranty_claim", "is_warranty_covered",
    "labour_cost_inr", "labour_covered", "lifecycle_status", "line_cost_inr",
    "manufacturing_year", "model_type", "parent_ticket_id", "part_category",
    "part_category_code", "part_name", "part_sku", "parts_cost_inr",
    "parts_covered", "product_family", "quantity", "region",
    "renewal_status", "repeat_visit_flag", "replaced_at", "reported_at",
    "resolution_summary", "resolved_at", "sat_date", "segment_code",
    "severity", "site_arrival_at", "site_departure_at", "skill_tier",
    "standard_lead_time_days", "standard_unit_cost_inr", "standard_warranty_months", "start_date",
    "state_or_country", "ticket_id", "ticket_status", "ticket_type",
    "ticket_type_code", "travel_cost_inr", "travel_covered", "travel_distance_km",
    "unit_cost_inr", "unit_id", "uom", "updated_at",
    "usage_id", "visit_number", "visit_outcome", "warranty_end_date",
    "warranty_policy_id", "warranty_start_date",
})

# Safe non-PII diagnostic field labels permitted in JSON output (AUD-07)
SAFE_HEADER_LABELS: FrozenSet[str] = (
    ALLOWED_SQL_FIELD_IDS
    | FORBIDDEN_HEADER_KEYS
    | frozenset({
        "entity",
        "entity_code",
        "target_entity_code",
        "company_code",
        "assigned_engineer",
        "technician_id",
        "synthetic_label",
        "data_classification",
    })
)
REDACTED_HEADER_PLACEHOLDER = "[REDACTED_COLUMN_HEADER]"

# Exact mapping from forbidden/non-allowlisted column keys to SQL allowlisted fields for PII_BLOCK reports
FIELD_ALLOWLIST_FALLBACK: Dict[str, str] = {
    "customer_name": "customer_id",
    "company_name": "customer_id",
    "client_name": "customer_id",
    "client": "customer_id",
    "cust_name": "customer_id",
    "engineer_name": "engineer_id",
    "technician_name": "engineer_id",
    "employee_name": "engineer_id",
    "payroll_id": "engineer_id",
    "employee_id": "engineer_id",
    "emp_id": "engineer_id",
    "assigned_engineer": "engineer_id",
    "technician_id": "engineer_id",
    "address": "state_or_country",
    "street": "state_or_country",
    "street_address": "state_or_country",
    "pincode": "state_or_country",
    "pin_code": "state_or_country",
    "postal_code": "state_or_country",
    "zip": "state_or_country",
    "contact_name": "customer_id",
    "contact_person": "customer_id",
    "email": "resolution_summary",
    "e_mail": "resolution_summary",
    "email_id": "resolution_summary",
    "email_address": "resolution_summary",
    "phone": "resolution_summary",
    "phone_no": "resolution_summary",
    "phone_number": "resolution_summary",
    "mobile": "resolution_summary",
    "mobile_no": "resolution_summary",
    "mobile_number": "resolution_summary",
    "telephone": "resolution_summary",
    "contact_number": "resolution_summary",
    "gst": "resolution_summary",
    "gstin": "resolution_summary",
    "gst_no": "resolution_summary",
    "pan": "resolution_summary",
    "pan_no": "resolution_summary",
    "pan_number": "resolution_summary",
    "aadhaar": "resolution_summary",
    "bank_account": "resolution_summary",
    "bank_account_no": "resolution_summary",
    "account_number": "resolution_summary",
    "ifsc": "resolution_summary",
}

# Exact 15 columns of 03_Database_Architecture/Stage_3B_Preparation/TEMPLATE_Dataset_Receipt_Register.xlsx
RECEIPT_REGISTER_COLUMNS: Tuple[str, ...] = (
    "Batch ID",
    "Dataset ID (PMxx / DS-APE-xx)",
    "Entity",
    "Received Filename",
    "Format",
    "Source System (MC-03)",
    "Authorised By (MC-06)",
    "Received Date",
    "Row Count",
    "Column Count",
    "Anonymisation Verified (CP-02)?",
    "SHA-256 Checksum",
    "Storage Location (Restricted)",
    "Ingestion Status",
    "Notes",
)
