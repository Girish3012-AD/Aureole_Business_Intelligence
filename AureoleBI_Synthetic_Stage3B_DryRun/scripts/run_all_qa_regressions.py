"""Workstream A — Read-Only Repository QA & Slice 3/4 Regression Runner.

Classification: WORKSTREAM A - SYNTHETIC STAGE 3B DRY RUN
Runs the 5 existing repository QA/test suites cleanly with -B / -p no:cacheprovider
and saves structured results inside 06_Execution_Logs/repo_qa_regression_summary.json.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(r"D:\AureoleBI")
LOGS_DIR = REPO_ROOT / "AureoleBI_Synthetic_Stage3B_DryRun" / "06_Execution_Logs"


def main() -> None:
    suites = [
        ("validate_pm_consistency", [sys.executable, "-B", "scripts/qa/validate_pm_consistency.py"]),
        ("validate_slice4_kpi_spec", [sys.executable, "-B", "scripts/qa/validate_slice4_kpi_spec.py"]),
        ("validate_slice4_kpi_spec_selftest", [sys.executable, "-B", "scripts/qa/validate_slice4_kpi_spec.py", "--self-test"]),
        ("validate_batch3_remediation", [sys.executable, "-B", "scripts/qa/validate_batch3_remediation.py"]),
        ("pytest_slice3_ingestion", [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "scripts/ingestion/tests/", "-q"]),
    ]

    results = {}
    all_ok = True
    for name, cmd in suites:
        t0 = time.perf_counter()
        proc = subprocess.run(cmd, cwd=str(REPO_ROOT), text=True, capture_output=True)
        elapsed = round(time.perf_counter() - t0, 3)
        combined = (proc.stdout + "\n" + proc.stderr).strip()
        tail_lines = [ln.strip() for ln in combined.splitlines() if ln.strip()][-3:]
        ok = proc.returncode == 0
        if not ok:
            all_ok = False
        results[name] = {
            "exit_code": proc.returncode,
            "passed": ok,
            "elapsed_sec": elapsed,
            "summary": " | ".join(tail_lines),
        }
        (LOGS_DIR / f"qa_{name}.log").write_text(combined + "\n", encoding="utf-8")
        print(f"{name}: rc={proc.returncode} ({elapsed}s) -> {results[name]['summary']}")

    (LOGS_DIR / "repo_qa_regression_summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
