"""Zero-PII Pre-Ingestion Scanner & Fail-Closed Content Inspector (Batch 4, Slice 3).

Implements bounded, fail-closed ANON-01..ANON-05 and CP-01/CP-02/CP-04 checks across
CSV, XLSX, TXT, and PDF inputs with enforced dataset scope, path containment, and zero PII leakage.
"""

from __future__ import annotations

import csv
import io
import posixpath
import re
import xml.etree.ElementTree as ET
import zipfile
import zlib
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable, Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple, Union

import openpyxl

from . import contracts
from .contracts import (
    ALLOWED_SQL_FIELD_IDS,
    CUSTOMER_KEY_COLUMNS,
    CUSTOMER_SURROGATE_RE,
    ENGINEER_KEY_COLUMNS,
    ENGINEER_SURROGATE_RE,
    ENTITY_COLUMNS,
    FIELD_ALLOWLIST_FALLBACK,
    FORBIDDEN_HEADER_KEYS,
    GEO_OR_TEXT_COLUMNS,
    NEGATED_ENTITY_CONTEXT_RE,
    NON_APE_ENTITY_ACRONYM_RE,
    NON_APE_ENTITY_NAME_RE,
    OUTCOME_FAIL_PII_REJECTED,
    OUTCOME_PASS_ZERO_PII,
    OUTCOME_REJECTED_CONTRACT,
    PII_VALUE_DETECTORS,
    PINCODE_PII_RE,
    REDACTED_HEADER_PLACEHOLDER,
    SAFE_HEADER_LABELS,
    SUPPORTED_DATASET_FORMATS,
    TARGET_ENTITY_CODE,
)
from .receipt_verifier import (
    REDACTED_DATASET_ID,
    read_bounded_bytes,
    sanitize_dataset_id,
    validate_contained_file,
    validate_dataset_scope,
)

RULE_PRIORITY: Dict[str, int] = {
    "ANON-04": 1,
    "ANON-02": 2,
    "ANON-01": 3,
    "ANON-03": 4,
    "ANON-05": 5,
    "CP-02": 6,
    "CP-04": 7,
    "CP-01": 8,
}

HEADER_COL_CLEAN_RE = re.compile(r"[^a-z0-9]+")
PDF_STREAM_KW_RE = re.compile(rb"stream(?:\r\n|\n|\r)")
PDF_FILTER_DECL_RE = re.compile(rb"/Filter\s*(?:\[(.*?)\]|/([A-Za-z0-9_.-]+))", re.DOTALL)
PDF_FILTER_NAME_RE = re.compile(rb"/([A-Za-z0-9_.-]+)")
PDF_UNSUPPORTED_DOC_TOKEN_RE = re.compile(rb"/(?:Encrypt|EmbeddedFile|RichMedia|JavaScript|JS|XFA|Crypt)(?![A-Za-z0-9_])")
PDF_ID_TRAILER_RE = re.compile(rb"/ID\s*\[\s*<[0-9A-Fa-f\s]+>\s*<[0-9A-Fa-f\s]+>\s*\]")
PDF_HEX_TOKEN_RE = re.compile(rb"<([0-9A-Fa-f][0-9A-Fa-f\s]*)>")

XLSX_FORBIDDEN_ZIP_PARTS = ("vbaproject.bin", "/activex/", "/embeddings/", "/externallinks/", "xl/drawings/")
XLSX_DIM_RE = re.compile(r"^([A-Z]{1,3})([0-9]{1,7})(?::([A-Z]{1,3})([0-9]{1,7}))?$")
XLSX_RANGE_RE = re.compile(r"^([A-Z]{1,3})([0-9]{1,7}):([A-Z]{1,3})([0-9]{1,7})$")
XLSX_CELL_REF_RE = re.compile(r"^([A-Z]{1,3})([0-9]{1,7})$")

OOXML_OFFICE_DOC_REL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument"
OOXML_WORKSHEET_REL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet"
OOXML_HYPERLINK_REL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"
OOXML_UNSUPPORTED_REL_TYPES = frozenset({
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships/chartsheet",
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships/dialogsheet",
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships/externalLink",
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships/externalLinkPath",
    "http://schemas.microsoft.com/office/2006/relationships/vbaProject",
    "http://schemas.microsoft.com/office/2006/relationships/xlMacrosheet",
    "http://schemas.microsoft.com/office/2006/relationships/xlIntlMacrosheet",
})
OOXML_WORKSHEET_CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"
OOXML_WORKBOOK_CONTENT_TYPES = frozenset({
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.template.main+xml",
})
OOXML_REL_OFFICE_ID_ATTR = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"

# Documented XLSX worksheet safety caps (NEW-01)
MAX_XLSX_WORKSHEETS = 32
MAX_XLSX_LOGICAL_ROWS_PER_SHEET = 50_000
MAX_XLSX_LOGICAL_COLS_PER_SHEET = 256
MAX_XLSX_DECLARED_DIM_CELLS = 250_000
MAX_XLSX_POPULATED_CELLS_PER_SHEET = 50_000
MAX_XLSX_TOTAL_POPULATED_CELLS = 100_000
MAX_XLSX_MERGE_RANGES_PER_SHEET = 1_000
MAX_XLSX_MERGE_RANGE_CELLS_PER_SHEET = 50_000
MAX_XLSX_TOTAL_MERGE_RANGE_CELLS = 100_000


class _ScannerRejection(Exception):
    """Internal fail-closed scanner rejection with non-sensitive reason code."""

    def __init__(self, match_type: str, rule_id: str = "CP-02") -> None:
        super().__init__(match_type)
        self.match_type = match_type
        self.rule_id = rule_id


class _TextBudget:
    """Tracks cumulative extracted text bytes to enforce AUD-06 memory/size ceilings."""

    def __init__(self, max_bytes: int) -> None:
        self.max_bytes = max_bytes
        self.used_bytes = 0

    def consume(self, text: str) -> None:
        self.used_bytes += len(text.encode("utf-8", errors="ignore"))
        if self.used_bytes > self.max_bytes:
            raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_EXTRACTED_TEXT")


@dataclass(frozen=True)
class RedactedViolation:
    """Sanitized finding record guaranteeing raw PII values and untrusted headers never echo."""

    rule_id: str
    match_type: str
    location_type: str
    field_name: str
    hit_count: int
    sample_redacted: str = "[REDACTED]"


@dataclass(frozen=True)
class PiiScanResult:
    """Deterministic result of scanning an export artifact for Track 1 scope and ANON-01..05 compliance."""

    status: str
    dataset_id: str
    file_format: str
    row_count: int
    column_count: int
    total_violation_hits: int
    flagged_row_count: int
    violations: List[RedactedViolation]
    sql_quarantine_payload: Optional[Dict[str, Any]]

    def to_dict(self) -> Dict[str, Any]:
        """Serializes scan results into a deterministic, zero-PII JSON-safe dictionary."""
        return asdict(self)


def normalize_header(raw_header: Any) -> str:
    """Normalizes spreadsheet/CSV header names to canonical lowercase snake_case tokens."""
    if raw_header is None:
        return ""
    return HEADER_COL_CLEAN_RE.sub("_", str(raw_header).strip().lower()).strip("_")


def _safe_diagnostic_header(norm_col: str) -> str:
    """Maps non-allowlisted header names to a safe placeholder so raw header PII cannot leak (AUD-07)."""
    if norm_col in SAFE_HEADER_LABELS:
        return norm_col
    return REDACTED_HEADER_PLACEHOLDER


def _record_violation(
    buckets: Dict[Tuple[str, str, str, str], int],
    rule_id: str,
    match_type: str,
    location_type: str,
    field_name: str,
) -> None:
    """Accumulates redacted violation counts deterministically without storing matched text."""
    key = (rule_id, match_type, location_type, field_name)
    buckets[key] = buckets.get(key, 0) + 1


