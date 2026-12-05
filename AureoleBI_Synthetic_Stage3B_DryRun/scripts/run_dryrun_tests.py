"""Workstream A — Dry-Run Automated Verification & Reconciliation Assertions Suite.

Classification: WORKSTREAM A - SYNTHETIC STAGE 3B DRY RUN
Runs verification assertions across generated artifacts, Slice 3 outputs,
and live isolated PostgreSQL execution summary without mutating tracked files.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

DRYRUN_ROOT = Path(r"D:\AureoleBI\AureoleBI_Synthetic_Stage3B_DryRun")
LOGS_DIR = DRYRUN_ROOT / "06_Execution_Logs"


def run_assertions() -> dict:
    summary = json.loads((LOGS_DIR / "dryrun_pipeline_summary.json").read_text(encoding="utf-8"))
    slice3 = json.loads((LOGS_DIR / "slice3_gatekeeper_results.json").read_text(encoding="utf-8"))
    config = json.loads((DRYRUN_ROOT / "05_Expected_Results" / "Stage3B_Synthetic_Config.json").read_text(encoding="utf-8"))

    checks = []

    def check(name: str, condition: bool, detail: str = "") -> None:
        checks.append({"test": name, "status": "PASS" if condition else "FAIL", "detail": detail})

    # 1. Config volumes & valid dataset pass counts
    tv = config["target_volumes"]
    tc = summary["reconciliation"]["table_counts"]
    check("PM01_120_equipment_loaded", tc["equipment_master"] == tv["PM01_equipment_rows"] == 120, f"got={tc['equipment_master']}")
    check("PM01_40_customers_loaded", tc["customer_reference"] == tv["PM01_customers_distinct"] == 40, f"got={tc['customer_reference']}")
    check("DEC009_20_null_install_dates", tc["equipment_null_install_date"] == 20, f"got={tc['equipment_null_install_date']}")
    check("PM04_18_warranty_policies_loaded", tc["warranty_reference"] == tv["PM04_policy_documents"] == 18, f"got={tc['warranty_reference']}")
    check("PM05_64_amc_contracts_loaded", tc["amc_contracts"] == tv["PM05_amc_contract_rows"] == 64, f"got={tc['amc_contracts']}")
    check("VR_AMC04_2_overlap_units_detected", summary["reconciliation"]["v_equipment_amc_status"]["overlapping_active_units"] == 2, f"got={summary['reconciliation']['v_equipment_amc_status']}")
    check("PM06_180_service_tickets_loaded", tc["service_tickets"] == tv["PM06_service_ticket_rows"] == 180, f"got={tc['service_tickets']}")
    check("PM06_10_child_tickets_loaded", tc["service_ticket_child_rows"] == 10, f"got={tc['service_ticket_child_rows']}")

    # 2. Cost reconciliation exact zero delta
    delta = summary["reconciliation"]["v_ticket_cost_summary"]["delta_inr"]
    check("PM06_v_ticket_cost_summary_zero_delta", delta == "0.00", f"delta={delta}")

    # 3. Idempotent reload Pass 2 (0 inserts, full updates, trigger updated_at > created_at)
    p2 = summary["valid_pass_2_idempotent"]
    check("idempotent_reload_PM01_zero_inserts", p2["PM01"]["inserted"] == 0 and p2["PM01"]["updated"] == 120, str(p2["PM01"]))
    check("idempotent_reload_PM05_zero_inserts", p2["PM05"]["inserted"] == 0 and p2["PM05"]["updated"] == 64, str(p2["PM05"]))
    check("idempotent_reload_PM06_zero_inserts", p2["PM06"]["inserted"] == 0 and p2["PM06"]["updated"] == 180, str(p2["PM06"]))
    check("trigger_updated_at_refreshed_on_pass2", summary["reconciliation"]["trigger_updated_at_count_on_pass2"] == 120, f"updated_rows={summary['reconciliation']['trigger_updated_at_count_on_pass2']}")

    # 4. Rollback isolation & Slice 2 rerun idempotency
    check("rollback_dryrun_zero_residual", summary["reconciliation"]["rollback_dryrun_clean"] is True)
    rerun_notices = " ".join(summary["pg_baseline"].get("slice2_rerun_notices", []))
    check("slice2_identical_rerun_verified", "IDENTICAL_RERUN" in rerun_notices, rerun_notices)

    # 5. Slice 3 Gatekeeper & external containment fail-closed
    check("slice3_24_valid_bundles_pass_zero_pii", slice3["valid_pass_count"] == slice3["valid_total_count"] == 24)
    check("slice3_external_cli_containment_exit3", slice3["external_containment"]["exit_code"] == 3)
    check("slice3_committed_fixtures_4_of_4_pass", all(x["pass"] for x in slice3["committed_fixtures"]))

    # 6. Defect register 100% pass rate & governance blocks honest
    with (DRYRUN_ROOT / "04_Defect_Register" / "Defect_Register.csv").open("r", encoding="utf-8") as fh:
        defects = list(csv.DictReader(fh))
    passed_def = sum(1 for d in defects if d["result"] == "PASS")
    check("all_41_defect_scenarios_pass", passed_def == len(defects) == 41, f"{passed_def}/{len(defects)}")

    # 7. Step 3 and Step 14 honestly BLOCKED
    step3 = next(s for s in summary["workflow_14_steps"] if s["step"] == 3)
    step14 = next(s for s in summary["workflow_14_steps"] if s["step"] == 14)
    check("step3_and_step14_honestly_blocked", "BLOCKED" in step3["status"] and "BLOCKED" in step14["status"])

    passed = sum(1 for c in checks if c["status"] == "PASS")
    report = {"total": len(checks), "passed": passed, "failed": len(checks) - passed, "checks": checks}
    (LOGS_DIR / "dryrun_assertions_results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"DRYRUN ASSERTIONS: {passed}/{len(checks)} PASS")
    for c in checks:
        if c["status"] != "PASS":
            print("  FAIL:", c)
    if passed != len(checks):
        raise SystemExit(1)
    return report


if __name__ == "__main__":
    run_assertions()
