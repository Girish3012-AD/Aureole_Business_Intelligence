"""Canonical ID Normalization, Case-Folded Collision Detection (CF-08),
VARCHAR(20) Width Guard (CF-01/CF-03), and PM06 Engineer Routing Policy (CF-05).

Implements Track 1 Stage 3B pre-load normalization and quarantine routing rules
without weakening or altering the SHA-locked baseline DDL.
"""

from __future__ import annotations

import datetime as dt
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

DEMO_OPTIONAL_PK_COLUMN: Dict[str, str] = {
    "PM11": "assignment_id",
    "PM12": "usage_id",
}

# Authoritative reference table codes from Database_Schema.sql v2.0
VALID_CLIENT_SEGMENTS: FrozenSet[str] = frozenset({
    "UNCLASSIFIED", "Pharma", "Biotech", "Hospital", "Research", "Chemical", "Other",
})
VALID_AMC_CONTRACT_TYPES: FrozenSet[str] = frozenset({
    "UNCLASSIFIED", "Comprehensive", "Non-Comprehensive", "Calibration_Only", "Other",
})
VALID_TICKET_TYPES: FrozenSet[str] = frozenset({
    "UNCLASSIFIED", "Breakdown", "Preventive_Maintenance", "Installation", "Calibration", "Warranty", "Other",
})
VALID_FAILURE_MODES: FrozenSet[str] = frozenset({
    "UNCLASSIFIED", "Gasket", "Valve", "Vacuum_Pump", "Sensor", "PLC", "Heater", "Mechanical", "Other",
})
VALID_PART_CATEGORIES: FrozenSet[str] = frozenset({
    "UNCLASSIFIED", "Gasket", "Valve", "Sensor", "Pump", "Heater", "Electronics", "Consumable", "Other",
})

TARGET_TABLE_BY_DATASET: Dict[str, str] = {
    "PM01": "ape_service.equipment_master",
    "PM04": "ape_service.warranty_reference",
    "PM05": "ape_service.amc_contracts",
    "PM06": "ape_service.service_tickets",
    "PM11": "ape_service.service_assignments",
    "PM12": "ape_service.spare_parts_usage",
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
    "part_sku",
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
    "part_sku": 40,
    "part_category": 40,
    "visit_outcome": 40,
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
    quarantine_reason: str  # SCHEMA_VIOLATION, FK_ORPHAN, CHECK_FAILURE, DUPLICATE_KEY, FORMAT_ERROR, PII_BLOCK, DATE_CHRONOLOGY_ERROR, INVALID_NUMERIC_OR_CATEGORY
    violation_code: str
    violation_details: str
    diagnostic_payload: Dict[str, Any]
    severity: str = "ERROR"
    target_table: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "dataset_id": self.dataset_id,
            "row_number": self.row_number,
            "record_key": self.record_key,
            "quarantine_reason": self.quarantine_reason,
            "violation_code": self.violation_code,
            "violation_details": self.violation_details,
            "severity": self.severity,
            "target_table": self.target_table or TARGET_TABLE_BY_DATASET.get(self.dataset_id, "ape_service.unknown"),
            "diagnostic_payload": self.diagnostic_payload,
        }


@dataclass(frozen=True)
class DQWarningRecord:
    """Non-blocking data quality warning (e.g., UNMAPPED_CATEGORY coerced to UNCLASSIFIED, VR-AMC-04 overlaps)."""

    dataset_id: str
    row_number: int
    record_key: Optional[str]
    warning_code: str
    details: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "dataset_id": self.dataset_id,
            "row_number": self.row_number,
            "record_key": self.record_key,
            "warning_code": self.warning_code,
            "details": self.details,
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
    warnings: List[DQWarningRecord] = field(default_factory=list)
    amc_overlap_units: List[str] = field(default_factory=list)

    @property
    def mass_balance_ok(self) -> bool:
        return self.total_input_rows == (len(self.accepted_rows) + len(self.quarantined_rows))


def normalize_identifier(value: Any, *, uppercase: bool = True) -> str:
    """Applies canonical TRIM and optional UPPER normalization (CF-08)."""
    if value is None:
        return ""
    cleaned = str(value).strip()
    return cleaned.upper() if uppercase else cleaned


