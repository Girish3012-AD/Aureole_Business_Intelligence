"""Unit and Integration Tests for Stage 3B/4 Normalizer, Profiler, Batch Registrar, and ETL Loader.

Verifies:
- CF-08: Case-insensitive canonical UPPER(TRIM(...)) normalization & intra-batch/cross-batch collision detection.
- CF-01 & CF-03: DDL v2.0 VARCHAR(20) ceiling enforcement on customer_id, warranty_policy_id, engineer_id.
- CF-05: PM06.engineer_id configurable routing policies (OPT_C3_EXCLUDE vs OPT_C1_ASSIGNMENT_SYNTHESIS).
- Referential integrity: FK orphan unit_id quarantine on PM05 and PM06.
- Mass-balance invariant: total_rows_read == rows_accepted_to_core + rows_quarantined.
- Immutable raw archive preservation (read-only mode 0444).
"""

from __future__ import annotations

import hashlib
import json
import stat
from pathlib import Path

import pytest

from scripts.ingestion import contracts
from scripts.ingestion.batch_registrar import register_and_archive_batch
from scripts.ingestion.normalizer import (
    ENGINEER_POLICY_OPT_C1_ASSIGNMENT,
    ENGINEER_POLICY_OPT_C3_EXCLUDE,
    normalize_and_validate_rows,
)
from scripts.ingestion.profiler import profile_dataset_rows
from scripts.ingestion.stage3b_etl_loader import Stage3BETLLoader


def test_cf08_case_folded_intra_and_cross_batch_collision_detection() -> None:
    """CF-08: Case-insensitive duplicates (e.g., 'tkt-001' vs 'TKT-001') are normalized and quarantined."""
    rows = [
        {
            "ticket_id": " tkt-001 ",
            "unit_id": "ape-eq-01",
            "reported_at": "2026-01-10T10:00:00+05:30",
            "severity": "HIGH",
            "ticket_status": "Closed",
            "engineer_id": "eng_001",
        },
        {
            "ticket_id": "TKT-001",
            "unit_id": "APE-EQ-01",
            "reported_at": "2026-01-11T10:00:00+05:30",
            "severity": "MEDIUM",
            "ticket_status": "Open",
            "engineer_id": "ENG_002",
        },
        {
            "ticket_id": "tkt-002",
            "unit_id": "APE-EQ-01",
            "reported_at": "2026-01-12T10:00:00+05:30",
            "severity": "LOW",
            "ticket_status": "Open",
            "engineer_id": "ENG_001",
        },
    ]
    res = normalize_and_validate_rows(
        "PM06",
        rows,
        existing_canonical_keys={"tkt-002"},  # Cross-batch collision on TKT-002
        known_unit_ids={"APE-EQ-01"},
    )
    assert res.mass_balance_ok
    assert len(res.accepted_rows) == 1
    assert res.accepted_rows[0]["ticket_id"] == "TKT-001"
    assert res.accepted_rows[0]["unit_id"] == "APE-EQ-01"
    assert len(res.quarantined_rows) == 2
    assert all(q.quarantine_reason == "DUPLICATE_KEY" for q in res.quarantined_rows)
    assert all(q.violation_code == "CF08_CASE_FOLDED_PK_COLLISION" for q in res.quarantined_rows)


def test_cf01_cf03_varchar20_width_ceiling_enforcement() -> None:
    """CF-01 & CF-03: customer_id, warranty_policy_id, and engineer_id exceeding VARCHAR(20) are quarantined."""
    pm01_rows = [
        {
            "unit_id": "APE-EQ-100",
            "model_type": "Horizontal Autoclave",
            "product_family": "Autoclave",
            "customer_id": "CUST_0001",
            "warranty_policy_id": "WP-STD-12M",
            "region": "West",
        },
        {
            "unit_id": "APE-EQ-101",
            "model_type": "Horizontal Autoclave",
            "product_family": "Autoclave",
            "customer_id": "CUST_OVERFLOW_1234567890",  # 24 chars (> 20)
            "warranty_policy_id": "WP-STD-12M",
            "region": "West",
        },
        {
            "unit_id": "APE-EQ-102",
            "model_type": "PSG",
            "product_family": "PSG",
            "customer_id": "CUST_0002",
            "warranty_policy_id": "WP_POLICY_TOO_LONG_2026_V1",  # 26 chars (> 20)
            "region": "South",
        },
    ]
    res = normalize_and_validate_rows("PM01", pm01_rows)
    assert res.mass_balance_ok
    assert len(res.accepted_rows) == 1
    assert res.accepted_rows[0]["unit_id"] == "APE-EQ-100"
    assert len(res.quarantined_rows) == 2
    assert all(q.violation_code == "CF01_CF03_VARCHAR_WIDTH_OVERFLOW" for q in res.quarantined_rows)