def _scan_text_cell(
    text: str,
    field_name: str,
    row_num: int,
    buckets: Dict[Tuple[str, str, str, str], int],
    flagged_rows: Set[int],
    budget: _TextBudget,
    *,
    location_type: str = "cell",
    check_pincode: bool = False,
    allow_negated_entity_context: bool = False,
) -> None:
    """Applies ANON-04/02/05 regex checks under bounded text budget without retaining PII."""
    stripped = text.strip()
    if not stripped:
        return
    budget.consume(stripped)

    for rule_id, match_type, pattern in PII_VALUE_DETECTORS:
        if pattern.search(stripped):
            _record_violation(buckets, rule_id, match_type, location_type, field_name)
            flagged_rows.add(row_num)

    if check_pincode and PINCODE_PII_RE.search(stripped):
        _record_violation(buckets, "ANON-02", "EMBEDDED_PINCODE", location_type, field_name)
        flagged_rows.add(row_num)

    for entity_re in (NON_APE_ENTITY_ACRONYM_RE, NON_APE_ENTITY_NAME_RE):
        entity_flagged = False
        for entity_match in entity_re.finditer(stripped):
            if allow_negated_entity_context:
                ctx = stripped[max(0, entity_match.start() - 35):min(len(stripped), entity_match.end() + 35)]
                if NEGATED_ENTITY_CONTEXT_RE.search(ctx):
                    continue
            _record_violation(buckets, "ANON-05", "NON_APE_ENTITY_REFERENCE", location_type, field_name)
            flagged_rows.add(row_num)
            entity_flagged = True
            break
        if entity_flagged:
            break


def _scan_tabular_rows(
    raw_headers: Sequence[Any],
    rows: Iterable[Sequence[Any]],
    dataset_id: str,
    buckets: Dict[Tuple[str, str, str, str], int],
    flagged_rows: Set[int],
    budget: _TextBudget,
) -> Tuple[int, int]:
    """Validates headers, surrogate keys, entity codes, and embedded cell PII across tabular rows."""
    norm_headers = [normalize_header(h) for h in raw_headers]
    col_count = len(norm_headers)
    if col_count == 0 or all(not h for h in norm_headers):
        _record_violation(buckets, "CP-02", "EMPTY_OR_MISSING_HEADERS", "header", "resolution_summary")
        flagged_rows.add(1)
        return 0, 0

    seen_headers: Set[str] = set()
    safe_labels: List[str] = []
    for raw_col, norm_col in zip(raw_headers, norm_headers):
        safe_label = _safe_diagnostic_header(norm_col)
        safe_labels.append(safe_label)

        if raw_col is not None and str(raw_col).strip():
            # Scan both raw header string (catches email/phone before normalization) & normalized form
            raw_hdr_str = str(raw_col).strip()
            _scan_text_cell(
                raw_hdr_str,
                safe_label,
                1,
                buckets,
                flagged_rows,
                budget,
                location_type="header",
                check_pincode=True,
            )
            if norm_col and norm_col != raw_hdr_str:
                _scan_text_cell(
                    norm_col,
                    safe_label,
                    1,
                    buckets,
                    flagged_rows,
                    budget,
                    location_type="header",
                    check_pincode=True,
                )

        if not norm_col:
            _record_violation(buckets, "CP-02", "BLANK_COLUMN_HEADER", "header", "resolution_summary")
            flagged_rows.add(1)
            continue
        if norm_col in seen_headers:
            _record_violation(buckets, "CP-02", "DUPLICATE_COLUMN_HEADER", "header", safe_label)
            flagged_rows.add(1)
        seen_headers.add(norm_col)
        if norm_col in FORBIDDEN_HEADER_KEYS:
            _record_violation(buckets, "ANON-02", "FORBIDDEN_PII_COLUMN", "header", safe_label)
            flagged_rows.add(1)

    if dataset_id in ("PM01", "PM05") and "customer_id" not in seen_headers:
        _record_violation(buckets, "ANON-01", "MISSING_REQUIRED_SURROGATE_COLUMN", "header", "customer_id")
        flagged_rows.add(1)
    if dataset_id == "PM11" and "engineer_id" not in seen_headers:
        _record_violation(buckets, "ANON-03", "MISSING_REQUIRED_SURROGATE_COLUMN", "header", "engineer_id")
        flagged_rows.add(1)

    row_count = 0
    for row_idx, row_vals in enumerate(rows, start=2):
        cells = list(row_vals)
        if not cells or all(v is None or str(v).strip() == "" for v in cells):
            continue
        row_count += 1

        if len(cells) > col_count:
            _record_violation(buckets, "CP-02", "UNMAPPED_EXTRA_CELLS", "cell", "resolution_summary")
            flagged_rows.add(row_idx)
            for extra in cells[col_count:]:
                if extra is not None:
                    _scan_text_cell(str(extra), "resolution_summary", row_idx, buckets, flagged_rows, budget)

        for col_idx, norm_col in enumerate(norm_headers):
            field_label = safe_labels[col_idx]
            val = cells[col_idx] if col_idx < len(cells) else None
            val_str = "" if val is None else str(val).strip()

            if norm_col in CUSTOMER_KEY_COLUMNS:
                if not val_str:
                    if dataset_id in ("PM01", "PM05"):
                        _record_violation(buckets, "ANON-01", "BLANK_CUSTOMER_SURROGATE", "cell", "customer_id")
                        flagged_rows.add(row_idx)
                elif not CUSTOMER_SURROGATE_RE.match(val_str):
                    _record_violation(buckets, "ANON-01", "INVALID_CUSTOMER_SURROGATE", "cell", "customer_id")
                    flagged_rows.add(row_idx)

            if norm_col in ENGINEER_KEY_COLUMNS:
                if not val_str:
                    if dataset_id == "PM11":
                        _record_violation(buckets, "ANON-03", "BLANK_ENGINEER_SURROGATE", "cell", "engineer_id")
                        flagged_rows.add(row_idx)
                elif not ENGINEER_SURROGATE_RE.match(val_str):
                    _record_violation(buckets, "ANON-03", "INVALID_ENGINEER_SURROGATE", "cell", "engineer_id")
                    flagged_rows.add(row_idx)

            if norm_col in ENTITY_COLUMNS and val_str:
                if val_str.upper() != TARGET_ENTITY_CODE:
                    _record_violation(buckets, "ANON-05", "NON_APE_ENTITY_CODE", "cell", field_label)
                    flagged_rows.add(row_idx)

            if val_str:
                _scan_text_cell(
                    val_str,
                    field_label,
                    row_idx,
                    buckets,
                    flagged_rows,
                    budget,
                    check_pincode=(norm_col in GEO_OR_TEXT_COLUMNS or norm_col in FORBIDDEN_HEADER_KEYS),
                )

    if row_count == 0:
        _record_violation(buckets, "CP-02", "ZERO_DATA_ROWS", "dataset", "resolution_summary")
        flagged_rows.add(1)

    return row_count, col_count


def _scan_csv_bytes(
    raw_bytes: bytes,
    dataset_id: str,
    buckets: Dict[Tuple[str, str, str, str], int],
    flagged_rows: Set[int],
    budget: _TextBudget,
) -> Tuple[int, int]:
    """Decodes UTF-8-SIG bytes strictly and scans delimited tabular content."""
    if b"\x00" in raw_bytes:
        raise _ScannerRejection("MALFORMED_CSV_NUL_BYTE")
    text = raw_bytes.decode("utf-8-sig", errors="strict")
    budget.consume(text)
    csv.field_size_limit(contracts.MAX_INPUT_FILE_BYTES)
    reader = csv.reader(io.StringIO(text, newline=""))
    headers = next(reader, [])
    return _scan_tabular_rows(headers, reader, dataset_id, buckets, flagged_rows, budget)


def _col_letters_to_index(letters: str) -> int:
    """Converts Excel A1 column letters (A..XFD) to 1-based column index."""
    idx = 0
    for ch in letters:
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    if idx < 1 or idx > 16_384:
        raise _ScannerRejection("MALFORMED_XLSX_DIMENSION")
    return idx


def _parse_cell_coord(ref_letters: str, ref_digits: str) -> Tuple[int, int]:
    """Converts validated Excel column letters and row digits to bounded (row, col) ints."""
    col = _col_letters_to_index(ref_letters)
    row = int(ref_digits)
    if row < 1 or row > 1_048_576:
        raise _ScannerRejection("MALFORMED_XLSX_DIMENSION")
    return row, col


