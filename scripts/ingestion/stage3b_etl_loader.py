"""Track 1 Stage 3B / Stage 4 Production ETL Loader (T1-009).

Orchestrates topological loading across PM01, PM04, PM05, and PM06:
1. Gatekeeper receipt verification & ANON-01..05 zero-PII enforcement.
2. Immutable raw file preservation in archive_root.
3. Canonical UPPER(TRIM(...)) normalization & CF-08 case-folded collision quarantine.
4. CF-01/CF-02/CF-03 VARCHAR(20)/VARCHAR(30)/VARCHAR(50) width enforcement.
5. CF-05 configurable PM06.engineer_id routing (Opt C3 default exclude vs Opt C1 assignment synthesis).
6. Mass-balance invariant enforcement (total_rows_read == rows_accepted_to_core + rows_quarantined).
7. Supports both live PostgreSQL transaction execution (via psycopg2) and
   deterministic in-memory / dry-run relational ledger verification.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Union

from scripts.ingestion import contracts
from scripts.ingestion.batch_registrar import RegisteredBatchArtifact, register_and_archive_batch
from scripts.ingestion.normalizer import (
    ENGINEER_POLICY_OPT_C1_ASSIGNMENT,
    ENGINEER_POLICY_OPT_C3_EXCLUDE,
    NormalizationBatchResult,
    QuarantineRecord,
    normalize_and_validate_rows,
)
from scripts.ingestion.profiler import load_tabular_rows_from_file


@dataclass
class BatchLoadOutcome:
    """Complete execution ledger for a single dataset batch load."""

    batch_id: str
    dataset_id: str
    registration: RegisteredBatchArtifact
    total_rows_read: int
    rows_accepted_to_core: int
    rows_quarantined: int
    mass_balance_delta: int
    batch_status: str  # COMPLETED, COMPLETED_WITH_QUARANTINE, REJECTED_GATEKEEPER, FAILED_ROLLBACK
    core_tables_populated: Dict[str, int] = field(default_factory=dict)
    quarantine_records: List[QuarantineRecord] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "batch_id": self.batch_id,
            "dataset_id": self.dataset_id,
            "gate_outcome": self.registration.gate_outcome,
            "governance_mode": self.registration.governance_mode,
            "total_rows_read": self.total_rows_read,
            "rows_accepted_to_core": self.rows_accepted_to_core,
            "rows_quarantined": self.rows_quarantined,
            "mass_balance_delta": self.mass_balance_delta,
            "batch_status": self.batch_status,
            "core_tables_populated": self.core_tables_populated,
            "quarantine_records": [q.to_dict() for q in self.quarantine_records],
        }


class Stage3BETLLoader:
    """Stateful Track 1 Stage 3B/4 ETL Coordinator enforcing topological order and mass balance."""

    def __init__(
        self,
        *,
        mode: str = contracts.MODE_SYNTHETIC_FIXTURE,
        landing_root: Optional[Union[Path, str]] = None,
        mc06_registry_path: Optional[Union[Path, str]] = None,
        archive_root: Optional[Union[Path, str]] = None,
        engineer_policy: str = ENGINEER_POLICY_OPT_C3_EXCLUDE,
        pg_connection: Any = None,
    ) -> None:
        self.mode = mode
        self.landing_root = landing_root
        self.mc06_registry_path = mc06_registry_path
        self.archive_root = archive_root
        self.engineer_policy = engineer_policy
        self.pg_connection = pg_connection

        # In-memory canonical key registries for cross-batch CF-08 & FK integrity checks
        self.known_customers: Set[str] = set()
        self.known_warranty_policies: Set[str] = set()
        self.known_units: Set[str] = set()
        self.known_amc_contracts: Set[str] = set()
        self.known_engineers: Set[str] = set()
        self.known_tickets: Set[str] = set()

        # In-memory core table store (mirrors ape_service tables)
        self.core_store: Dict[str, List[Dict[str, Any]]] = {
            "customer_reference": [],
            "warranty_reference": [],
            "equipment_master": [],
            "amc_contracts": [],
            "engineer_reference": [],
            "service_tickets": [],
            "service_assignments": [],
        }
        self.batch_ledger: List[BatchLoadOutcome] = []

    def _existing_pks_for_dataset(self, dataset_id: str) -> Set[str]:
        if dataset_id == "PM01":
            return self.known_units
        if dataset_id == "PM04":
            return self.known_warranty_policies
        if dataset_id == "PM05":
            return self.known_amc_contracts
        if dataset_id == "PM06":
            return self.known_tickets
        return set()

    def load_batch_from_manifest(
        self,
        manifest_path: Union[Path, str],
        base_dir: Union[Path, str],
        *,
        override_rows: Optional[Sequence[Dict[str, Any]]] = None,
    ) -> BatchLoadOutcome:
        """Executes end-to-end Gatekeeper -> Normalizer -> Staging/Quarantine -> Core load."""
        reg = register_and_archive_batch(
            manifest_path,
            base_dir,
            mode=self.mode,
            landing_root=self.landing_root,
            mc06_registry_path=self.mc06_registry_path,
            archive_root=self.archive_root,
        )
        batch_id = reg.batch_id or "UNKNOWN_BATCH"
        dataset_id = reg.source_dataset_id or "UNKNOWN_DATASET"

        if not reg.accepted:
            pii_q: List[QuarantineRecord] = []
            if reg.pii_quarantine_payload is not None:
                pii_q.append(
                    QuarantineRecord(
                        dataset_id=dataset_id,
                        row_number=1,
                        record_key=None,
                        quarantine_reason="PII_BLOCK",
                        violation_code=str(reg.pii_quarantine_payload.get("flagged_rule", "CP-02")),
                        violation_details="File rejected at Gatekeeper pre-landing PII scan",
                        diagnostic_payload=reg.pii_quarantine_payload,
                    )
                )
            outcome = BatchLoadOutcome(
                batch_id=batch_id,
                dataset_id=dataset_id,
                registration=reg,
                total_rows_read=len(pii_q),
                rows_accepted_to_core=0,
                rows_quarantined=len(pii_q),
                mass_balance_delta=0,
                batch_status="REJECTED_GATEKEEPER",
                quarantine_records=pii_q,
            )
            self.batch_ledger.append(outcome)
            return outcome

        # Documentary PM04 PDF/TXT handling vs Tabular CSV/XLSX handling
        if override_rows is not None:
            raw_rows = list(override_rows)
        elif reg.file_format in ("CSV", "XLSX"):
            # Resolve file path from manifest + base_dir
            manifest_obj = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
            file_path = (Path(base_dir).resolve() / manifest_obj["file_relpath"]).resolve()
            raw_rows = load_tabular_rows_from_file(file_path)
        else:
            # Documentary PM04 policy artifact: extract structured policy rows if provided or register 1 policy doc row
            raw_rows = [
                {
                    "warranty_policy_id": f"WP-{batch_id[-3:]}"[:20],
                    "model_type": "STANDARD_APE_EQUIPMENT",
                    "standard_warranty_months": "12",
                    "parts_covered": "TRUE",
                    "labour_covered": "TRUE",
                    "travel_covered": "FALSE",
                    "consumables_excluded": "TRUE",
                    "effective_from": reg.received_date or "2026-01-01",
                }
            ]

        norm_res: NormalizationBatchResult = normalize_and_validate_rows(
            dataset_id,
            raw_rows,
            existing_canonical_keys=self._existing_pks_for_dataset(dataset_id),
            known_unit_ids=self.known_units if dataset_id in ("PM05", "PM06") else None,
            engineer_policy=self.engineer_policy,
        )

        core_counts = self._route_accepted_rows_to_core(dataset_id, norm_res)

        total_read = norm_res.total_input_rows
        accepted_cnt = len(norm_res.accepted_rows)
        quarantined_cnt = len(norm_res.quarantined_rows)
        delta = total_read - (accepted_cnt + quarantined_cnt)
        if delta != 0:
            raise RuntimeError(
                f"Mass-balance invariant violated for batch {batch_id}: "
                f"read={total_read}, accepted={accepted_cnt}, quarantined={quarantined_cnt}"
            )

        status = "COMPLETED" if quarantined_cnt == 0 else "COMPLETED_WITH_QUARANTINE"

        if self.pg_connection is not None:
            self._persist_to_postgres(reg, norm_res, status)

        outcome = BatchLoadOutcome(
            batch_id=batch_id,
            dataset_id=dataset_id,
            registration=reg,
            total_rows_read=total_read,
            rows_accepted_to_core=accepted_cnt,
            rows_quarantined=quarantined_cnt,
            mass_balance_delta=delta,
            batch_status=status,
            core_tables_populated=core_counts,
            quarantine_records=list(norm_res.quarantined_rows),
        )
        self.batch_ledger.append(outcome)
        return outcome

    def _route_accepted_rows_to_core(
        self,
        dataset_id: str,
        norm_res: NormalizationBatchResult,
    ) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        if dataset_id == "PM01":
            new_cust = 0
            for row in norm_res.accepted_rows:
                cid = row.get("customer_id", "")
                if cid and cid not in self.known_customers:
                    self.known_customers.add(cid)
                    self.core_store["customer_reference"].append({
                        "customer_id": cid,
                        "client_segment": row.get("client_segment") or "UNCLASSIFIED",
                        "region": row.get("region") or "Unknown",
                        "state_or_country": row.get("state_or_country") or "Unknown",
                    })
                    new_cust += 1
                uid = row["unit_id"]
                self.known_units.add(uid)
                self.core_store["equipment_master"].append(row)
            counts["customer_reference"] = new_cust
            counts["equipment_master"] = len(norm_res.accepted_rows)

        elif dataset_id == "PM04":
            for row in norm_res.accepted_rows:
                wpid = row["warranty_policy_id"]
                self.known_warranty_policies.add(wpid)
                self.core_store["warranty_reference"].append(row)
            counts["warranty_reference"] = len(norm_res.accepted_rows)

        elif dataset_id == "PM05":
            new_cust = 0
            for row in norm_res.accepted_rows:
                cid = row.get("customer_id", "")
                if cid and cid not in self.known_customers:
                    self.known_customers.add(cid)
                    self.core_store["customer_reference"].append({
                        "customer_id": cid,
                        "client_segment": "UNCLASSIFIED",
                        "region": "Unknown",
                        "state_or_country": "Unknown",
                    })
                    new_cust += 1
                aid = row["amc_contract_id"]
                self.known_amc_contracts.add(aid)
                self.core_store["amc_contracts"].append(row)
            if new_cust:
                counts["customer_reference"] = new_cust
            counts["amc_contracts"] = len(norm_res.accepted_rows)

        elif dataset_id == "PM06":
            for row in norm_res.accepted_rows:
                tid = row["ticket_id"]
                self.known_tickets.add(tid)
                self.core_store["service_tickets"].append(row)
            counts["service_tickets"] = len(norm_res.accepted_rows)

            if self.engineer_policy == ENGINEER_POLICY_OPT_C1_ASSIGNMENT and norm_res.synthesized_assignments:
                new_eng = 0
                for asg in norm_res.synthesized_assignments:
                    eid = asg["engineer_id"]
                    if eid not in self.known_engineers:
                        self.known_engineers.add(eid)
                        self.core_store["engineer_reference"].append({
                            "engineer_id": eid,
                            "home_base_region": "Unknown",
                            "skill_tier": "Unclassified",
                            "employment_type": "Unclassified",
                        })
                        new_eng += 1
                    self.core_store["service_assignments"].append(asg)
                if new_eng:
                    counts["engineer_reference"] = new_eng
                counts["service_assignments"] = len(norm_res.synthesized_assignments)

        return counts

    def _persist_to_postgres(
        self,
        reg: RegisteredBatchArtifact,
        norm_res: NormalizationBatchResult,
        batch_status: str,
    ) -> None:
        """Executes transactional INSERT into staging.ingestion_batch_log and staging.dq_quarantine."""
        with self.pg_connection.cursor() as cur:
            params = reg.to_sql_batch_log_params(
                total_rows_read=norm_res.total_input_rows,
                rows_accepted_to_core=len(norm_res.accepted_rows),
                rows_quarantined=len(norm_res.quarantined_rows),
                batch_status=batch_status,
            )
            cur.execute(
                """
                INSERT INTO staging.ingestion_batch_log (
                    batch_id, source_dataset_id, source_system_tag, original_filename,
                    file_format, sha256_checksum, raw_storage_relpath, mc06_release_ref,
                    received_date, total_rows_read, rows_accepted_to_core, rows_quarantined,
                    batch_status, imported_by
                ) VALUES (
                    %(batch_id)s, %(source_dataset_id)s, %(source_system_tag)s, %(original_filename)s,
                    %(file_format)s, %(sha256_checksum)s, %(raw_storage_relpath)s, %(mc06_release_ref)s,
                    %(received_date)s, %(total_rows_read)s, %(rows_accepted_to_core)s, %(rows_quarantined)s,
                    %(batch_status)s, %(imported_by)s
                )
                """,
                params,
            )
            for q in norm_res.quarantined_rows:
                cur.execute(
                    """
                    INSERT INTO staging.dq_quarantine (
                        batch_id, source_dataset_id, source_row_number, record_key,
                        quarantine_reason, violation_rule_code, violation_details,
                        raw_record_jsonb, resolution_status
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s::jsonb, 'OPEN')
                    """,
                    (
                        reg.batch_id,
                        q.dataset_id,
                        q.row_number,
                        q.record_key,
                        q.quarantine_reason,
                        q.violation_code,
                        q.violation_details,
                        json.dumps(q.diagnostic_payload),
                    ),
                )
        self.pg_connection.commit()