def test_cf05_pm06_engineer_id_routing_policies() -> None:
    """CF-05: Default OPT_C3_EXCLUDE removes engineer_id from service_tickets; OPT_C1 synthesizes service_assignments."""
    pm06_rows = [
        {
            "ticket_id": "tkt-501",
            "unit_id": "ape-eq-100",
            "reported_at": "2026-02-01T09:00:00+05:30",
            "first_time_fix": "true",
            "engineer_id": "eng_007",
        }
    ]
    # Policy 1: OPT_C3_EXCLUDE (Default)
    res_c3 = normalize_and_validate_rows(
        "PM06",
        pm06_rows,
        known_unit_ids={"APE-EQ-100"},
        engineer_policy=ENGINEER_POLICY_OPT_C3_EXCLUDE,
    )
    assert len(res_c3.accepted_rows) == 1
    assert "engineer_id" not in res_c3.accepted_rows[0]
    assert res_c3.accepted_rows[0]["_audit_retained_engineer_id"] == "ENG_007"
    assert len(res_c3.synthesized_assignments) == 0

    # Policy 2: OPT_C1_ASSIGNMENT_SYNTHESIS
    res_c1 = normalize_and_validate_rows(
        "PM06",
        pm06_rows,
        known_unit_ids={"APE-EQ-100"},
        engineer_policy=ENGINEER_POLICY_OPT_C1_ASSIGNMENT,
    )
    assert len(res_c1.accepted_rows) == 1
    assert "engineer_id" not in res_c1.accepted_rows[0]
    assert len(res_c1.synthesized_assignments) == 1
    asg = res_c1.synthesized_assignments[0]
    assert asg["ticket_id"] == "TKT-501"
    assert asg["engineer_id"] == "ENG_007"
    assert asg["visit_number"] == 1
    assert asg["visit_outcome"] == "RESOLVED"