def _assert_no_xml_doctype_or_entity(data: bytes) -> None:
    """Rejects DOCTYPE and ENTITY declarations across OOXML XML/rels parts before XML parsing."""
    upper_data = data.upper()
    if b"<!DOCTYPE" in upper_data or b"<!ENTITY" in upper_data:
        raise _ScannerRejection("UNSAFE_XLSX_XML_DOCTYPE")


def _parse_xlsx_xml(data: bytes, error_code: str) -> ET.Element:
    """Rejects DTD/ENTITY declarations and strictly parses an XLSX OOXML member."""
    _assert_no_xml_doctype_or_entity(data)
    try:
        return ET.fromstring(data)
    except ET.ParseError as exc:
        raise _ScannerRejection(error_code) from exc


def _parse_range_bounds(
    ref_val: str,
    *,
    allow_single_cell: bool,
    syntax_error: str,
) -> Tuple[int, int, int, int]:
    """Strictly parses an OOXML A1[:B2] reference string into monotonic 1-based bounds."""
    pattern = XLSX_DIM_RE if allow_single_cell else XLSX_RANGE_RE
    match = pattern.match(ref_val)
    if not match:
        raise _ScannerRejection(syntax_error)
    try:
        r1, c1 = _parse_cell_coord(match.group(1), match.group(2))
        if match.group(3) is not None and match.group(4) is not None:
            r2, c2 = _parse_cell_coord(match.group(3), match.group(4))
        else:
            r2, c2 = r1, c1
    except _ScannerRejection as exc:
        raise _ScannerRejection(syntax_error) from exc
    if r2 < r1 or c2 < c1:
        raise _ScannerRejection(syntax_error)
    return r1, c1, r2, c2


def _assert_non_overlapping_ranges(ranges: List[Tuple[int, int, int, int]]) -> None:
    """Rejects duplicate or overlapping rectangular cell ranges before openpyxl materialization."""
    if len(ranges) <= 1:
        return
    active: List[Tuple[int, int, int, int]] = []
    for r1, c1, r2, c2 in sorted(ranges):
        active = [prev for prev in active if prev[2] >= r1]
        for _pr1, pc1, _pr2, pc2 in active:
            if not (c2 < pc1 or pc2 < c1):
                raise _ScannerRejection("OVERLAPPING_OR_AMBIGUOUS_XLSX_MERGE_RANGE")
        active.append((r1, c1, r2, c2))


def _validate_xlsx_worksheet_xml(data: bytes) -> int:
    """Validates worksheet XML safety, dimensions, cell coords, and merged ranges pre-load."""
    root_elem = _parse_xlsx_xml(data, "MALFORMED_XLSX_WORKSHEET_XML")
    root_local = root_elem.tag.rsplit("}", 1)[-1]
    if root_local != "worksheet":
        raise _ScannerRejection("MALFORMED_XLSX_WORKSHEET_XML")

    dim_bounds: Optional[Tuple[int, int, int, int]] = None
    dim_count = 0
    populated_cells = 0
    merge_containers = 0
    merge_ranges: List[Tuple[int, int, int, int]] = []
    sheet_merge_cells = 0

    for elem in root_elem.iter():
        local_tag = elem.tag.rsplit("}", 1)[-1]
        if local_tag == "dimension":
            dim_count += 1
            if dim_count > 1:
                raise _ScannerRejection("MALFORMED_XLSX_DIMENSION")
            raw_dim = elem.attrib.get("ref")
            if not isinstance(raw_dim, str) or not raw_dim or raw_dim != raw_dim.strip():
                raise _ScannerRejection("MALFORMED_XLSX_DIMENSION")
            r1, c1, r2, c2 = _parse_range_bounds(
                raw_dim, allow_single_cell=True, syntax_error="MALFORMED_XLSX_DIMENSION"
            )
            dim_area = (r2 - r1 + 1) * (c2 - c1 + 1)
            if (
                r2 > MAX_XLSX_LOGICAL_ROWS_PER_SHEET
                or c2 > MAX_XLSX_LOGICAL_COLS_PER_SHEET
                or dim_area > MAX_XLSX_DECLARED_DIM_CELLS
            ):
                raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_DIMENSION")
            dim_bounds = (r1, c1, r2, c2)

        elif local_tag == "c":
            populated_cells += 1
            if populated_cells > MAX_XLSX_POPULATED_CELLS_PER_SHEET:
                raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_CELLS")
            cell_ref = (elem.attrib.get("r") or "").strip()
            if cell_ref:
                m_cell = XLSX_CELL_REF_RE.match(cell_ref)
                if not m_cell:
                    raise _ScannerRejection("MALFORMED_XLSX_CELL_REF")
                r_c, c_c = _parse_cell_coord(m_cell.group(1), m_cell.group(2))
                if r_c > MAX_XLSX_LOGICAL_ROWS_PER_SHEET or c_c > MAX_XLSX_LOGICAL_COLS_PER_SHEET:
                    raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_DIMENSION")
                if dim_bounds is not None:
                    r1, c1, r2, c2 = dim_bounds
                    if not (r1 <= r_c <= r2 and c1 <= c_c <= c2):
                        raise _ScannerRejection("INCONSISTENT_XLSX_DIMENSION")

        elif local_tag == "row":
            row_attr = (elem.attrib.get("r") or "").strip()
            if row_attr:
                if not row_attr.isdigit():
                    raise _ScannerRejection("MALFORMED_XLSX_ROW_REF")
                r_num = int(row_attr)
                if r_num < 1 or r_num > MAX_XLSX_LOGICAL_ROWS_PER_SHEET:
                    raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_DIMENSION")

        elif local_tag == "mergeCells":
            merge_containers += 1
            if merge_containers > 1:
                raise _ScannerRejection("MALFORMED_XLSX_MERGE_RANGE")
            count_attr = elem.attrib.get("count")
            if count_attr is not None:
                if not count_attr.isdigit():
                    raise _ScannerRejection("MALFORMED_XLSX_MERGE_RANGE")
                if int(count_attr) > MAX_XLSX_MERGE_RANGES_PER_SHEET:
                    raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_MERGE_CELLS")

        elif local_tag == "mergeCell":
            raw_ref = elem.attrib.get("ref")
            if not isinstance(raw_ref, str) or not raw_ref or raw_ref != raw_ref.strip():
                raise _ScannerRejection("MALFORMED_XLSX_MERGE_RANGE")
            r1, c1, r2, c2 = _parse_range_bounds(
                raw_ref, allow_single_cell=False, syntax_error="MALFORMED_XLSX_MERGE_RANGE"
            )
            if r2 > MAX_XLSX_LOGICAL_ROWS_PER_SHEET or c2 > MAX_XLSX_LOGICAL_COLS_PER_SHEET:
                raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_MERGE_CELLS")
            merge_area = (r2 - r1 + 1) * (c2 - c1 + 1)
            if merge_area > MAX_XLSX_MERGE_RANGE_CELLS_PER_SHEET:
                raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_MERGE_CELLS")
            merge_ranges.append((r1, c1, r2, c2))
            if len(merge_ranges) > MAX_XLSX_MERGE_RANGES_PER_SHEET:
                raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_MERGE_CELLS")
            sheet_merge_cells += merge_area
            if sheet_merge_cells > MAX_XLSX_MERGE_RANGE_CELLS_PER_SHEET:
                raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_MERGE_CELLS")

    _assert_non_overlapping_ranges(merge_ranges)
    return sheet_merge_cells


def _resolve_ooxml_target(
    raw_target: str,
    *,
    base_dir: str,
    required_prefix: Optional[str],
) -> str:
    """Safely resolves internal OOXML relationship targets without traversal or package escape."""
    if (
        not raw_target
        or raw_target != raw_target.strip()
        or any(ch.isspace() or ord(ch) < 32 for ch in raw_target)
        or "\\" in raw_target
        or "//" in raw_target
        or ":" in raw_target
        or "%" in raw_target
        or "?" in raw_target
        or "#" in raw_target
        or raw_target.endswith("/")
    ):
        raise _ScannerRejection("UNSAFE_XLSX_RELATIONSHIP_TARGET")

    if raw_target.startswith("/"):
        rel_path = raw_target[1:]
        segments = rel_path.split("/")
        if not rel_path or any(seg in ("", ".", "..") for seg in segments):
            raise _ScannerRejection("UNSAFE_XLSX_RELATIONSHIP_TARGET")
        resolved = "/".join(segments)
    else:
        segments = raw_target.split("/")
        if any(seg in ("", ".", "..") for seg in segments):
            raise _ScannerRejection("UNSAFE_XLSX_RELATIONSHIP_TARGET")
        resolved = f"{base_dir}/{raw_target}" if base_dir else raw_target

    if required_prefix and not resolved.lower().startswith(required_prefix.lower()):
        raise _ScannerRejection("UNSAFE_XLSX_RELATIONSHIP_TARGET")
    return resolved