def _parse_iso_date(val: Any) -> Optional[dt.date]:
    s = "" if val is None else str(val).strip()
    if not s:
        return None
    if len(s) != 10:
        raise ValueError(f"Non-ISO date format '{s}'")
    return dt.date.fromisoformat(s)


def _parse_iso_datetime(val: Any) -> Optional[dt.datetime]:
    s = "" if val is None else str(val).strip()
    if not s:
        return None
    parsed = dt.datetime.fromisoformat(s)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt.timezone.utc)
    return parsed


def _parse_optional_int(val: Any) -> Optional[int]:
    s = "" if val is None else str(val).strip()
    if not s:
        return None
    return int(s)


def _parse_optional_float(val: Any) -> Optional[float]:
    s = "" if val is None else str(val).strip()
    if not s:
        return None
    return float(s)


def _sanitize_quarantine_payload(raw_payload: Dict[str, Any]) -> Dict[str, Any]:
    """Ensures JSONB payload obeys Slice 2 fn_enforce_quarantine_guards trigger checks."""
    out: Dict[str, Any] = {}
    for k, v in raw_payload.items():
        if v is None or v == "":
            continue
        k_l = str(k).lower()
        if k_l == "customer_id" and not CUSTOMER_ID_RE.match(str(v).strip().upper()):
            out["invalid_customer_ref"] = True
            continue
        if k_l == "engineer_id" and not ENGINEER_ID_RE.match(str(v).strip().upper()):
            out["invalid_engineer_ref"] = True
            continue
        out[k] = v
    return out