def test_profiler_and_end_to_end_stage3b_etl_loader_topological_and_archive(tmp_path: Path) -> None:
    """End-to-end Stage 3B authorized ETL load across PM01, PM04, PM05, PM06 with immutable archiving and mass balance."""
    landing_root = tmp_path / "stage3b_landing"
    archive_root = tmp_path / "immutable_archive"
    batch_dir = landing_root / "batch_20261207_001"
    batch_dir.mkdir(parents=True)

    mc06_reg = tmp_path / "mc06_registry.json"
    mc06_reg.write_text(
        json.dumps({
            "authorized_releases": [
                {
                    "mc06_release_ref": "MC06-STAGE3B-001",
                    "status": "CONFIRMED",
                    "target_entity_code": "APE",
                    "allowed_datasets": ["PM01", "PM04", "PM05", "PM06"],
                    "batch_id": "BATCH_20261207_001",
                }
            ]
        }),
        encoding="utf-8",
    )

    def make_bundle(dataset_id: str, ext: str, content: bytes) -> Path:
        sha = hashlib.sha256(content).hexdigest().lower()
        fn = f"{dataset_id}_BATCH_20261207_001_{sha[:8]}.{ext}"
        fpath = batch_dir / fn
        fpath.write_bytes(content)
        mpath = batch_dir / f"{dataset_id}_manifest.json"
        mpath.write_text(
            json.dumps({
                "batch_id": "BATCH_20261207_001",
                "dataset_id": dataset_id,
                "file_format": ext.upper(),
                "original_filename": fn,
                "file_relpath": f"batch_20261207_001/{fn}",
                "raw_storage_relpath": f"data/raw/BATCH_20261207_001/{fn}",
                "sha256_checksum": sha,
                "file_size_bytes": len(content),
                "target_entity_code": "APE",
                "source_system_tag": "APE_ERP_STAGE3B",
                "mc06_release_ref": "MC06-STAGE3B-001",
                "received_date": "2026-12-07",
                "data_classification": contracts.DATA_CLASSIFICATION_STAGE3B,
            }),
            encoding="utf-8",
        )
        return mpath

    # 1. PM01 with 2 valid units and 1 case-folded collision
    pm01_csv = (
        b"unit_id,model_type,product_family,customer_id,region,client_segment\n"
        b"ape-u-001,AC-500,Autoclave,CUST_0001,West,Pharma\n"
        b"APE-U-002,PSG-200,PSG,CUST_0002,South,Biotech\n"
        b"APE-U-001,AC-500,Autoclave,CUST_0001,West,Pharma\n"
    )
    m_pm01 = make_bundle("PM01", "csv", pm01_csv)

    # 2. PM04 documentary TXT policy
    pm04_txt = b"STANDARD APE WARRANTY POLICY: 12 MONTHS FROM INSTALLATION OR 18 MONTHS FROM DISPATCH.\n"
    m_pm04 = make_bundle("PM04", "txt", pm04_txt)

    # 3. PM06 with 1 valid ticket, 1 case-folded duplicate ticket, and 1 orphan unit_id ticket
    pm06_csv = (
        b"ticket_id,unit_id,reported_at,ticket_type,failure_mode,severity,ticket_status,engineer_id,first_time_fix\n"
        b"tkt-100,ape-u-001,2026-03-01T10:00:00+05:30,Breakdown,Gasket,HIGH,Closed,ENG_010,true\n"
        b"TKT-100,APE-U-001,2026-03-02T10:00:00+05:30,Breakdown,Gasket,HIGH,Closed,ENG_010,true\n"
        b"TKT-101,APE-U-999,2026-03-03T10:00:00+05:30,Breakdown,Valve,MEDIUM,Open,ENG_011,false\n"
    )
    m_pm06 = make_bundle("PM06", "csv", pm06_csv)

    loader = Stage3BETLLoader(
        mode=contracts.MODE_STAGE3B_AUTHORIZED,
        landing_root=landing_root,
        mc06_registry_path=mc06_reg,
        archive_root=archive_root,
        engineer_policy=ENGINEER_POLICY_OPT_C1_ASSIGNMENT,
    )

    out_pm01 = loader.load_batch_from_manifest(m_pm01, landing_root)
    assert out_pm01.batch_status == "COMPLETED_WITH_QUARANTINE"
    assert out_pm01.total_rows_read == 3
    assert out_pm01.rows_accepted_to_core == 2
    assert out_pm01.rows_quarantined == 1
    assert out_pm01.mass_balance_delta == 0
    assert out_pm01.registration.archived_raw_path is not None
    archived_file = Path(out_pm01.registration.archived_raw_path)
    assert archived_file.is_file()
    # Check immutable read-only permissions (no owner write bit)
    assert (archived_file.stat().st_mode & stat.S_IWUSR) == 0

    out_pm04 = loader.load_batch_from_manifest(m_pm04, landing_root)
    assert out_pm04.batch_status == "COMPLETED"
    assert out_pm04.rows_accepted_to_core == 1
    assert out_pm04.mass_balance_delta == 0

    out_pm06 = loader.load_batch_from_manifest(m_pm06, landing_root)
    assert out_pm06.batch_status == "COMPLETED_WITH_QUARANTINE"
    assert out_pm06.total_rows_read == 3
    assert out_pm06.rows_accepted_to_core == 1
    assert out_pm06.rows_quarantined == 2
    assert out_pm06.mass_balance_delta == 0
    assert len(loader.core_store["service_tickets"]) == 1
    assert len(loader.core_store["service_assignments"]) == 1
    assert loader.core_store["service_assignments"][0]["engineer_id"] == "ENG_010"

    # Also test profiler directly
    prof = profile_dataset_rows(
        "PM06",
        [
            {"ticket_id": "t1", "unit_id": "APE-U-001", "ticket_type": "Breakdown", "severity": "HIGH"},
            {"ticket_id": "T1", "unit_id": "APE-U-001", "ticket_type": "Breakdown", "severity": "HIGH"},
            {"ticket_id": "T2", "unit_id": "UNKNOWN_UNIT", "ticket_type": "Calibration", "severity": "LOW"},
        ],
        known_unit_ids=loader.known_units,
    )
    assert prof.row_count == 3
    assert prof.case_folded_collision_count == 1
    assert prof.fk_orphan_count == 1
    assert prof.accepted_row_count == 1
    assert prof.discovered_reference_values["ticket_type"] == ["Breakdown"]