def _parse_ooxml_content_types(data: bytes) -> Tuple[Dict[str, str], Dict[str, str]]:
    """Safely parses [Content_Types].xml and detects ambiguous or macro-enabled overrides."""
    if b"macroenabled" in data.lower():
        raise _ScannerRejection("UNSUPPORTED_XLSX_MACRO_OR_EMBEDDED_CONTENT")
    root = _parse_xlsx_xml(data, "MALFORMED_XLSX_PACKAGE_STRUCTURE")
    if root.tag.rsplit("}", 1)[-1] != "Types":
        raise _ScannerRejection("MALFORMED_XLSX_PACKAGE_STRUCTURE")

    defaults_by_ext: Dict[str, str] = {}
    overrides_by_part: Dict[str, str] = {}
    for elem in root:
        tag = elem.tag.rsplit("}", 1)[-1]
        if tag == "Default":
            ext = (elem.attrib.get("Extension") or "").strip().lower()
            ctype = (elem.attrib.get("ContentType") or "").strip()
            if not ext or not ctype or ext in defaults_by_ext:
                raise _ScannerRejection("MALFORMED_XLSX_PACKAGE_STRUCTURE")
            defaults_by_ext[ext] = ctype
        elif tag == "Override":
            part_name = elem.attrib.get("PartName") or ""
            ctype = (elem.attrib.get("ContentType") or "").strip()
            if not part_name.startswith("/") or not ctype:
                raise _ScannerRejection("MALFORMED_XLSX_PACKAGE_STRUCTURE")
            resolved_part = _resolve_ooxml_target(part_name, base_dir="", required_prefix=None).lower()
            if resolved_part in overrides_by_part:
                raise _ScannerRejection("AMBIGUOUS_XLSX_CONTENT_TYPES")
            overrides_by_part[resolved_part] = ctype
    return defaults_by_ext, overrides_by_part


def _parse_ooxml_relationships(
    data: bytes,
    *,
    base_dir: str,
    members: Dict[str, bytes],
    allow_external_hyperlinks: bool,
    required_prefix: Optional[str],
) -> Dict[str, Tuple[str, Optional[str]]]:
    """Parses OOXML .rels XML safely, rejecting external worksheet targets, traversal, and duplicate IDs."""
    root = _parse_xlsx_xml(data, "MALFORMED_XLSX_PACKAGE_STRUCTURE")
    if root.tag.rsplit("}", 1)[-1] != "Relationships":
        raise _ScannerRejection("MALFORMED_XLSX_PACKAGE_STRUCTURE")

    rels: Dict[str, Tuple[str, Optional[str]]] = {}
    for elem in root:
        if elem.tag.rsplit("}", 1)[-1] != "Relationship":
            continue
        rel_id = elem.attrib.get("Id") or ""
        rel_type = elem.attrib.get("Type") or ""
        raw_target = elem.attrib.get("Target") or ""
        target_mode = elem.attrib.get("TargetMode")

        if (
            not rel_id
            or rel_id != rel_id.strip()
            or not rel_type
            or rel_type != rel_type.strip()
            or not raw_target
        ):
            raise _ScannerRejection("MISSING_OR_INVALID_XLSX_RELATIONSHIP")
        if rel_id in rels:
            raise _ScannerRejection("AMBIGUOUS_XLSX_RELATIONSHIP")

        if allow_external_hyperlinks and rel_type == OOXML_HYPERLINK_REL_TYPE:
            rels[rel_id] = (rel_type, None)
            continue

        if target_mode is not None and target_mode != "Internal":
            raise _ScannerRejection("EXTERNAL_XLSX_RELATIONSHIP_TARGET")
        if rel_type in OOXML_UNSUPPORTED_REL_TYPES:
            raise _ScannerRejection("UNSUPPORTED_XLSX_WORKSHEET_RELATIONSHIP")

        target_prefix = (
            required_prefix
            if (required_prefix and rel_type in (OOXML_OFFICE_DOC_REL_TYPE, OOXML_WORKSHEET_REL_TYPE))
            else None
        )
        resolved = _resolve_ooxml_target(raw_target, base_dir=base_dir, required_prefix=target_prefix)
        if resolved not in members:
            raise _ScannerRejection("MISSING_OR_INVALID_XLSX_RELATIONSHIP")
        rels[rel_id] = (rel_type, resolved)

    return rels


def _rels_path_for_part(part_path: str) -> str:
    """Computes the canonical OOXML .rels member path corresponding to an internal package part."""
    part_dir, part_name = posixpath.split(part_path)
    return f"{part_dir}/_rels/{part_name}.rels" if part_dir else f"_rels/{part_name}.rels"


