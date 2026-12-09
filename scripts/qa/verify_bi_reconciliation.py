"""Automated Track 1 Power BI & Curated BI View Reconciliation Verifier (T1-012 / T1-013).

Verifies:
1. 04_Curated_BI_Reporting_Views.sql defines all 4 curated non-PII views
   (v_bi_ticket_turnaround_diagnostics, v_bi_ftf_repeat_diagnostics,
    v_bi_failure_mode_downtime_pareto, v_bi_amc_contract_margin).
2. Zero exposure of service_tickets.resolution_summary inside any curated BI view.
3. Explicit SELECT grants to ape_bi_reader and ape_auditor_readonly (remediating D-06 & D-04).
4. 05_Production_Approved_KPI_Contracts.sql provides ape_bi_reader-compatible queries for
   all 7 implementable KPIs (REQ-KPI-01, 02, 04, 05, 06, 07, 08) while keeping
   REQ-KPI-03 (MTBF) at zero SQL and REQ-KPI-09 gated behind MC-04/PM12 SCR.
5. PowerBI_Production_Semantic_Model_and_Dashboard_Spec.md is present and complete.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]


def run_bi_reconciliation_checks(repo_root: Path = REPO_ROOT) -> Tuple[int, int, List[str]]:
    passed = 0
    failed = 0
    messages: List[str] = []

    def check(label: str, cond: bool, detail: str = "") -> None:
        nonlocal passed, failed
        if cond:
            passed += 1
            messages.append(f"[PASS] {label}" + (f": {detail}" if detail else ""))
        else:
            failed += 1
            messages.append(f"[FAIL] {label}" + (f": {detail}" if detail else ""))

    views_path = repo_root / "03_Database_Architecture/SQL/04_Curated_BI_Reporting_Views.sql"
    prod_kpis_path = repo_root / "03_Database_Architecture/SQL/05_Production_Approved_KPI_Contracts.sql"
    pbi_spec_path = repo_root / "03_Database_Architecture/Documentation/PowerBI_Production_Semantic_Model_and_Dashboard_Spec.md"

    check("04_Curated_BI_Reporting_Views.sql exists", views_path.is_file())
    check("05_Production_Approved_KPI_Contracts.sql exists", prod_kpis_path.is_file())
    check("PowerBI_Production_Semantic_Model_and_Dashboard_Spec.md exists", pbi_spec_path.is_file())

    if views_path.is_file():
        v_sql = views_path.read_text(encoding="utf-8")
        expected_views = [
            "v_bi_ticket_turnaround_diagnostics",
            "v_bi_ftf_repeat_diagnostics",
            "v_bi_failure_mode_downtime_pareto",
            "v_bi_amc_contract_margin",
        ]
        for vname in expected_views:
            check(
                f"Curated BI view {vname} defined",
                f"CREATE OR REPLACE VIEW ape_service.{vname}" in v_sql,
            )

        # Ensure resolution_summary is never projected in SELECT clauses of curated views
        uncommented = "\n".join(
            line.split("--", 1)[0]
            for line in v_sql.splitlines()
            if not line.strip().startswith("--") and not line.strip().startswith("'")
        )
        check(
            "Curated BI views exclude free-text resolution_summary from projections",
            "st.resolution_summary" not in uncommented.lower(),
        )
        check(
            "Curated BI views grant SELECT to ape_bi_reader (D-06 remediation)",
            "TO ape_bi_reader" in v_sql and "GRANT SELECT ON" in v_sql,
        )
        check(
            "Curated BI views grant SELECT to ape_auditor_readonly",
            "TO ape_auditor_readonly" in v_sql,
        )
        check(
            "Curated BI views contain zero Track 2 aureole_synth references",
            "aureole_synth" not in v_sql.lower(),
        )

    if prod_kpis_path.is_file():
        k_sql = prod_kpis_path.read_text(encoding="utf-8")
        for q_id in (
            "Q-KPI-01-PROD",
            "Q-KPI-02-PROD",
            "Q-KPI-04-PROD",
            "Q-KPI-05-PROD",
            "Q-KPI-06-PROD",
            "Q-KPI-07-PROD",
            "Q-KPI-08-PROD",
        ):
            check(f"Production KPI contract {q_id} present", q_id in k_sql)

        # Verify REQ-KPI-03 has zero SELECT query coded
        k03_block = re.search(r"\[Q-KPI-03-PROD\](.*?)\[Q-KPI-04-PROD\]", k_sql, re.DOTALL)
        check(
            "REQ-KPI-03 (MTBF) has zero SQL SELECT query in 05_Production_Approved_KPI_Contracts.sql",
            k03_block is not None and "SELECT" not in k03_block.group(1).upper(),
        )
        check(
            "All 7 active production KPI queries execute under ape_bi_reader",
            k_sql.count("EXECUTION_ROLE: ape_bi_reader") == 7,
            f"count={k_sql.count('EXECUTION_ROLE: ape_bi_reader')}",
        )
        check(
            "Production KPI contracts contain zero direct queries against ungranted base table ape_service.service_tickets",
            "from ape_service.service_tickets" not in k_sql.lower()
            and "join ape_service.service_tickets" not in k_sql.lower(),
        )

    if pbi_spec_path.is_file():
        pbi_text = pbi_spec_path.read_text(encoding="utf-8")
        for required_token in (
            "v_equipment_amc_status",
            "v_ticket_cost_summary",
            "v_bi_ticket_turnaround_diagnostics",
            "v_bi_ftf_repeat_diagnostics",
            "v_bi_failure_mode_downtime_pareto",
            "v_bi_amc_contract_margin",
            "ape_bi_reader",
            "REQ-KPI-01",
            "REQ-KPI-08",
        ):
            check(f"Power BI semantic model spec documents {required_token}", required_token in pbi_text)

    return passed, failed, messages


def main() -> int:
    passed, failed, messages = run_bi_reconciliation_checks()
    for m in messages:
        print(m)
    print(f"BI RECONCILIATION SUMMARY: passed={passed}, failed={failed}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
