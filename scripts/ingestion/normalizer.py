"""Canonical ID Normalization, Case-Folded Collision Detection (CF-08),
VARCHAR(20) Width Guard (CF-01/CF-03), and PM06 Engineer Routing Policy (CF-05).

Implements Track 1 Stage 3B pre-load normalization and quarantine routing rules
without weakening or altering the SHA-locked baseline DDL.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, FrozenSet, List, Optional, Sequence, Set, Tuple

# Primary key columns per approved Track 1 dataset
DATASET_PK_COLUMN: Dict[str, str] = {
    "PM01": "unit_id",
    "PM04": "warranty_policy_id",
    "PM05": "amc_contract_id",
    "PM06": "ticket_id",
}

# Canonical ID fields requiring UPPER(TRIM(...)) normalization (CF-08)
CANONICAL_UPPER_ID_FIELDS: FrozenSet[str] = frozenset({
    "unit_id",
    "ticket_id",
    "parent_ticket_id",
    "amc_contract_id",
    "warranty_policy_id",
    "customer_id",
    "engineer_id",
    "failure_mode_code",
    "model_code",
    "serial_number",
})

# Strict DDL v2.0 VARCHAR width ceilings (CF-01, CF-02, CF-03, CF-05)
DDL_VARCHAR_WIDTH_LIMITS: Dict[str, int] = {
    "customer_id": 20,
    "warranty_policy_id": 20,
    "engineer_id": 20,
    "unit_id": 30,
    "ticket_id": 30,
    "parent_ticket_id": 30,
    "amc_contract_id": 30,
    "severity": 30,
    "ticket_status": 30,
    "status": 30,
    "control_type": 30,
    "lifecycle_status": 30,
    "renewal_status": 30,
    "product_family": 40,
    "ticket_type": 40,
    "contract_type": 40,
    "region": 50,
    "model_code": 50,
    "serial_number": 50,
    "model_type": 60,
    "failure_mode": 60,
    "state_or_country": 60,
}

CUSTOMER_ID_RE = re.compile(r"^CUST_[A-Z0-9_-]{1,15}$")
ENGINEER_ID_RE = re.compile(r"^ENG_[A-Z0-9_-]{1,16}$")

# CF-05 PM06 engineer_id routing options
ENGINEER_POLICY_OPT_C3_EXCLUDE = "OPT_C3_EXCLUDE"
ENGINEER_POLICY_OPT_C1_ASSIGNMENT = "OPT_C1_ASSIGNMENT_SYNTHESIS"
ENGINEER_POLICY_OPT_C2_DIRECT = "OPT_C2_DIRECT_COLUMN"
VALID_ENGINEER_POLICIES: FrozenSet[str] = frozenset({
    ENGINEER_POLICY_OPT_C3_EXCLUDE,
    ENGINEER_POLICY_OPT_C1_ASSIGNMENT,
    ENGINEER_POLICY_OPT_C2_DIRECT,
})


@dataclass(frozen=True)
class QuarantineRecord:
    """Represents a row rejected into staging.dq_quarantine with non-PII diagnostic metadata."""

    dataset_id: str
    row_number: int
    record_key: Optional[str]
    quarantine_reason: str  # SCHEMA_VIOLATION, FK_ORPHAN, CHECK_FAILURE, DUPLICATE_KEY, FORMAT_ERROR, PII_BLOCK
    violation_code: str
    violation_details: str
    diagnostic_payload: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "dataset_id": self.dataset_id,
            "row_number": self.row_number,
            "record_key": self.record_key,
            "quarantine_reason": self.quarantine_reason,
            "violation_code": self.violation_code,
            "violation_details": self.violation_details,
            "diagnostic_payload": self.diagnostic_payload,
        }


@dataclass
class NormalizationBatchResult:
    """Result of normalizing and validating a dataset batch prior to staging/core load."""

    dataset_id: str
    engineer_policy: str
    total_input_rows: int
    accepted_rows: List[Dict[str, Any]] = field(default_factory=list)
    synthesized_assignments: List[Dict[str, Any]] = field(default_factory=list)
    quarantined_rows: List[QuarantineRecord] = field(default_factory=list)
    normalized_keys: Set[str] = field(default_factory=set)

    @property
    def mass_balance_ok(self) -> bool:
        return self.total_input_rows == (len(self.accepted_rows) + len(self.quarantined_rows))


def normalize_identifier(value: Any, *, uppercase: bool = True) -> str:
    """Applies canonical TRIM and optional UPPER normalization (CF-08)."""
    if value is None:
        return ""
    cleaned = str(value).strip()
    return cleaned.upper() if uppercase else cleaned


def normalize_and_validate_rows(
    dataset_id: str,
    rows: Sequence[Dict[str, Any]],
    *,
    existing_canonical_keys: Optional[Set[str]] = None,
    known_unit_ids: Optional[Set[str]] = None,
    engineer_policy: str = ENGINEER_POLICY_OPT_C3_EXCLUDE,
) -> NormalizationBatchResult:
    """Normalizes a batch of records for PM01/PM04/PM05/PM06 and enforces CF-01..CF-08.

    - Canonicalizes IDs with UPPER(TRIM(...)).
    - Detects intra-batch and cross-batch case-folded PK collisions (CF-08).
    - Enforces DDL v2.0 VARCHAR(20)/VARCHAR(30)/VARCHAR(50) width ceilings (CF-01, CF-02, CF-03).
    - Applies configurable PM06.engineer_id routing policy (CF-05: Opt C3 default exclude vs Opt C1/C2).
    - Enforces FK integrity against known_unit_ids when provided.
    """
    if dataset_id not in DATASET_PK_COLUMN:
        raise ValueError(f"Unsupported dataset_id for normalizer: {dataset_id}")
    if engineer_policy not in VALID_ENGINEER_POLICIES:
        raise ValueError(f"Invalid engineer_policy '{engineer_policy}'. Must be one of {sorted(VALID_ENGINEER_POLICIES)}")

    pk_col = DATASET_PK_COLUMN[dataset_id]
    seen_ci: Set[str] = {k.strip().upper() for k in (existing_canonical_keys or set()) if k}
    canonical_units: Optional[Set[str]] = (
        {u.strip().upper() for u in known_unit_ids if u} if known_unit_ids is not None else None
    )

    result = NormalizationBatchResult(
        dataset_id=dataset_id,
        engineer_policy=engineer_policy,
        total_input_rows=len(rows),
    )

    for idx, raw_row in enumerate(rows, start=1):
        norm_row: Dict[str, Any] = {}
        for col, val in raw_row.items():
            col_clean = str(col).strip()
            if val is None:
                norm_row[col_clean] = ""
            elif col_clean in CANONICAL_UPPER_ID_FIELDS:
                norm_row[col_clean] = normalize_identifier(val, uppercase=True)
            else:
                norm_row[col_clean] = str(val).strip()

        raw_pk = raw_row.get(pk_col)
        canonical_pk = norm_row.get(pk_col, "")

        # 1. Primary key presence check
        if not canonical_pk:
            result.quarantined_rows.append(
                QuarantineRecord(
                    dataset_id=dataset_id,
                    row_number=idx,
                    record_key=None,
                    quarantine_reason="SCHEMA_VIOLATION",
                    violation_code="MISSING_PRIMARY_KEY",
                    violation_details=f"Primary key '{pk_col}' is null or empty after trimming",
                    diagnostic_payload={"field": pk_col, "row_number": idx},
                )
            )
            continue

        # 2. DDL VARCHAR width limits check (CF-01, CF-02, CF-03)
        width_violation: Optional[Tuple[str, int, int]] = None
        for field_name, max_len in DDL_VARCHAR_WIDTH_LIMITS.items():
            if field_name in norm_row and norm_row[field_name]:
                actual_len = len(str(norm_row[field_name]))
                if actual_len > max_len:
                    width_violation = (field_name, actual_len, max_len)
                    break

        if width_violation is not None:
            f_name, actual_l, max_l = width_violation
            result.quarantined_rows.append(
                QuarantineRecord(
                    dataset_id=dataset_id,
                    row_number=idx,
                    record_key=canonical_pk[:100],
                    quarantine_reason="FORMAT_ERROR",
                    violation_code="CF01_CF03_VARCHAR_WIDTH_OVERFLOW",
                    violation_details=(
                        f"Field '{f_name}' length ({actual_l}) exceeds DDL VARCHAR({max_l}) ceiling"
                    ),
                    diagnostic_payload={
                        "field": f_name,
                        "actual_length": actual_l,
                        "max_allowed_length": max_l,
                    },
                )
            )
            continue

        # 3. Token pattern check for customer_id & engineer_id (CF-01)
        cust_id = norm_row.get("customer_id", "")
        if cust_id and not CUSTOMER_ID_RE.match(cust_id):
            result.quarantined_rows.append(
                QuarantineRecord(
                    dataset_id=dataset_id,
                    row_number=idx,
                    record_key=canonical_pk,
                    quarantine_reason="FORMAT_ERROR",
                    violation_code="CF01_INVALID_CUSTOMER_ID_TOKEN",
                    violation_details="customer_id must match ^CUST_[A-Z0-9_]{1,15}$ (max 20 chars)",
                    diagnostic_payload={"field": "customer_id", "length": len(cust_id)},
                )
            )
            continue

        eng_id = norm_row.get("engineer_id", "")
        if eng_id and not ENGINEER_ID_RE.match(eng_id):
            result.quarantined_rows.append(
                QuarantineRecord(
                    dataset_id=dataset_id,
                    row_number=idx,
                    record_key=canonical_pk,
                    quarantine_reason="FORMAT_ERROR",
                    violation_code="CF05_INVALID_ENGINEER_ID_TOKEN",
                    violation_details="engineer_id must match ^ENG_[A-Z0-9_]{1,16}$ (max 20 chars)",
                    diagnostic_payload={"field": "engineer_id", "length": len(eng_id)},
                )
            )
            continue

        # 4. Case-folded PK collision detection (CF-08)
        if canonical_pk in seen_ci:
            result.quarantined_rows.append(
                QuarantineRecord(
                    dataset_id=dataset_id,
                    row_number=idx,
                    record_key=canonical_pk,
                    quarantine_reason="DUPLICATE_KEY",
                    violation_code="CF08_CASE_FOLDED_PK_COLLISION",
                    violation_details=(
                        f"Case-folded primary key '{canonical_pk}' (raw='{str(raw_pk).strip()}') "
                        f"collides with an existing or earlier batch record"
                    ),
                    diagnostic_payload={
                        "pk_column": pk_col,
                        "canonical_key": canonical_pk,
                        "case_folded": str(raw_pk).strip() != canonical_pk,
                    },
                )
            )
            continue

        # 5. Foreign key check against equipment_master (unit_id) for PM04, PM05, PM06
        if dataset_id in ("PM04", "PM05", "PM06") and canonical_units is not None:
            u_id = norm_row.get("unit_id", "")
            if not u_id or u_id not in canonical_units:
                result.quarantined_rows.append(
                    QuarantineRecord(
                        dataset_id=dataset_id,
                        row_number=idx,
                        record_key=canonical_pk,
                        quarantine_reason="FK_ORPHAN",
                        violation_code="ORPHAN_UNIT_ID_FK",
                        violation_details=(
                            f"Referenced unit_id '{u_id}' does not exist in ape_service.equipment_master"
                        ),
                        diagnostic_payload={"fk_column": "unit_id", "referenced_unit_id": u_id},
                    )
                )
                continue

        # 6. CF-05 PM06 engineer_id routing policy
        if dataset_id == "PM06":
            extracted_eng = norm_row.get("engineer_id", "")
            if engineer_policy == ENGINEER_POLICY_OPT_C3_EXCLUDE:
                # Default DDL v2.0 behavior: exclude engineer_id from ape_service.service_tickets target row
                norm_row.pop("engineer_id", None)
                if extracted_eng:
                    norm_row["_audit_retained_engineer_id"] = extracted_eng
            elif engineer_policy == ENGINEER_POLICY_OPT_C1_ASSIGNMENT:
                # Opt C1: exclude from service_tickets and synthesize visit_number=1 in service_assignments
                norm_row.pop("engineer_id", None)
                if extracted_eng:
                    result.synthesized_assignments.append({
                        "assignment_id": f"ASN-{canonical_pk}"[:20],
                        "ticket_id": canonical_pk,
                        "engineer_id": extracted_eng,
                        "visit_number": 1,
                        "assigned_at": norm_row.get("reported_at") or norm_row.get("opened_date") or "",
                        "visit_outcome": "RESOLVED" if norm_row.get("first_time_fix", "").lower() in ("true", "1", "yes") else "FOLLOW_UP_REQUIRED",
                    })
            elif engineer_policy == ENGINEER_POLICY_OPT_C2_DIRECT:
                # Opt C2: keep engineer_id directly on service_tickets (requires SCR DDL extension)
                pass

        seen_ci.add(canonical_pk)
        result.normalized_keys.add(canonical_pk)
        result.accepted_rows.append(norm_row)

    return result