def _validate_xlsx_zip_package(raw_bytes: bytes) -> None:
    """Verifies ZIP uniqueness, safe OOXML relationships, Content_Types, bounded decompression, and sheet XML."""
    bio = io.BytesIO(raw_bytes)
    if not zipfile.is_zipfile(bio):
        raise _ScannerRejection("CORRUPTED_XLSX_ARCHIVE")

    bio.seek(0)
    members: Dict[str, bytes] = {}
    with zipfile.ZipFile(bio, "r") as zf:
        infos = zf.infolist()
        if not infos or len(infos) > contracts.MAX_XLSX_ZIP_ENTRIES:
            raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_ENTRIES")

        seen_exact: Set[str] = set()
        seen_casefold: Set[str] = set()
        total_comp = 0
        total_uncomp = 0

        for info in infos:
            raw_name = info.filename
            if (
                not raw_name
                or "\\" in raw_name
                or raw_name.startswith("/")
                or ":" in raw_name
                or "%" in raw_name
                or any(ord(ch) < 32 for ch in raw_name)
            ):
                raise _ScannerRejection("UNSAFE_XLSX_ZIP_ENTRY_PATH")

            stripped_name = raw_name.rstrip("/")
            norm_name = posixpath.normpath(stripped_name) if stripped_name else ""
            if not norm_name or norm_name in (".", "..") or ".." in norm_name.split("/") or norm_name != stripped_name:
                raise _ScannerRejection("UNSAFE_XLSX_ZIP_ENTRY_PATH")

            # Reject POSIX symlinks stored in ZIP external_attr
            if ((info.external_attr >> 16) & 0o170000) == 0o120000:
                raise _ScannerRejection("UNSAFE_XLSX_ZIP_SYMLINK")

            lower_norm = norm_name.lower()
            if raw_name in seen_exact or lower_norm in seen_casefold:
                raise _ScannerRejection("DUPLICATE_OR_AMBIGUOUS_ZIP_ENTRY")
            seen_exact.add(raw_name)
            seen_casefold.add(lower_norm)

            if any(part in lower_norm for part in XLSX_FORBIDDEN_ZIP_PARTS):
                raise _ScannerRejection("UNSUPPORTED_XLSX_MACRO_OR_EMBEDDED_CONTENT")

            comp_sz = max(0, info.compress_size)
            total_comp += comp_sz
            remaining = contracts.MAX_XLSX_TOTAL_DECOMPRESSED_BYTES - total_uncomp
            if remaining < 0:
                raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_BYTES")

            with zf.open(info, "r") as member:
                data = member.read(remaining + 1)

            actual_uncomp = len(data)
            if actual_uncomp > remaining:
                raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_BYTES")
            if comp_sz > 0 and actual_uncomp > max(16384, comp_sz * contracts.MAX_ARCHIVE_EXPANSION_RATIO):
                raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_RATIO")

            if lower_norm.endswith((".xml", ".rels")):
                _assert_no_xml_doctype_or_entity(data)

            members[norm_name] = data
            total_uncomp += actual_uncomp

        if total_comp > 0 and total_uncomp > max(65536, total_comp * contracts.MAX_ARCHIVE_EXPANSION_RATIO):
            raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_RATIO")

    if "[Content_Types].xml" not in members or "_rels/.rels" not in members:
        raise _ScannerRejection("MALFORMED_XLSX_PACKAGE_STRUCTURE")

    defaults_by_ext, overrides_by_part = _parse_ooxml_content_types(members["[Content_Types].xml"])
    root_rels = _parse_ooxml_relationships(
        members["_rels/.rels"],
        base_dir="",
        members=members,
        allow_external_hyperlinks=False,
        required_prefix="xl/",
    )

    office_doc_targets = [
        target for _rid, (rtype, target) in root_rels.items() if rtype == OOXML_OFFICE_DOC_REL_TYPE
    ]
    if len(office_doc_targets) != 1 or office_doc_targets[0] is None:
        raise _ScannerRejection("MALFORMED_XLSX_PACKAGE_STRUCTURE")

    workbook_part = office_doc_targets[0]
    if not workbook_part.lower().endswith(".xml"):
        raise _ScannerRejection("MALFORMED_XLSX_PACKAGE_STRUCTURE")
    wb_ctype = overrides_by_part.get(workbook_part.lower())
    if wb_ctype is not None and wb_ctype not in OOXML_WORKBOOK_CONTENT_TYPES:
        raise _ScannerRejection("UNSUPPORTED_XLSX_CONTENT_TYPE")

    wb_rels_part = _rels_path_for_part(workbook_part)
    if wb_rels_part not in members:
        raise _ScannerRejection("MISSING_OR_INVALID_XLSX_RELATIONSHIP")

    wb_dir = posixpath.dirname(workbook_part)
    wb_rels = _parse_ooxml_relationships(
        members[wb_rels_part],
        base_dir=wb_dir,
        members=members,
        allow_external_hyperlinks=False,
        required_prefix=f"{wb_dir}/" if wb_dir else None,
    )

    wb_root = _parse_xlsx_xml(members[workbook_part], "MALFORMED_XLSX_PACKAGE_STRUCTURE")
    sheet_rids: List[str] = []
    seen_rids: Set[str] = set()
    seen_sheet_ids: Set[str] = set()
    for elem in wb_root.iter():
        if elem.tag.rsplit("}", 1)[-1] != "sheet":
            continue
        rid = elem.attrib.get(OOXML_REL_OFFICE_ID_ATTR) or ""
        sheet_id = (elem.attrib.get("sheetId") or "").strip()
        if not rid or rid != rid.strip() or not sheet_id:
            raise _ScannerRejection("MISSING_OR_INVALID_XLSX_RELATIONSHIP")
        if rid in seen_rids or sheet_id in seen_sheet_ids:
            raise _ScannerRejection("AMBIGUOUS_XLSX_RELATIONSHIP")
        seen_rids.add(rid)
        seen_sheet_ids.add(sheet_id)
        sheet_rids.append(rid)

    if not sheet_rids:
        raise _ScannerRejection("EMPTY_WORKBOOK")
    if len(sheet_rids) > MAX_XLSX_WORKSHEETS:
        raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_SHEETS")

    referenced_ws_parts: Set[str] = set()
    total_merge_cells = 0

    for rid in sheet_rids:
        rel_entry = wb_rels.get(rid)
        if rel_entry is None:
            raise _ScannerRejection("MISSING_OR_INVALID_XLSX_RELATIONSHIP")
        rel_type, target_part = rel_entry
        if rel_type != OOXML_WORKSHEET_REL_TYPE:
            raise _ScannerRejection("UNSUPPORTED_XLSX_WORKSHEET_RELATIONSHIP")
        if target_part is None or not target_part.lower().endswith(".xml"):
            raise _ScannerRejection("MISSING_OR_INVALID_XLSX_RELATIONSHIP")
        if target_part in referenced_ws_parts:
            raise _ScannerRejection("AMBIGUOUS_XLSX_RELATIONSHIP")

        ct_override = overrides_by_part.get(target_part.lower())
        if ct_override is not None:
            if ct_override != OOXML_WORKSHEET_CONTENT_TYPE:
                raise _ScannerRejection("UNSUPPORTED_XLSX_CONTENT_TYPE")
        elif defaults_by_ext.get("xml") not in ("application/xml", OOXML_WORKSHEET_CONTENT_TYPE):
            raise _ScannerRejection("UNSUPPORTED_XLSX_CONTENT_TYPE")

        sheet_rels_part = _rels_path_for_part(target_part)
        if sheet_rels_part in members:
            sheet_dir = posixpath.dirname(target_part)
            _parse_ooxml_relationships(
                members[sheet_rels_part],
                base_dir=sheet_dir,
                members=members,
                allow_external_hyperlinks=True,
                required_prefix=f"{wb_dir}/" if wb_dir else None,
            )

        sheet_merge_cells = _validate_xlsx_worksheet_xml(members[target_part])
        total_merge_cells += sheet_merge_cells
        if total_merge_cells > MAX_XLSX_TOTAL_MERGE_RANGE_CELLS:
            raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_MERGE_CELLS")
        referenced_ws_parts.add(target_part)

    # Reject orphan worksheet relationships in workbook.xml.rels and validate any extra xl/worksheets/*.xml
    unreferenced_ws_rels = [
        rid for rid, (rtype, _tgt) in wb_rels.items() if rtype == OOXML_WORKSHEET_REL_TYPE and rid not in seen_rids
    ]
    if unreferenced_ws_rels:
        raise _ScannerRejection("AMBIGUOUS_XLSX_RELATIONSHIP")

    extra_ws_parts = [
        name
        for name in members
        if name.lower().startswith("xl/worksheets/") and name.lower().endswith(".xml") and name not in referenced_ws_parts
    ]
    if len(referenced_ws_parts) + len(extra_ws_parts) > MAX_XLSX_WORKSHEETS:
        raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_SHEETS")
    for extra_part in extra_ws_parts:
        sheet_merge_cells = _validate_xlsx_worksheet_xml(members[extra_part])
        total_merge_cells += sheet_merge_cells
        if total_merge_cells > MAX_XLSX_TOTAL_MERGE_RANGE_CELLS:
            raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_MERGE_CELLS")