def test_immutable_archive_never_overwrites_detects_duplicate_and_tamper(tmp_path: Path) -> None:
    """Raw archiver verifies SHA-256 post-write, preserves mode 0444, detects duplicates, and rejects tampering."""
    import os

    fixtures_dir = contracts.PERMITTED_FIXTURES_DIR
    m_pm01 = fixtures_dir / "clean" / "PM01_manifest.json"
    archive_root = tmp_path / "immutable_raw_archive"

    # 1. First registration writes read-only archive and verifies digest
    first = register_and_archive_batch(m_pm01, fixtures_dir, archive_root=archive_root)
    assert first.accepted is True
    assert first.archive_verified is True
    assert first.duplicate_archive_detected is False
    assert first.archived_sha256 == first.sha256_checksum
    assert first.archived_raw_path is not None
    arch_file = Path(first.archived_raw_path)
    assert arch_file.is_file()
    assert (arch_file.stat().st_mode & stat.S_IWUSR) == 0

    # 2. Second registration detects identical duplicate without overwriting
    second = register_and_archive_batch(m_pm01, fixtures_dir, archive_root=archive_root)
    assert second.accepted is True
    assert second.archive_verified is True
    assert second.duplicate_archive_detected is True
    assert second.archived_sha256 == first.sha256_checksum

    # 3. Simulated tampering on archived file fails closed without silent overwrite
    os.chmod(arch_file, stat.S_IRUSR | stat.S_IWUSR)
    arch_file.write_bytes(b"corrupted,archive,bytes\n")
    os.chmod(arch_file, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)

    tampered = register_and_archive_batch(m_pm01, fixtures_dir, archive_root=archive_root)
    assert tampered.accepted is False
    assert tampered.gate_outcome == "ARCHIVE_TAMPER_DETECTED"
    assert arch_file.read_bytes() == b"corrupted,archive,bytes\n"


def test_strict_schema_validation_dates_fks_categories_and_amc_overlaps() -> None:
    """strict_schema=True quarantines date/numeric/FK defects, maps unknown categories, and flags AMC overlaps."""
    pm01_res = normalize_and_validate_rows(
        "PM01",
        [
            {
                "unit_id": "EQ_OK_01",
                "model_type": "Horizontal Autoclave",
                "product_family": "Autoclave",
                "customer_id": "CUST_0001",
                "client_segment": "Semiconductor_Unmapped",
                "chamber_capacity_liters": "500",
                "manufacturing_year": "2024",
                "dispatch_date": "2024-02-01",
                "install_date": "2024-02-10",
            },
            {
                "unit_id": "EQ_BAD_DATE",
                "model_type": "Horizontal Autoclave",
                "product_family": "Autoclave",
                "customer_id": "CUST_0001",
                "dispatch_date": "2024-05-10",
                "install_date": "2024-05-01",
            },
            {
                "unit_id": "EQ_BAD_NUM",
                "model_type": "Horizontal Autoclave",
                "product_family": "Autoclave",
                "customer_id": "CUST_0001",
                "chamber_capacity_liters": "-50",
            },
        ],
        known_customer_ids={"CUST_0001"},
        strict_schema=True,
    )
    assert pm01_res.mass_balance_ok
    assert len(pm01_res.accepted_rows) == 1
    assert pm01_res.accepted_rows[0]["client_segment"] == "UNCLASSIFIED"
    assert len(pm01_res.warnings) == 1 and pm01_res.warnings[0].warning_code == "UNMAPPED_CATEGORY"
    assert [q.violation_code for q in pm01_res.quarantined_rows] == [
        "DATE_CHRONOLOGY_ERROR",
        "INVALID_NUMERIC_OR_CATEGORY",
    ]

    pm05_res = normalize_and_validate_rows(
        "PM05",
        [
            {
                "amc_contract_id": "AMC_01",
                "unit_id": "EQ_OK_01",
                "customer_id": "CUST_0001",
                "contract_type": "Comprehensive",
                "start_date": "2026-01-01",
                "end_date": "2026-12-31",
                "annual_fee_inr": "50000.00",
                "entitled_pm_visits": "4",
                "renewal_status": "Active",
            },
            {
                "amc_contract_id": "AMC_02",
                "unit_id": "EQ_OK_01",
                "customer_id": "CUST_0001",
                "contract_type": "Comprehensive",
                "start_date": "2026-06-01",
                "end_date": "2027-05-31",
                "annual_fee_inr": "45000.00",
                "entitled_pm_visits": "2",
                "renewal_status": "Active",
            },
        ],
        known_unit_ids={"EQ_OK_01"},
        known_customer_ids={"CUST_0001"},
        strict_schema=True,
    )
    assert pm05_res.mass_balance_ok
    assert len(pm05_res.accepted_rows) == 2
    assert pm05_res.amc_overlap_units == ["EQ_OK_01"]
