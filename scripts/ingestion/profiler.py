"""Stage 3B Dataset Profiler & Reference Domain Discovery Engine (T1-008).

Profiles CSV/XLSX extracts for PM01, PM05, PM06 to quantify completeness,
case-folded PK collisions (CF-08), VARCHAR(20) width overflows (CF-01/CF-03),
referential join coverage against PM01.unit_id, and candidate reference codes.
"""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Union

import openpyxl

from scripts.ingestion.normalizer import (
    DATASET_PK_COLUMN,
    ENGINEER_POLICY_OPT_C3_EXCLUDE,
    normalize_and_validate_rows,
)


@dataclass
class DatasetProfileReport:
    """Comprehensive Stage 3B profiling summary for a single dataset extract."""

    dataset_id: str
    row_count: int
    column_names: List[str]
    null_counts_by_column: Dict[str, int]
    distinct_canonical_pks: int
    case_folded_collision_count: int
    varchar_overflow_count: int
    fk_orphan_count: int
    accepted_row_count: int
    quarantined_row_count: int
    discovered_reference_values: Dict[str, List[str]] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "dataset_id": self.dataset_id,
            "row_count": self.row_count,
            "column_names": self.column_names,
            "null_counts_by_column": self.null_counts_by_column,
            "distinct_canonical_pks": self.distinct_canonical_pks,
            "case_folded_collision_count": self.case_folded_collision_count,
            "varchar_overflow_count": self.varchar_overflow_count,
            "fk_orphan_count": self.fk_orphan_count,
            "accepted_row_count": self.accepted_row_count,
            "quarantined_row_count": self.quarantined_row_count,
            "discovered_reference_values": self.discovered_reference_values,
        }


def load_tabular_rows_from_file(file_path: Union[Path, str]) -> List[Dict[str, Any]]:
    """Loads tabular rows from a verified CSV or XLSX file into a list of dictionaries."""
    p = Path(file_path)
    ext = p.suffix.lstrip(".").lower()
    if ext == "csv":
        text = p.read_text(encoding="utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        return [dict(row) for row in reader]
    if ext == "xlsx":
        wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
        try:
            ws = wb.worksheets[0]
            rows_iter = ws.iter_rows(values_only=True)
            headers_raw = next(rows_iter, None)
            if not headers_raw:
                return []
            headers = [str(h).strip() if h is not None else f"col_{i}" for i, h in enumerate(headers_raw)]
            records: List[Dict[str, Any]] = []
            for row_vals in rows_iter:
                if row_vals is None or all(v is None or str(v).strip() == "" for v in row_vals):
                    continue
                rec = {
                    headers[i]: (str(v).strip() if v is not None else "")
                    for i, v in enumerate(row_vals)
                    if i < len(headers)
                }
                records.append(rec)
            return records
        finally:
            wb.close()
    raise ValueError(f"Unsupported tabular format for profiler: .{ext}")


def profile_dataset_rows(
    dataset_id: str,
    rows: Sequence[Dict[str, Any]],
    *,
    known_unit_ids: Optional[Set[str]] = None,
    engineer_policy: str = ENGINEER_POLICY_OPT_C3_EXCLUDE,
) -> DatasetProfileReport:
    """Profiles tabular rows using the canonical normalizer and extracts domain statistics."""
    if dataset_id not in DATASET_PK_COLUMN:
        raise ValueError(f"Unsupported dataset_id for tabular profiling: {dataset_id}")

    col_names: List[str] = list(rows[0].keys()) if rows else []
    null_counts: Dict[str, int] = {c: 0 for c in col_names}
    for r in rows:
        for c in col_names:
            val = r.get(c)
            if val is None or str(val).strip() == "":
                null_counts[c] = null_counts.get(c, 0) + 1

    norm_res = normalize_and_validate_rows(
        dataset_id,
        rows,
        known_unit_ids=known_unit_ids,
        engineer_policy=engineer_policy,
    )

    collisions = sum(1 for q in norm_res.quarantined_rows if q.violation_code == "CF08_CASE_FOLDED_PK_COLLISION")
    overflows = sum(1 for q in norm_res.quarantined_rows if q.violation_code == "CF01_CF03_VARCHAR_WIDTH_OVERFLOW")
    orphans = sum(1 for q in norm_res.quarantined_rows if q.violation_code == "ORPHAN_UNIT_ID_FK")

    ref_cols_by_dataset: Dict[str, Sequence[str]] = {
        "PM01": ("client_segment", "product_family", "control_type", "lifecycle_status", "region"),
        "PM04": ("model_type",),
        "PM05": ("contract_type", "renewal_status"),
        "PM06": ("ticket_type", "failure_mode", "severity", "ticket_status"),
    }
    discovered: Dict[str, List[str]] = {}
    for ref_col in ref_cols_by_dataset.get(dataset_id, ()):
        vals = sorted({
            str(r.get(ref_col, "")).strip()
            for r in norm_res.accepted_rows
            if str(r.get(ref_col, "")).strip()
        })
        if vals:
            discovered[ref_col] = vals

    return DatasetProfileReport(
        dataset_id=dataset_id,
        row_count=len(rows),
        column_names=col_names,
        null_counts_by_column=null_counts,
        distinct_canonical_pks=len(norm_res.normalized_keys),
        case_folded_collision_count=collisions,
        varchar_overflow_count=overflows,
        fk_orphan_count=orphans,
        accepted_row_count=len(norm_res.accepted_rows),
        quarantined_row_count=len(norm_res.quarantined_rows),
        discovered_reference_values=discovered,
    )