def _scan_xlsx_bytes(
    raw_bytes: bytes,
    dataset_id: str,
    buckets: Dict[Tuple[str, str, str, str], int],
    flagged_rows: Set[int],
    budget: _TextBudget,
) -> Tuple[int, int]:
    """Deep dual-pass XLSX scanner traversing populated cells only (zero sparse empty-cell allocation)."""
    _validate_xlsx_zip_package(raw_bytes)

    wb_f = openpyxl.load_workbook(io.BytesIO(raw_bytes), read_only=False, data_only=False)
    wb_v = openpyxl.load_workbook(io.BytesIO(raw_bytes), read_only=False, data_only=True)
    try:
        # 1. Sheet names & defined names
        for s_name in wb_f.sheetnames:
            _scan_text_cell(
                str(s_name),
                "exclusions_summary",
                1,
                buckets,
                flagged_rows,
                budget,
                location_type="xlsx_sheet_name",
                check_pincode=True,
            )

        defined_names_iter = (
            wb_f.defined_names.values()
            if hasattr(wb_f.defined_names, "values")
            else getattr(wb_f.defined_names, "definedName", ())
        )
        for defn in defined_names_iter:
            _scan_text_cell(str(defn.name or ""), "exclusions_summary", 1, buckets, flagged_rows, budget, location_type="xlsx_defined_name", check_pincode=True)
            _scan_text_cell(str(defn.attr_text or ""), "exclusions_summary", 1, buckets, flagged_rows, budget, location_type="xlsx_defined_name", check_pincode=True)

        # 2. Workbook document properties
        props = wb_f.properties
        if props is not None:
            for attr in ("creator", "lastModifiedBy", "title", "subject", "description", "keywords", "category", "comments"):
                pval = getattr(props, attr, None)
                if pval:
                    _scan_text_cell(str(pval), "exclusions_summary", 1, buckets, flagged_rows, budget, location_type="xlsx_metadata", check_pincode=True)

        total_rows = 0
        max_cols = 0
        non_empty_sheets = 0
        total_populated_cells = 0

        for ws_f, ws_v in zip(wb_f.worksheets, wb_v.worksheets):
            # 3. Print headers & footers
            for hf_name in ("oddHeader", "oddFooter", "evenHeader", "evenFooter", "firstHeader", "firstFooter"):
                hf_obj = getattr(ws_f, hf_name, None)
                if hf_obj is not None:
                    for side in ("left", "center", "right"):
                        part = getattr(hf_obj, side, None)
                        txt = getattr(part, "text", None) if part is not None else None
                        if txt:
                            _scan_text_cell(str(txt), "exclusions_summary", 1, buckets, flagged_rows, budget, location_type="xlsx_header_footer", check_pincode=True)

            # 4. Inspect ONLY populated coordinates in _cells (never ws.cell(r, c) over empty rectangle!)
            populated_coords = sorted(set(ws_f._cells.keys()) | set(ws_v._cells.keys()))
            if len(populated_coords) > MAX_XLSX_POPULATED_CELLS_PER_SHEET:
                raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_CELLS")
            total_populated_cells += len(populated_coords)
            if total_populated_cells > MAX_XLSX_TOTAL_POPULATED_CELLS:
                raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_CELLS")
            if not populated_coords:
                continue

            sheet_max_row = max(r for r, _ in populated_coords)
            sheet_max_col = max(c for _, c in populated_coords)
            if sheet_max_row > MAX_XLSX_LOGICAL_ROWS_PER_SHEET or sheet_max_col > MAX_XLSX_LOGICAL_COLS_PER_SHEET:
                raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_XLSX_DIMENSION")

            rows_by_idx: Dict[int, Dict[int, Any]] = {}
            for r_idx, c_idx in populated_coords:
                cell_f = ws_f._cells.get((r_idx, c_idx))
                cell_v = ws_v._cells.get((r_idx, c_idx))
                val_v = cell_v.value if cell_v is not None else None
                val_f = cell_f.value if cell_f is not None else None

                if cell_f is not None and cell_f.comment is not None:
                    if cell_f.comment.text:
                        _scan_text_cell(str(cell_f.comment.text), "resolution_summary", r_idx, buckets, flagged_rows, budget, location_type="xlsx_comment", check_pincode=True)
                    if cell_f.comment.author:
                        _scan_text_cell(str(cell_f.comment.author), "resolution_summary", r_idx, buckets, flagged_rows, budget, location_type="xlsx_comment", check_pincode=True)

                if cell_f is not None and cell_f.hyperlink is not None:
                    for h_attr in ("target", "location", "tooltip"):
                        h_val = getattr(cell_f.hyperlink, h_attr, None)
                        if h_val:
                            _scan_text_cell(str(h_val), "resolution_summary", r_idx, buckets, flagged_rows, budget, location_type="xlsx_hyperlink", check_pincode=True)

                if isinstance(val_f, str) and val_f.startswith("="):
                    _scan_text_cell(val_f, "resolution_summary", r_idx, buckets, flagged_rows, budget, location_type="xlsx_formula", check_pincode=True)

                eff_val = val_v if val_v is not None else val_f
                if eff_val is not None:
                    rows_by_idx.setdefault(r_idx, {})[c_idx] = eff_val

            if not rows_by_idx:
                continue
            non_empty_sheets += 1
            header_row_map = rows_by_idx.get(1, {})
            headers = [header_row_map.get(c) for c in range(1, sheet_max_col + 1)]
            data_rows_iter = (
                [rows_by_idx[r_idx].get(c) for c in range(1, sheet_max_col + 1)]
                for r_idx in sorted(r for r in rows_by_idx if r > 1)
            )
            s_rows, s_cols = _scan_tabular_rows(headers, data_rows_iter, dataset_id, buckets, flagged_rows, budget)
            total_rows += s_rows
            max_cols = max(max_cols, s_cols)

        if non_empty_sheets == 0:
            _record_violation(buckets, "CP-02", "EMPTY_WORKBOOK", "dataset", "resolution_summary")
            flagged_rows.add(1)
        return total_rows, max_cols
    finally:
        wb_f.close()
        wb_v.close()


def _scan_txt_bytes(
    raw_bytes: bytes,
    _dataset_id: str,
    buckets: Dict[Tuple[str, str, str, str], int],
    flagged_rows: Set[int],
    budget: _TextBudget,
) -> Tuple[int, int]:
    """Scans UTF-8 documentary text lines strictly under bounded budget."""
    if b"\x00" in raw_bytes:
        raise _ScannerRejection("MALFORMED_TEXT_NUL_BYTE")
    text = raw_bytes.decode("utf-8-sig", errors="strict")
    budget.consume(text)
    lines = text.splitlines()
    if not any(line.strip() for line in lines):
        _record_violation(buckets, "CP-02", "EMPTY_TEXT_DOCUMENT", "dataset", "exclusions_summary")
        flagged_rows.add(1)
        return 0, 1

    non_empty = 0
    for idx, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        non_empty += 1
        _scan_text_cell(
            line,
            "exclusions_summary",
            idx,
            buckets,
            flagged_rows,
            budget,
            location_type="line",
            check_pincode=True,
            allow_negated_entity_context=True,
        )
    return non_empty, 1


def _find_preceding_dict_bytes(raw_bytes: bytes, stream_kw_pos: int) -> bytes:
    """Locates the immediately preceding PDF << ... >> stream dictionary backwards from 'stream'."""
    window_start = max(0, stream_kw_pos - 4096)
    segment = raw_bytes[window_start:stream_kw_pos].rstrip()
    if not segment.endswith(b">>"):
        return b""
    depth = 0
    i = len(segment) - 2
    while i >= 0:
        if segment[i:i + 2] == b">>":
            depth += 1
            i -= 2
            continue
        if segment[i:i + 2] == b"<<":
            depth -= 1
            if depth == 0:
                return segment[i:]
            i -= 2
            continue
        i -= 1
    return b""


def _assert_pdf_filters_supported(chunk: bytes) -> None:
    """Rejects any PDF stream filter declaration other than FlateDecode."""
    for match in PDF_FILTER_DECL_RE.finditer(chunk):
        array_body, single_name = match.group(1), match.group(2)
        if single_name is not None:
            names = [single_name.decode("ascii", errors="ignore")]
        else:
            names = [m.group(1).decode("ascii", errors="ignore") for m in PDF_FILTER_NAME_RE.finditer(array_body or b"")]
        if not names or names != ["FlateDecode"]:
            raise _ScannerRejection("UNSUPPORTED_PDF_FILTER")


def _extract_balanced_pdf_literals(chunk: bytes) -> List[bytes]:
    """Extracts raw PDF parenthesized literal strings respecting nested parens and backslash escapes."""
    out: List[bytes] = []
    n = len(chunk)
    i = 0
    while i < n:
        if chunk[i] == ord("("):
            # Ignore parens inside xref or obviously invalid binary noise? Collect balanced up to 64KiB
            buf = bytearray()
            depth = 1
            i += 1
            while i < n and depth > 0 and len(buf) <= 65536:
                b = chunk[i]
                if b == ord("\\") and i + 1 < n:
                    nxt = chunk[i + 1]
                    buf.extend((b, nxt))
                    i += 2
                    continue
                if b == ord("("):
                    depth += 1
                elif b == ord(")"):
                    depth -= 1
                    if depth == 0:
                        i += 1
                        break
                buf.append(b)
                i += 1
            if depth == 0 and buf:
                out.append(bytes(buf))
            continue
        i += 1
    return out


def _unescape_pdf_literal(raw_lit: bytes) -> bytes:
    """Decodes PDF escape sequences (\\(, \\), \\\\, \\n, \\r, \\t, octal \\ddd) into raw string bytes."""
    out = bytearray()
    n = len(raw_lit)
    i = 0
    esc_map = {ord("n"): 10, ord("r"): 13, ord("t"): 9, ord("b"): 8, ord("f"): 12, ord("("): 40, ord(")"): 41, ord("\\"): 92}
    while i < n:
        b = raw_lit[i]
        if b != ord("\\"):
            out.append(b)
            i += 1
            continue
        i += 1
        if i >= n:
            break
        nxt = raw_lit[i]
        if nxt in esc_map:
            out.append(esc_map[nxt])
            i += 1
        elif nxt in (10, 13):
            if nxt == 13 and i + 1 < n and raw_lit[i + 1] == 10:
                i += 2
            else:
                i += 1
        elif 48 <= nxt <= 55:
            oct_digits = bytes([nxt])
            i += 1
            for _ in range(2):
                if i < n and 48 <= raw_lit[i] <= 55:
                    oct_digits += bytes([raw_lit[i]])
                    i += 1
                else:
                    break
            out.append(int(oct_digits, 8) & 0xFF)
        else:
            out.append(nxt)
            i += 1
    return bytes(out)