def normalize_and_validate_rows(
    dataset_id: str,
    rows: Sequence[Dict[str, Any]],
    *,
    existing_canonical_keys: Optional[Set[str]] = None,
    known_unit_ids: Optional[Set[str]] = None,
    known_customer_ids: Optional[Set[str]] = None,
    known_warranty_policy_ids: Optional[Set[str]] = None,
    known_amc_contract_ids: Optional[Set[str]] = None,
    known_ticket_ids: Optional[Set[str]] = None,
    known_engineer_ids: Optional[Set[str]] = None,
    known_part_skus: Optional[Set[str]] = None,
    engineer_policy: str = ENGINEER_POLICY_OPT_C3_EXCLUDE,
    strict_schema: bool = False,
    allow_optional_datasets: bool = False,
    reference_date: dt.date = dt.date(2026, 12, 9),
) -> NormalizationBatchResult:
    """Normalizes a batch of records and enforces CF-01..CF-08 + optional strict DDL v2.0 checks.

    Preserves 100% backward compatibility when strict_schema=False while supporting full
    date chronology, numeric/cost bounds, multi-FK verification, category mapping, and
    VR-AMC-04 overlap detection when strict_schema=True.
    """
    valid_pk_map = dict(DATASET_PK_COLUMN)
    if allow_optional_datasets:
        valid_pk_map.update(DEMO_OPTIONAL_PK_COLUMN)
    if dataset_id not in valid_pk_map:
        raise ValueError(f"Unsupported dataset_id for normalizer: {dataset_id}")
    if engineer_policy not in VALID_ENGINEER_POLICIES:
        raise ValueError(f"Invalid engineer_policy '{engineer_policy}'. Must be one of {sorted(VALID_ENGINEER_POLICIES)}")

    pk_col = valid_pk_map[dataset_id]
    seen_ci: Set[str] = {k.strip().upper() for k in (existing_canonical_keys or set()) if k}
    canonical_units: Optional[Set[str]] = {u.strip().upper() for u in known_unit_ids if u} if known_unit_ids is not None else None
    canonical_customers: Optional[Set[str]] = {c.strip().upper() for c in known_customer_ids if c} if known_customer_ids is not None else None
    canonical_wpols: Optional[Set[str]] = {w.strip().upper() for w in known_warranty_policy_ids if w} if known_warranty_policy_ids is not None else None
    canonical_amcs: Optional[Set[str]] = {a.strip().upper() for a in known_amc_contract_ids if a} if known_amc_contract_ids is not None else None
    canonical_tickets: Optional[Set[str]] = {t.strip().upper() for t in known_ticket_ids if t} if known_ticket_ids is not None else None
    canonical_engineers: Optional[Set[str]] = {e.strip().upper() for e in known_engineer_ids if e} if known_engineer_ids is not None else None
    canonical_skus: Optional[Set[str]] = {s.strip().upper() for s in known_part_skus if s} if known_part_skus is not None else None

    result = NormalizationBatchResult(
        dataset_id=dataset_id,
        engineer_policy=engineer_policy,
        total_input_rows=len(rows),
    )

    seen_visit_triples: Set[Tuple[str, int, str]] = set()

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
                    diagnostic_payload=_sanitize_quarantine_payload({"field": pk_col, "row_number": idx}),
                    target_table=TARGET_TABLE_BY_DATASET[dataset_id],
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
                    diagnostic_payload=_sanitize_quarantine_payload({
                        "field": f_name,
                        "actual_length": actual_l,
                        "max_allowed_length": max_l,
                    }),
                    target_table=TARGET_TABLE_BY_DATASET[dataset_id],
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
                    record_key=canonical_pk[:100],
                    quarantine_reason="FORMAT_ERROR",
                    violation_code="CF01_INVALID_CUSTOMER_ID_TOKEN",
                    violation_details="customer_id must match ^CUST_[A-Z0-9_-]{1,15}$ (max 20 chars)",
                    diagnostic_payload=_sanitize_quarantine_payload({"field": "customer_id", "length": len(cust_id)}),
                    target_table=TARGET_TABLE_BY_DATASET[dataset_id],
                )
            )
            continue

        eng_id = norm_row.get("engineer_id", "")
        if eng_id and not ENGINEER_ID_RE.match(eng_id):
            result.quarantined_rows.append(
                QuarantineRecord(
                    dataset_id=dataset_id,
                    row_number=idx,
                    record_key=canonical_pk[:100],
                    quarantine_reason="FORMAT_ERROR",
                    violation_code="CF05_INVALID_ENGINEER_ID_TOKEN",
                    violation_details="engineer_id must match ^ENG_[A-Z0-9_-]{1,16}$ (max 20 chars)",
                    diagnostic_payload=_sanitize_quarantine_payload({"field": "engineer_id", "length": len(eng_id)}),
                    target_table=TARGET_TABLE_BY_DATASET[dataset_id],
                )
            )
            continue

        # 4. Case-folded PK collision detection (CF-08)
        if canonical_pk in seen_ci:
            result.quarantined_rows.append(
                QuarantineRecord(
                    dataset_id=dataset_id,
                    row_number=idx,
                    record_key=canonical_pk[:100],
                    quarantine_reason="DUPLICATE_KEY",
                    violation_code="CF08_CASE_FOLDED_PK_COLLISION",
                    violation_details=(
                        f"Case-folded primary key '{canonical_pk}' (raw='{str(raw_pk).strip()}') "
                        f"collides with an existing or earlier batch record"
                    ),
                    diagnostic_payload=_sanitize_quarantine_payload({
                        "pk_column": pk_col,
                        "canonical_key": canonical_pk,
                        "case_folded": str(raw_pk).strip() != canonical_pk,
                    }),
                    target_table=TARGET_TABLE_BY_DATASET[dataset_id],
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
                        record_key=canonical_pk[:100],
                        quarantine_reason="FK_ORPHAN",
                        violation_code="ORPHAN_UNIT_ID_FK",
                        violation_details=(
                            f"Referenced unit_id '{u_id}' does not exist in ape_service.equipment_master"
                        ),
                        diagnostic_payload=_sanitize_quarantine_payload({"fk_column": "unit_id", "referenced_unit_id": u_id}),
                        target_table=TARGET_TABLE_BY_DATASET[dataset_id],
                    )
                )
                continue

        # 6. Extended strict DDL v2.0 validation (mandatory fields, all FKs, dates, numerics, categories)
        strict_err: Optional[Tuple[str, str, str, Dict[str, Any]]] = None
        if strict_schema:
            if dataset_id == "PM01":
                wpol = norm_row.get("warranty_policy_id", "")
                if not norm_row.get("model_type") or not norm_row.get("product_family") or not cust_id:
                    strict_err = (
                        "SCHEMA_VIOLATION",
                        "MISSING_MANDATORY_FIELD",
                        "PM01 requires unit_id, model_type, product_family, customer_id",
                        {"unit_id": canonical_pk},
                    )
                elif canonical_customers is not None and cust_id not in canonical_customers:
                    strict_err = (
                        "FK_ORPHAN",
                        "FK_ORPHAN",
                        f"Referenced customer_id '{cust_id}' does not exist in ape_service.customer_reference",
                        {"unit_id": canonical_pk, "customer_id": cust_id},
                    )
                elif canonical_wpols is not None and wpol and wpol not in canonical_wpols:
                    strict_err = (
                        "FK_ORPHAN",
                        "FK_ORPHAN",
                        f"Referenced warranty_policy_id '{wpol}' does not exist in ape_service.warranty_reference",
                        {"unit_id": canonical_pk, "warranty_policy_id": wpol},
                    )
                else:
                    try:
                        cap_v = _parse_optional_int(norm_row.get("chamber_capacity_liters"))
                        yr_v = _parse_optional_int(norm_row.get("manufacturing_year"))
                        if cap_v is not None and cap_v <= 0:
                            strict_err = (
                                "INVALID_NUMERIC_OR_CATEGORY",
                                "INVALID_NUMERIC_OR_CATEGORY",
                                "chamber_capacity_liters must be > 0",
                                {"unit_id": canonical_pk, "chamber_capacity_liters": cap_v},
                            )
                        elif yr_v is not None and not (1995 <= yr_v <= 2035):
                            strict_err = (
                                "INVALID_NUMERIC_OR_CATEGORY",
                                "INVALID_NUMERIC_OR_CATEGORY",
                                "manufacturing_year must be in 1995..2035",
                                {"unit_id": canonical_pk, "manufacturing_year": yr_v},
                            )
                    except ValueError:
                        strict_err = (
                            "INVALID_NUMERIC_OR_CATEGORY",
                            "INVALID_NUMERIC_OR_CATEGORY",
                            "Non-numeric chamber_capacity_liters or manufacturing_year",
                            {"unit_id": canonical_pk},
                        )

                    if strict_err is None:
                        try:
                            d_disp = _parse_iso_date(norm_row.get("dispatch_date"))
                            d_inst = _parse_iso_date(norm_row.get("install_date"))
                            d_sat = _parse_iso_date(norm_row.get("sat_date"))
                            d_ws = _parse_iso_date(norm_row.get("warranty_start_date"))
                            d_we = _parse_iso_date(norm_row.get("warranty_end_date"))
                            if d_disp and d_inst and d_inst < d_disp:
                                strict_err = ("DATE_CHRONOLOGY_ERROR", "DATE_CHRONOLOGY_ERROR", "install_date < dispatch_date", {"unit_id": canonical_pk})
                            elif d_inst and d_sat and d_sat < d_inst:
                                strict_err = ("DATE_CHRONOLOGY_ERROR", "DATE_CHRONOLOGY_ERROR", "sat_date < install_date", {"unit_id": canonical_pk})
                            elif d_ws and d_we and d_we < d_ws:
                                strict_err = ("DATE_CHRONOLOGY_ERROR", "DATE_CHRONOLOGY_ERROR", "warranty_end_date < warranty_start_date", {"unit_id": canonical_pk})
                        except ValueError as exc:
                            strict_err = ("DATE_CHRONOLOGY_ERROR", "DATE_CHRONOLOGY_ERROR", f"Invalid ISO date in PM01: {exc}", {"unit_id": canonical_pk})

                if strict_err is None:
                    seg = norm_row.get("client_segment", "") or "UNCLASSIFIED"
                    if seg not in VALID_CLIENT_SEGMENTS:
                        result.warnings.append(DQWarningRecord(dataset_id, idx, canonical_pk, "UNMAPPED_CATEGORY", f"client_segment '{seg}' mapped to UNCLASSIFIED"))
                        norm_row["client_segment"] = "UNCLASSIFIED"
                    else:
                        norm_row["client_segment"] = seg

            elif dataset_id == "PM04":
                if not norm_row.get("model_type") or not norm_row.get("standard_warranty_months") or not norm_row.get("effective_from"):
                    strict_err = ("SCHEMA_VIOLATION", "MISSING_MANDATORY_FIELD", "PM04 requires warranty_policy_id, model_type, standard_warranty_months, effective_from", {"warranty_policy_id": canonical_pk})
                else:
                    try:
                        months_v = _parse_optional_int(norm_row.get("standard_warranty_months"))
                        if months_v is None or not (0 <= months_v <= 120):
                            strict_err = ("INVALID_NUMERIC_OR_CATEGORY", "INVALID_NUMERIC_OR_CATEGORY", "standard_warranty_months must be in 0..120", {"warranty_policy_id": canonical_pk})
                    except ValueError:
                        strict_err = ("INVALID_NUMERIC_OR_CATEGORY", "INVALID_NUMERIC_OR_CATEGORY", "Non-numeric standard_warranty_months", {"warranty_policy_id": canonical_pk})
                    if strict_err is None:
                        try:
                            eff_from = _parse_iso_date(norm_row.get("effective_from"))
                            eff_to = _parse_iso_date(norm_row.get("effective_to"))
                            if eff_from is None or (eff_to is not None and eff_to < eff_from):
                                strict_err = ("DATE_CHRONOLOGY_ERROR", "DATE_CHRONOLOGY_ERROR", "effective_to < effective_from", {"warranty_policy_id": canonical_pk})
                        except ValueError as exc:
                            strict_err = ("DATE_CHRONOLOGY_ERROR", "DATE_CHRONOLOGY_ERROR", f"Invalid ISO date in PM04: {exc}", {"warranty_policy_id": canonical_pk})

            elif dataset_id == "PM05":
                u_id = norm_row.get("unit_id", "")
                if not u_id or not cust_id or not norm_row.get("start_date") or not norm_row.get("end_date"):
                    strict_err = ("SCHEMA_VIOLATION", "MISSING_MANDATORY_FIELD", "PM05 requires amc_contract_id, unit_id, customer_id, start_date, end_date", {"amc_contract_id": canonical_pk})
                elif canonical_customers is not None and cust_id not in canonical_customers:
                    strict_err = ("FK_ORPHAN", "FK_ORPHAN", f"Referenced customer_id '{cust_id}' missing", {"amc_contract_id": canonical_pk, "customer_id": cust_id})
                else:
                    try:
                        sd = _parse_iso_date(norm_row.get("start_date"))
                        ed = _parse_iso_date(norm_row.get("end_date"))
                        if sd is None or ed is None or ed < sd:
                            strict_err = ("DATE_CHRONOLOGY_ERROR", "DATE_CHRONOLOGY_ERROR", "end_date < start_date", {"amc_contract_id": canonical_pk})
                    except ValueError as exc:
                        strict_err = ("DATE_CHRONOLOGY_ERROR", "DATE_CHRONOLOGY_ERROR", f"Invalid ISO date in PM05: {exc}", {"amc_contract_id": canonical_pk})
                    if strict_err is None:
                        try:
                            fee = _parse_optional_float(norm_row.get("annual_fee_inr"))
                            visits = _parse_optional_int(norm_row.get("entitled_pm_visits"))
                            if (fee is not None and fee < 0) or (visits is not None and visits < 0):
                                strict_err = ("INVALID_NUMERIC_OR_CATEGORY", "INVALID_NUMERIC_OR_CATEGORY", "Negative annual_fee_inr or entitled_pm_visits", {"amc_contract_id": canonical_pk})
                        except ValueError:
                            strict_err = ("INVALID_NUMERIC_OR_CATEGORY", "INVALID_NUMERIC_OR_CATEGORY", "Non-numeric annual_fee_inr or entitled_pm_visits", {"amc_contract_id": canonical_pk})
                if strict_err is None:
                    ct = norm_row.get("contract_type", "") or "UNCLASSIFIED"
                    if ct not in VALID_AMC_CONTRACT_TYPES:
                        result.warnings.append(DQWarningRecord(dataset_id, idx, canonical_pk, "UNMAPPED_CATEGORY", f"contract_type '{ct}' mapped to UNCLASSIFIED"))
                        norm_row["contract_type"] = "UNCLASSIFIED"
                    else:
                        norm_row["contract_type"] = ct

            elif dataset_id == "PM06":
                u_id = norm_row.get("unit_id", "")
                amc_ref = norm_row.get("amc_contract_id", "")
                parent_tid = norm_row.get("parent_ticket_id", "")
                if not u_id or not norm_row.get("reported_at"):
                    strict_err = ("SCHEMA_VIOLATION", "MISSING_MANDATORY_FIELD", "PM06 requires ticket_id, unit_id, reported_at", {"ticket_id": canonical_pk})
                elif canonical_amcs is not None and amc_ref and amc_ref not in canonical_amcs:
                    strict_err = ("FK_ORPHAN", "FK_ORPHAN", f"Referenced amc_contract_id '{amc_ref}' missing", {"ticket_id": canonical_pk, "amc_contract_id": amc_ref})
                elif parent_tid and parent_tid == canonical_pk:
                    strict_err = ("FK_ORPHAN", "SELF_PARENT_TICKET", "parent_ticket_id cannot equal ticket_id", {"ticket_id": canonical_pk, "parent_ticket_id": parent_tid})
                elif canonical_tickets is not None and parent_tid and (parent_tid not in canonical_tickets and parent_tid not in seen_ci):
                    strict_err = ("FK_ORPHAN", "FK_ORPHAN", f"Referenced parent_ticket_id '{parent_tid}' missing", {"ticket_id": canonical_pk, "parent_ticket_id": parent_tid})
                else:
                    try:
                        rep = _parse_iso_datetime(norm_row.get("reported_at"))
                        resp = _parse_iso_datetime(norm_row.get("first_response_at"))
                        res_at = _parse_iso_datetime(norm_row.get("resolved_at"))
                        if rep is None:
                            strict_err = ("SCHEMA_VIOLATION", "MISSING_MANDATORY_FIELD", "reported_at is required", {"ticket_id": canonical_pk})
                        elif resp and resp < rep:
                            strict_err = ("DATE_CHRONOLOGY_ERROR", "DATE_CHRONOLOGY_ERROR", "first_response_at < reported_at", {"ticket_id": canonical_pk})
                        elif res_at and res_at < rep:
                            strict_err = ("DATE_CHRONOLOGY_ERROR", "DATE_CHRONOLOGY_ERROR", "resolved_at < reported_at", {"ticket_id": canonical_pk})
                        elif resp and res_at and res_at < resp:
                            strict_err = ("DATE_CHRONOLOGY_ERROR", "DATE_CHRONOLOGY_ERROR", "resolved_at < first_response_at", {"ticket_id": canonical_pk})
                    except ValueError as exc:
                        strict_err = ("DATE_CHRONOLOGY_ERROR", "DATE_CHRONOLOGY_ERROR", f"Invalid ticket timestamp: {exc}", {"ticket_id": canonical_pk})

                    if strict_err is None:
                        try:
                            dtime = _parse_optional_float(norm_row.get("downtime_hours"))
                            tr_c = _parse_optional_float(norm_row.get("travel_cost_inr"))
                            lb_c = _parse_optional_float(norm_row.get("labour_cost_inr"))
                            pt_c = _parse_optional_float(norm_row.get("parts_cost_inr"))
                            if any(v is not None and v < 0 for v in (dtime, tr_c, lb_c, pt_c)):
                                strict_err = ("INVALID_NUMERIC_OR_CATEGORY", "INVALID_NUMERIC_OR_CATEGORY", "Negative downtime_hours or ticket cost", {"ticket_id": canonical_pk})
                        except ValueError:
                            strict_err = ("INVALID_NUMERIC_OR_CATEGORY", "INVALID_NUMERIC_OR_CATEGORY", "Non-numeric downtime_hours or ticket cost", {"ticket_id": canonical_pk})

                if strict_err is None:
                    tt = norm_row.get("ticket_type", "") or "UNCLASSIFIED"
                    if tt not in VALID_TICKET_TYPES:
                        result.warnings.append(DQWarningRecord(dataset_id, idx, canonical_pk, "UNMAPPED_CATEGORY", f"ticket_type '{tt}' mapped to UNCLASSIFIED"))
                        norm_row["ticket_type"] = "UNCLASSIFIED"
                    else:
                        norm_row["ticket_type"] = tt
                    fm = norm_row.get("failure_mode", "") or "UNCLASSIFIED"
                    if fm not in VALID_FAILURE_MODES:
                        result.warnings.append(DQWarningRecord(dataset_id, idx, canonical_pk, "UNMAPPED_CATEGORY", f"failure_mode '{fm}' mapped to UNCLASSIFIED"))
                        norm_row["failure_mode"] = "UNCLASSIFIED"
                    else:
                        norm_row["failure_mode"] = fm

            elif dataset_id == "PM11":
                t_id = norm_row.get("ticket_id", "")
                if not t_id or not eng_id or not norm_row.get("assigned_at"):
                    strict_err = ("SCHEMA_VIOLATION", "MISSING_MANDATORY_FIELD", "PM11 requires assignment_id, ticket_id, engineer_id, assigned_at", {"assignment_id": canonical_pk})
                elif canonical_tickets is not None and t_id not in canonical_tickets:
                    strict_err = ("FK_ORPHAN", "FK_ORPHAN", f"Referenced ticket_id '{t_id}' missing", {"ticket_id": t_id})
                elif canonical_engineers is not None and eng_id not in canonical_engineers:
                    strict_err = ("FK_ORPHAN", "FK_ORPHAN", f"Referenced engineer_id '{eng_id}' missing", {"engineer_id": eng_id})
                else:
                    try:
                        asg_t = _parse_iso_datetime(norm_row.get("assigned_at"))
                        arr_t = _parse_iso_datetime(norm_row.get("site_arrival_at"))
                        dep_t = _parse_iso_datetime(norm_row.get("site_departure_at"))
                        if asg_t and arr_t and arr_t < asg_t:
                            strict_err = ("DATE_CHRONOLOGY_ERROR", "DATE_CHRONOLOGY_ERROR", "site_arrival_at < assigned_at", {"ticket_id": t_id})
                        elif arr_t and dep_t and dep_t < arr_t:
                            strict_err = ("DATE_CHRONOLOGY_ERROR", "DATE_CHRONOLOGY_ERROR", "site_departure_at < site_arrival_at", {"ticket_id": t_id})
                    except ValueError as exc:
                        strict_err = ("DATE_CHRONOLOGY_ERROR", "DATE_CHRONOLOGY_ERROR", f"Invalid PM11 timestamp: {exc}", {"ticket_id": t_id})

                    if strict_err is None:
                        try:
                            v_num = _parse_optional_int(norm_row.get("visit_number") or "1") or 1
                            dist = _parse_optional_float(norm_row.get("travel_distance_km"))
                            tc = _parse_optional_float(norm_row.get("travel_cost_inr"))
                            al = _parse_optional_float(norm_row.get("allowance_inr"))
                            if v_num < 1 or any(v is not None and v < 0 for v in (dist, tc, al)):
                                strict_err = ("INVALID_NUMERIC_OR_CATEGORY", "INVALID_NUMERIC_OR_CATEGORY", "Invalid visit_number or negative distance/cost/allowance", {"ticket_id": t_id})
                            elif (t_id, v_num, eng_id) in seen_visit_triples:
                                strict_err = ("DUPLICATE_KEY", "DUPLICATE_VISIT_TRIPLE", f"Duplicate (ticket_id={t_id}, visit_number={v_num}, engineer_id={eng_id})", {"ticket_id": t_id, "visit_number": v_num})
                            else:
                                seen_visit_triples.add((t_id, v_num, eng_id))
                        except ValueError:
                            strict_err = ("INVALID_NUMERIC_OR_CATEGORY", "INVALID_NUMERIC_OR_CATEGORY", "Non-numeric PM11 metric", {"ticket_id": t_id})

            elif dataset_id == "PM12":
                t_id = norm_row.get("ticket_id", "")
                sku = norm_row.get("part_sku", "")
                if not t_id or not sku or not norm_row.get("quantity") or not norm_row.get("unit_cost_inr"):
                    strict_err = ("SCHEMA_VIOLATION", "MISSING_MANDATORY_FIELD", "PM12 requires usage_id, ticket_id, part_sku, quantity, unit_cost_inr", {"part_sku": sku})
                elif canonical_tickets is not None and t_id not in canonical_tickets:
                    strict_err = ("FK_ORPHAN", "FK_ORPHAN", f"Referenced ticket_id '{t_id}' missing", {"ticket_id": t_id})
                elif canonical_skus is not None and sku not in canonical_skus:
                    strict_err = ("FK_ORPHAN", "FK_ORPHAN", f"Referenced part_sku '{sku}' missing", {"part_sku": sku})
                else:
                    try:
                        qty = _parse_optional_float(norm_row.get("quantity"))
                        uc = _parse_optional_float(norm_row.get("unit_cost_inr"))
                        lt = _parse_optional_int(norm_row.get("actual_lead_time_days"))
                        if qty is None or qty <= 0 or uc is None or uc < 0 or (lt is not None and lt < 0):
                            strict_err = ("INVALID_NUMERIC_OR_CATEGORY", "INVALID_NUMERIC_OR_CATEGORY", "quantity must be > 0, unit_cost_inr >= 0, lead_time >= 0", {"ticket_id": t_id, "part_sku": sku})
                        elif norm_row.get("replaced_at"):
                            _parse_iso_date(norm_row.get("replaced_at"))
                    except ValueError:
                        strict_err = ("INVALID_NUMERIC_OR_CATEGORY", "INVALID_NUMERIC_OR_CATEGORY", "Non-numeric or invalid PM12 value", {"ticket_id": t_id, "part_sku": sku})

        if strict_err is not None:
            q_reason, v_code, v_detail, diag = strict_err
            result.quarantined_rows.append(
                QuarantineRecord(
                    dataset_id=dataset_id,
                    row_number=idx,
                    record_key=canonical_pk[:100],
                    quarantine_reason=q_reason,
                    violation_code=v_code,
                    violation_details=v_detail,
                    diagnostic_payload=_sanitize_quarantine_payload(diag),
                    target_table=TARGET_TABLE_BY_DATASET[dataset_id],
                )
            )
            continue

        # 7. CF-05 PM06 engineer_id routing policy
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
                    ftf_val = str(norm_row.get("first_time_fix_flag") or norm_row.get("first_time_fix") or "").lower()
                    result.synthesized_assignments.append({
                        "assignment_id": f"ASN-{canonical_pk}"[:20],
                        "ticket_id": canonical_pk,
                        "engineer_id": extracted_eng,
                        "visit_number": 1,
                        "assigned_at": norm_row.get("reported_at") or norm_row.get("opened_date") or "",
                        "visit_outcome": "RESOLVED" if ftf_val in ("true", "1", "yes") else "FOLLOW_UP_REQUIRED",
                    })
            elif engineer_policy == ENGINEER_POLICY_OPT_C2_DIRECT:
                # Opt C2: keep engineer_id directly on service_tickets (requires SCR DDL extension)
                pass

        seen_ci.add(canonical_pk)
        result.normalized_keys.add(canonical_pk)
        result.accepted_rows.append(norm_row)

    # 8. VR-AMC-04 overlapping active AMC detection for PM05
    if dataset_id == "PM05" and result.accepted_rows:
        active_by_unit: Dict[str, List[str]] = {}
        for idx_r, row in enumerate(result.accepted_rows, start=1):
            if str(row.get("renewal_status", "")).strip().upper() == "CANCELLED":
                continue
            try:
                sd = _parse_iso_date(row.get("start_date"))
                ed = _parse_iso_date(row.get("end_date"))
            except ValueError:
                continue
            if sd and ed and sd <= reference_date <= ed:
                u = normalize_identifier(row.get("unit_id", ""))
                active_by_unit.setdefault(u, []).append(row.get("amc_contract_id", ""))
        result.amc_overlap_units = sorted(u for u, aids in active_by_unit.items() if len(aids) > 1)
        for u in result.amc_overlap_units:
            result.warnings.append(
                DQWarningRecord(
                    dataset_id="PM05",
                    row_number=0,
                    record_key=u,
                    warning_code="VR-AMC-04",
                    details=f"Concurrent active AMC contracts detected on unit '{u}': {active_by_unit[u]}",
                )
            )

    return result