def _assert_printable_decoded(decoded: str, *, source_kind: str) -> str:
    """Ensures decoded PDF text is human-readable text rather than glyph-ID / control noise."""
    if not decoded:
        return ""
    printable = sum(1 for ch in decoded if ch in ("\n", "\r", "\t") or (ord(ch) >= 32 and ord(ch) != 127))
    if (printable / len(decoded)) < 0.85:
        if source_kind == "hex":
            raise _ScannerRejection("UNDECODABLE_PDF_HEX_TEXT")
        raise _ScannerRejection("UNDECODABLE_PDF_BINARY_LITERAL")
    return decoded


def _decode_pdf_text_bytes(raw: bytes, *, source_kind: str) -> str:
    """Safely decodes UTF-16BE or printable ASCII/UTF-8 PDF string bytes; rejects opaque encodings."""
    if raw.startswith(b"\xfe\xff"):
        try:
            decoded = raw[2:].decode("utf-16-be", errors="strict")
        except UnicodeDecodeError as exc:
            raise _ScannerRejection("UNDECODABLE_PDF_UTF16_STRING") from exc
        return _assert_printable_decoded(decoded, source_kind=source_kind)

    if len(raw) >= 4 and len(raw) % 2 == 0 and all(b == 0 for b in raw[::2]):
        try:
            decoded = raw.decode("utf-16-be", errors="strict")
        except UnicodeDecodeError as exc:
            raise _ScannerRejection("UNDECODABLE_PDF_UTF16_STRING") from exc
        return _assert_printable_decoded(decoded, source_kind=source_kind)

    printable_cnt = sum(1 for b in raw if 32 <= b <= 126 or b in (9, 10, 13) or b >= 160)
    if raw and (printable_cnt / len(raw)) < 0.85:
        if source_kind == "hex":
            raise _ScannerRejection("UNDECODABLE_PDF_HEX_TEXT")
        raise _ScannerRejection("UNDECODABLE_PDF_BINARY_LITERAL")

    try:
        decoded = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        decoded = raw.decode("latin-1", errors="strict")
    return _assert_printable_decoded(decoded, source_kind=source_kind)


def _extract_pdf_text_lines(raw_bytes: bytes, budget: _TextBudget) -> List[str]:
    """Fail-closed PDF parser inspecting filters, FlateDecode streams, UTF-16BE literals, and hex strings."""
    if not raw_bytes.startswith(b"%PDF-") or b"%%EOF" not in raw_bytes[-2048:]:
        raise _ScannerRejection("UNSCANNABLE_OR_MALFORMED_PDF_STRUCTURE")
    if PDF_UNSUPPORTED_DOC_TOKEN_RE.search(raw_bytes):
        raise _ScannerRejection("UNSCANNABLE_OR_ENCRYPTED_PDF")

    _assert_pdf_filters_supported(raw_bytes)

    inspect_chunks: List[bytes] = []
    uncompressed_mask = bytearray(raw_bytes)
    total_decomp = 0
    cursor = 0

    while True:
        stream_match = PDF_STREAM_KW_RE.search(raw_bytes, cursor)
        if stream_match is None:
            break
        kw_pos = stream_match.start()
        body_start = stream_match.end()
        end_pos = raw_bytes.find(b"endstream", body_start)
        if end_pos < 0:
            raise _ScannerRejection("CORRUPTED_PDF_UNTERMINATED_STREAM")
        cursor = end_pos + len(b"endstream")

        payload = raw_bytes[body_start:end_pos].rstrip(b"\r\n")
        dict_bytes = _find_preceding_dict_bytes(raw_bytes, kw_pos)
        _assert_pdf_filters_supported(dict_bytes)

        is_flate = bool(PDF_FILTER_DECL_RE.search(dict_bytes))
        if is_flate:
            # Blank compressed payload from raw_bytes so compressed deflate bytes are never scanned raw
            uncompressed_mask[body_start:end_pos] = b" " * (end_pos - body_start)
            remaining_total = contracts.MAX_PDF_TOTAL_DECOMPRESSED_BYTES - total_decomp
            max_stream = min(contracts.MAX_PDF_STREAM_BYTES, remaining_total)
            if max_stream <= 0:
                raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_PDF_TOTAL")
            try:
                dobj = zlib.decompressobj()
                decomp = dobj.decompress(payload, max_stream + 1)
                if not dobj.eof:
                    tail = dobj.flush(1)
                    if tail or not dobj.eof:
                        raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_PDF_STREAM")
            except zlib.error as exc:
                raise _ScannerRejection("CORRUPTED_OR_UNDECODABLE_PDF_STREAM") from exc

            if len(decomp) > max_stream:
                raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_PDF_STREAM")
            if len(decomp) > max(4096, len(payload) * contracts.MAX_ARCHIVE_EXPANSION_RATIO):
                raise _ScannerRejection("RESOURCE_LIMIT_EXCEEDED_PDF_RATIO")

            total_decomp += len(decomp)
            if PDF_UNSUPPORTED_DOC_TOKEN_RE.search(decomp):
                raise _ScannerRejection("UNSCANNABLE_OR_ENCRYPTED_PDF")
            _assert_pdf_filters_supported(decomp)
            inspect_chunks.append(decomp)

    inspect_chunks.insert(0, bytes(uncompressed_mask))

    lines: List[str] = []
    for chunk in inspect_chunks:
        cleaned_chunk = PDF_ID_TRAILER_RE.sub(b"", chunk)
        for raw_lit in _extract_balanced_pdf_literals(cleaned_chunk):
            text = _decode_pdf_text_bytes(_unescape_pdf_literal(raw_lit), source_kind="literal").strip()
            if text:
                budget.consume(text)
                lines.append(text)

        for hex_match in PDF_HEX_TOKEN_RE.finditer(cleaned_chunk):
            hex_clean = re.sub(rb"\s+", b"", hex_match.group(1))
            if len(hex_clean) % 2 == 1:
                hex_clean += b"0"
            raw_hex = bytes.fromhex(hex_clean.decode("ascii"))
            if not raw_hex:
                continue
            text = _decode_pdf_text_bytes(raw_hex, source_kind="hex").strip()
            if text:
                budget.consume(text)
                lines.append(text)

    if not lines:
        raise _ScannerRejection("NO_EXTRACTABLE_PDF_TEXT_FAIL_CLOSED")
    return lines


def _scan_pdf_bytes(
    raw_bytes: bytes,
    _dataset_id: str,
    buckets: Dict[Tuple[str, str, str, str], int],
    flagged_rows: Set[int],
    budget: _TextBudget,
) -> Tuple[int, int]:
    """Scans extracted PDF text strings fail-closed without silent pass on unreadable encodings."""
    text_lines = _extract_pdf_text_lines(raw_bytes, budget)
    for idx, line in enumerate(text_lines, start=1):
        _scan_text_cell(
            line,
            "exclusions_summary",
            idx,
            buckets,
            flagged_rows,
            budget,
            location_type="pdf_text",
            check_pincode=True,
            allow_negated_entity_context=True,
        )
    return len(text_lines), 1


_FORMAT_SCANNERS: Dict[str, Callable[[bytes, str, Dict[Tuple[str, str, str, str], int], Set[int], _TextBudget], Tuple[int, int]]] = {
    "csv": _scan_csv_bytes,
    "xlsx": _scan_xlsx_bytes,
    "txt": _scan_txt_bytes,
    "pdf": _scan_pdf_bytes,
}


def _map_to_sql_allowed_fields(violations: Sequence[RedactedViolation]) -> List[str]:
    """Maps offending field labels strictly into the 86 SQL-allowlisted identifiers."""
    mapped: Set[str] = set()
    for item in violations:
        if item.field_name in ALLOWED_SQL_FIELD_IDS:
            mapped.add(item.field_name)
        elif item.field_name in FIELD_ALLOWLIST_FALLBACK:
            mapped.add(FIELD_ALLOWLIST_FALLBACK[item.field_name])
        else:
            mapped.add("resolution_summary")
    return sorted(mapped)


def _build_sql_quarantine_payload(violations: Sequence[RedactedViolation], flagged_rows: Set[int]) -> Dict[str, Any]:
    """Constructs the exact 6-key PII_BLOCK JSONB payload accepted by staging.dq_quarantine triggers."""
    top_rule = min(violations, key=lambda v: RULE_PRIORITY.get(v.rule_id, 99)).rule_id
    return {
        "schema_version": "1",
        "redacted": True,
        "raw_sample_stored": False,
        "flagged_rule": top_rule if top_rule != "CP-01" else "CP-02",
        "flagged_field_names": _map_to_sql_allowed_fields(violations),
        "flagged_row_count": max(1, len(flagged_rows)),
    }


def payload_contains_synthetic_marker(raw_bytes: bytes, file_ext: str) -> bool:
    """Checks fail-closed whether payload text contains an explicit uppercase 'SYNTHETIC' label."""
    ext = file_ext.lstrip(".").lower()
    if not raw_bytes or len(raw_bytes) > contracts.MAX_INPUT_FILE_BYTES:
        return False

    try:
        if ext in ("csv", "txt"):
            text = raw_bytes.decode("utf-8-sig", errors="strict")
            return "SYNTHETIC" in text

        if ext == "pdf":
            budget = _TextBudget(contracts.MAX_EXTRACTED_TEXT_BYTES)
            lines = _extract_pdf_text_lines(raw_bytes, budget)
            return any("SYNTHETIC" in ln for ln in lines)

        if ext == "xlsx":
            total_xml_bytes = 0
            with zipfile.ZipFile(io.BytesIO(raw_bytes), "r") as zf:
                infos = zf.infolist()
                if len(infos) > contracts.MAX_XLSX_ZIP_ENTRIES:
                    return False
                for info in infos:
                    name_low = info.filename.lower()
                    if not (
                        name_low == "xl/sharedstrings.xml"
                        or (name_low.startswith("xl/worksheets/") and name_low.endswith(".xml"))
                    ):
                        continue
                    total_xml_bytes += info.file_size
                    if total_xml_bytes > contracts.MAX_XLSX_TOTAL_DECOMPRESSED_BYTES:
                        return False
                    with zf.open(info, "r") as member:
                        chunk = member.read(contracts.MAX_XLSX_TOTAL_DECOMPRESSED_BYTES + 1)
                    if len(chunk) > contracts.MAX_XLSX_TOTAL_DECOMPRESSED_BYTES:
                        return False
                    if "SYNTHETIC" in chunk.decode("utf-8", errors="ignore"):
                        return True
            return False
    except Exception:
        return False

    return False


def _scan_verified_bytes(
    raw_bytes: bytes,
    dataset_id: str,
    file_ext: str,
    *,
    allowed_formats: Optional[Dict[str, FrozenSet[str]]] = None,
) -> PiiScanResult:
    """Internal byte-buffer scanner operating on pre-verified immutable bytes (AUD-05 TOCTOU-safe)."""
    ext = file_ext.lstrip(".").lower()
    format_map = SUPPORTED_DATASET_FORMATS if allowed_formats is None else allowed_formats
    allowed_exts = format_map.get(dataset_id, frozenset())
    scanner = _FORMAT_SCANNERS.get(ext) if ext in allowed_exts else None
    if scanner is None:
        violations = [RedactedViolation("CP-02", "UNSUPPORTED_FILE_FORMAT", "file", "resolution_summary", 1)]
        return PiiScanResult(
            status=OUTCOME_FAIL_PII_REJECTED,
            dataset_id=dataset_id,
            file_format=ext.upper() or "UNKNOWN",
            row_count=0,
            column_count=0,
            total_violation_hits=1,
            flagged_row_count=1,
            violations=violations,
            sql_quarantine_payload=_build_sql_quarantine_payload(violations, {1}),
        )

    if len(raw_bytes) > contracts.MAX_INPUT_FILE_BYTES:
        violations = [RedactedViolation("CP-02", "RESOURCE_LIMIT_EXCEEDED", "file", "resolution_summary", 1)]
        return PiiScanResult(
            status=OUTCOME_FAIL_PII_REJECTED,
            dataset_id=dataset_id,
            file_format=ext.upper(),
            row_count=0,
            column_count=0,
            total_violation_hits=1,
            flagged_row_count=1,
            violations=violations,
            sql_quarantine_payload=_build_sql_quarantine_payload(violations, {1}),
        )

    buckets: Dict[Tuple[str, str, str, str], int] = {}
    flagged_rows: Set[int] = set()
    budget = _TextBudget(contracts.MAX_EXTRACTED_TEXT_BYTES)
    try:
        row_count, col_count = scanner(raw_bytes, dataset_id, buckets, flagged_rows, budget)
    except _ScannerRejection as rej:
        _record_violation(buckets, rej.rule_id, rej.match_type, "file", "resolution_summary")
        flagged_rows.add(1)
        row_count, col_count = 0, 0
    except Exception:
        _record_violation(buckets, "CP-02", "UNREADABLE_OR_MALFORMED_FILE", "file", "resolution_summary")
        flagged_rows.add(1)
        row_count, col_count = 0, 0

    violations = [
        RedactedViolation(
            rule_id=rule_id,
            match_type=match_type,
            location_type=location_type,
            field_name=field_name,
            hit_count=count,
        )
        for (rule_id, match_type, location_type, field_name), count in sorted(buckets.items())
    ]

    if not violations:
        return PiiScanResult(
            status=OUTCOME_PASS_ZERO_PII,
            dataset_id=dataset_id,
            file_format=ext.upper(),
            row_count=row_count,
            column_count=col_count,
            total_violation_hits=0,
            flagged_row_count=0,
            violations=[],
            sql_quarantine_payload=None,
        )

    total_hits = sum(v.hit_count for v in violations)
    return PiiScanResult(
        status=OUTCOME_FAIL_PII_REJECTED,
        dataset_id=dataset_id,
        file_format=ext.upper(),
        row_count=row_count,
        column_count=col_count,
        total_violation_hits=total_hits,
        flagged_row_count=max(1, len(flagged_rows)),
        violations=violations,
        sql_quarantine_payload=_build_sql_quarantine_payload(violations, flagged_rows),
    )


def scan_file_for_pii(
    path: Union[Path, str],
    dataset_id: str,
    *,
    base_dir: Optional[Union[Path, str]] = None,
    approved_scr: Optional[str] = None,
) -> PiiScanResult:
    """Governed entrypoint enforcing Track 1 scope and fixture containment prior to byte scanning."""
    ext = Path(path).suffix.lstrip(".").lower() or "UNKNOWN"
    scope_ok, _ = validate_dataset_scope(dataset_id, approved_scr)
    if not scope_ok:
        violations = [RedactedViolation("CP-01", "UNAPPROVED_DATASET_SCOPE", "scope", "resolution_summary", 1)]
        return PiiScanResult(
            status=OUTCOME_REJECTED_CONTRACT,
            dataset_id=sanitize_dataset_id(dataset_id) or REDACTED_DATASET_ID,
            file_format=ext.upper(),
            row_count=0,
            column_count=0,
            total_violation_hits=1,
            flagged_row_count=1,
            violations=violations,
            sql_quarantine_payload=None,
        )

    try:
        resolved_path = validate_contained_file(path, base_dir=base_dir)
        raw_bytes = read_bounded_bytes(resolved_path, contracts.MAX_INPUT_FILE_BYTES, label="Payload")
    except (ValueError, OSError):
        violations = [RedactedViolation("CP-02", "PATH_OR_READ_REJECTED", "file", "resolution_summary", 1)]
        return PiiScanResult(
            status=OUTCOME_REJECTED_CONTRACT,
            dataset_id=dataset_id,
            file_format=ext.upper(),
            row_count=0,
            column_count=0,
            total_violation_hits=1,
            flagged_row_count=1,
            violations=violations,
            sql_quarantine_payload=None,
        )

    return _scan_verified_bytes(raw_bytes, dataset_id, resolved_path.suffix.lstrip("."))
