"""Deterministic CLI for Batch 4 Slice 3 Pre-Ingestion Export Receipt & PII Gatekeeper.

Subcommands:
- verify-receipt: validates manifest, Track 1 scope, fixture containment, and SHA-256.
- scan-pii: runs fail-closed ANON-01..ANON-05 checks requiring explicit permitted --base-dir.
- gatekeep: verifies receipt once into an immutable buffer and scans the identical bytes (TOCTOU-safe).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Sequence, Tuple, Union

from . import contracts
from .contracts import (
    EXIT_PASS_ZERO_PII,
    EXIT_PII_REJECTED,
    EXIT_RECEIPT_OR_SCOPE_REJECTED,
    OUTCOME_FAIL_PII_REJECTED,
    OUTCOME_PASS_ZERO_PII,
    OUTCOME_REJECTED_CONTRACT,
    SUPPORTED_DATASET_FORMATS,
)
from .pii_scanner import _scan_verified_bytes
from .receipt_verifier import (
    _assert_no_links_in_chain,
    _assert_not_in_prohibited_data_dirs,
    build_receipt_register_row,
    export_receipt_register_xlsx,
    read_bounded_bytes,
    validate_contained_file,
    validate_dataset_scope,
    verify_receipt_manifest,
)

REPO_ROOT = contracts.REPO_ROOT.resolve()
PROTECTED_DIRS = (
    (REPO_ROOT / "00_Project_Management").resolve(),
    (REPO_ROOT / "01_Requirements_and_Stakeholders").resolve(),
    (REPO_ROOT / "02_Business_Problems_and_Requirements").resolve(),
    (REPO_ROOT / "02_Data_Readiness").resolve(),
    (REPO_ROOT / "03_Data_Requirements").resolve(),
    (REPO_ROOT / "03_Database_Architecture").resolve(),
    (REPO_ROOT / "AureoleBI_Project_Handover").resolve(),
)


def _assert_safe_output_path(out_path: Path) -> None:
    """Prevents CLI report outputs from overwriting protected directories or traversing links."""
    unresolved = _assert_no_links_in_chain(out_path, "output_path")
    _assert_not_in_prohibited_data_dirs(unresolved, raw_hint=str(out_path))
    resolved = unresolved.resolve()
    for protected in PROTECTED_DIRS:
        if resolved.is_relative_to(protected):
            raise ValueError("Refusing to write CLI output inside protected directory")
    _assert_not_in_prohibited_data_dirs(resolved)


def run_verify_receipt(
    manifest_path: Union[Path, str],
    base_dir: Union[Path, str],
    *,
    approved_scr: Optional[str] = None,
    receipt_register_out: Optional[Path] = None,
    mode: str = contracts.MODE_SYNTHETIC_FIXTURE,
    landing_root: Optional[Union[Path, str]] = None,
    mc06_registry_path: Optional[Union[Path, str]] = None,
    demo_root: Optional[Union[Path, str]] = None,
    demo_registry_path: Optional[Union[Path, str]] = None,
) -> Tuple[int, Dict[str, Any]]:
    """Executes Step 2 manifest, fixture/landing/demo containment, scope, and bounded SHA-256 verification."""
    synthetic_only = mode == contracts.MODE_SYNTHETIC_FIXTURE
    gov_mode = mode if mode in contracts.ALL_GOVERNANCE_MODES else str(mode)
    receipt = verify_receipt_manifest(
        manifest_path,
        base_dir,
        approved_scr=approved_scr,
        synthetic_only=synthetic_only,
        landing_root=landing_root,
        mc06_registry_path=mc06_registry_path,
        mode=mode,
        demo_root=demo_root,
        demo_registry_path=demo_registry_path,
    )
    payload: Dict[str, Any] = {
        "command": "verify-receipt",
        "gate_version": "slice3-1.1",
        "governance_mode": gov_mode,
        "outcome": receipt.status,
        "receipt": receipt.to_dict(),
    }
    if not receipt.accepted:
        return EXIT_RECEIPT_OR_SCOPE_REJECTED, payload

    row_dict = build_receipt_register_row(
        receipt,
        row_count=0,
        column_count=0,
        gate_outcome="RECEIPT_VERIFIED_PENDING_PII",
    )
    payload["receipt_register_row"] = row_dict
    if receipt_register_out is not None:
        _assert_safe_output_path(receipt_register_out)
        export_receipt_register_xlsx(receipt_register_out, row_dict)

    return EXIT_PASS_ZERO_PII, payload


def run_scan_pii(
    file_path: Union[Path, str],
    dataset_id: str,
    *,
    base_dir: Optional[Union[Path, str]] = None,
    approved_scr: Optional[str] = None,
) -> Tuple[int, Dict[str, Any]]:
    """Executes standalone fail-closed ANON-01..05 scan requiring explicit base_dir inside fixtures root."""
    scope_ok, scope_err = validate_dataset_scope(dataset_id, approved_scr)
    if not scope_ok:
        return EXIT_RECEIPT_OR_SCOPE_REJECTED, {
            "command": "scan-pii",
            "gate_version": "slice3-1.1",
            "governance_mode": "SYNTHETIC_FIXTURE_ONLY",
            "outcome": OUTCOME_REJECTED_CONTRACT,
            "errors": [scope_err],
            "scan": None,
        }

    if base_dir is None:
        return EXIT_RECEIPT_OR_SCOPE_REJECTED, {
            "command": "scan-pii",
            "gate_version": "slice3-1.1",
            "governance_mode": "SYNTHETIC_FIXTURE_ONLY",
            "outcome": OUTCOME_REJECTED_CONTRACT,
            "errors": ["PATH_SECURITY_REJECTED: explicit base_dir inside fixtures directory is required"],
            "scan": None,
        }

    try:
        resolved_path = validate_contained_file(file_path, base_dir=base_dir)
        raw_bytes = read_bounded_bytes(resolved_path, contracts.MAX_INPUT_FILE_BYTES, label="Payload")
    except (ValueError, OSError) as exc:
        err_msg = str(exc) if isinstance(exc, ValueError) else f"FILE_ACCESS_REJECTED: {type(exc).__name__}"
        return EXIT_RECEIPT_OR_SCOPE_REJECTED, {
            "command": "scan-pii",
            "gate_version": "slice3-1.1",
            "governance_mode": "SYNTHETIC_FIXTURE_ONLY",
            "outcome": OUTCOME_REJECTED_CONTRACT,
            "errors": [err_msg],
            "scan": None,
        }

    ext = resolved_path.suffix.lstrip(".").lower()
    if ext not in SUPPORTED_DATASET_FORMATS.get(dataset_id, frozenset()):
        scan_res = _scan_verified_bytes(raw_bytes, dataset_id, ext)
        return EXIT_PII_REJECTED, {
            "command": "scan-pii",
            "gate_version": "slice3-1.1",
            "governance_mode": "SYNTHETIC_FIXTURE_ONLY",
            "scr_override_ref": None,
            "outcome": scan_res.status,
            "scan": scan_res.to_dict(),
        }

    scan_res = _scan_verified_bytes(raw_bytes, dataset_id, ext)
    exit_code = EXIT_PASS_ZERO_PII if scan_res.status == OUTCOME_PASS_ZERO_PII else EXIT_PII_REJECTED
    return exit_code, {
        "command": "scan-pii",
        "gate_version": "slice3-1.1",
        "governance_mode": "SYNTHETIC_FIXTURE_ONLY",
        "scr_override_ref": None,
        "outcome": scan_res.status,
        "scan": scan_res.to_dict(),
    }


def run_gatekeeper(
    manifest_path: Union[Path, str],
    base_dir: Union[Path, str],
    *,
    approved_scr: Optional[str] = None,
    report_out: Optional[Path] = None,
    receipt_register_out: Optional[Path] = None,
    mode: str = contracts.MODE_SYNTHETIC_FIXTURE,
    landing_root: Optional[Union[Path, str]] = None,
    mc06_registry_path: Optional[Union[Path, str]] = None,
    demo_root: Optional[Union[Path, str]] = None,
    demo_registry_path: Optional[Union[Path, str]] = None,
) -> Tuple[int, Dict[str, Any]]:
    """Runs verify-receipt once into an immutable byte buffer and scans those identical verified bytes."""
    synthetic_only = mode == contracts.MODE_SYNTHETIC_FIXTURE
    gov_mode = mode if mode in contracts.ALL_GOVERNANCE_MODES else str(mode)
    receipt = verify_receipt_manifest(
        manifest_path,
        base_dir,
        approved_scr=approved_scr,
        synthetic_only=synthetic_only,
        landing_root=landing_root,
        mc06_registry_path=mc06_registry_path,
        mode=mode,
        demo_root=demo_root,
        demo_registry_path=demo_registry_path,
    )
    if (
        not receipt.accepted
        or receipt.verified_bytes is None
        or not receipt.dataset_id
        or not receipt.file_format
    ):
        report = {
            "command": "gatekeep",
            "gate_version": "slice3-1.1",
            "governance_mode": gov_mode,
            "outcome": OUTCOME_REJECTED_CONTRACT,
            "receipt": receipt.to_dict(),
            "scan": None,
            "receipt_register_row": build_receipt_register_row(
                receipt,
                row_count=0,
                column_count=0,
                gate_outcome=OUTCOME_REJECTED_CONTRACT,
            ),
        }
        _write_optional_outputs(report, report_out, receipt_register_out)
        return EXIT_RECEIPT_OR_SCOPE_REJECTED, report

    # AUD-05: scan the exact immutable bytes authenticated by SHA-256 without reopening the path
    if mode == contracts.MODE_INDEPENDENT_DEMO:
        scan_res = _scan_verified_bytes(
            receipt.verified_bytes,
            receipt.dataset_id,
            receipt.file_format.lower(),
            allowed_formats=contracts.DEMO_DATASET_FORMATS,
        )
    else:
        scan_res = _scan_verified_bytes(receipt.verified_bytes, receipt.dataset_id, receipt.file_format.lower())
    outcome = OUTCOME_PASS_ZERO_PII if scan_res.status == OUTCOME_PASS_ZERO_PII else OUTCOME_FAIL_PII_REJECTED
    exit_code = EXIT_PASS_ZERO_PII if outcome == OUTCOME_PASS_ZERO_PII else EXIT_PII_REJECTED

    row_dict = build_receipt_register_row(
        receipt,
        row_count=scan_res.row_count,
        column_count=scan_res.column_count,
        gate_outcome=outcome,
    )
    report = {
        "command": "gatekeep",
        "gate_version": "slice3-1.1",
        "governance_mode": gov_mode,
        "outcome": outcome,
        "receipt": receipt.to_dict(),
        "scan": scan_res.to_dict(),
        "receipt_register_row": row_dict,
    }
    _write_optional_outputs(report, report_out, receipt_register_out)
    return exit_code, report


def _write_optional_outputs(
    report: Dict[str, Any],
    report_out: Optional[Path],
    receipt_register_out: Optional[Path],
) -> None:
    """Writes deterministic JSON report and/or XLSX receipt register after output-path safety checks."""
    if report_out is not None:
        _assert_safe_output_path(report_out)
        report_out.parent.mkdir(parents=True, exist_ok=True)
        report_out.write_text(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=True) + "\n", encoding="utf-8")
    if receipt_register_out is not None and "receipt_register_row" in report:
        _assert_safe_output_path(receipt_register_out)
        export_receipt_register_xlsx(receipt_register_out, report["receipt_register_row"])


def build_parser() -> argparse.ArgumentParser:
    """Builds CLI argument parser enforcing Track 1 boundaries and explicit fixture or Stage 3B containment."""
    scr_help = (
        "Disabled placeholder: arbitrary SCR strings never authorise PM11/PM12; "
        "any supplied value is rejected until a governed SCR source is implemented."
    )
    parser = argparse.ArgumentParser(
        prog="gatekeeper_cli",
        description="AureoleBI Pre-Ingestion Export Receipt & PII Gatekeeper CLI (Dual-Mode Governance).",
    )
    sub = parser.add_subparsers(dest="subcommand", required=True)

    p_verify = sub.add_parser("verify-receipt", help="Verify manifest, scope, containment, and SHA-256.")
    p_verify.add_argument("--manifest", type=Path, required=True, help="Path to receipt manifest JSON.")
    p_verify.add_argument("--base-dir", type=Path, required=True, help="Directory inside permitted containment root.")
    p_verify.add_argument("--approved-scr", type=str, default=None, help=scr_help)
    p_verify.add_argument("--receipt-register-out", type=Path, default=None, help="Optional XLSX output path.")
    p_verify.add_argument(
        "--mode",
        choices=[contracts.MODE_SYNTHETIC_FIXTURE, contracts.MODE_STAGE3B_AUTHORIZED, contracts.MODE_INDEPENDENT_DEMO],
        default=contracts.MODE_SYNTHETIC_FIXTURE,
        help="Governance mode (defaults to SYNTHETIC_FIXTURE_ONLY).",
    )
    p_verify.add_argument("--landing-root", type=Path, default=None, help="Authorized landing root for STAGE3B_AUTHORIZED mode.")
    p_verify.add_argument("--mc06-registry", type=Path, default=None, help="Signed MC-06 release registry JSON for STAGE3B_AUTHORIZED mode.")
    p_verify.add_argument("--demo-root", type=Path, default=None, help="Isolated demo platform root for INDEPENDENT_DEMO mode.")
    p_verify.add_argument("--demo-registry", type=Path, default=None, help="Dedicated demo authorization registry JSON for INDEPENDENT_DEMO mode.")

    p_scan = sub.add_parser("scan-pii", help="Scan a fixture file directly for ANON-01..ANON-05 compliance.")
    p_scan.add_argument("--file", type=str, required=True, help="Relative POSIX path inside --base-dir.")
    p_scan.add_argument("--dataset", type=str, required=True, help="Track 1 dataset ID (PM01, PM04, PM05, PM06).")
    p_scan.add_argument("--base-dir", type=Path, required=True, help="Required containment root inside fixtures directory.")
    p_scan.add_argument("--approved-scr", type=str, default=None, help=scr_help)

    p_gate = sub.add_parser("gatekeep", help="Run full verify-receipt + immutable-buffer scan-pii workflow.")
    p_gate.add_argument("--manifest", type=Path, required=True, help="Path to receipt manifest JSON.")
    p_gate.add_argument("--base-dir", type=Path, required=True, help="Directory inside permitted containment root.")
    p_gate.add_argument("--approved-scr", type=str, default=None, help=scr_help)
    p_gate.add_argument("--report-out", type=Path, default=None, help="Optional deterministic JSON report path.")
    p_gate.add_argument("--receipt-register-out", type=Path, default=None, help="Optional XLSX output path.")
    p_gate.add_argument(
        "--mode",
        choices=[contracts.MODE_SYNTHETIC_FIXTURE, contracts.MODE_STAGE3B_AUTHORIZED, contracts.MODE_INDEPENDENT_DEMO],
        default=contracts.MODE_SYNTHETIC_FIXTURE,
        help="Governance mode (defaults to SYNTHETIC_FIXTURE_ONLY).",
    )
    p_gate.add_argument("--landing-root", type=Path, default=None, help="Authorized landing root for STAGE3B_AUTHORIZED mode.")
    p_gate.add_argument("--mc06-registry", type=Path, default=None, help="Signed MC-06 release registry JSON for STAGE3B_AUTHORIZED mode.")
    p_gate.add_argument("--demo-root", type=Path, default=None, help="Isolated demo platform root for INDEPENDENT_DEMO mode.")
    p_gate.add_argument("--demo-registry", type=Path, default=None, help="Dedicated demo authorization registry JSON for INDEPENDENT_DEMO mode.")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entrypoint emitting sanitized deterministic JSON to stdout with zero traceback leakage on stderr."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.subcommand == "verify-receipt":
            exit_code, result = run_verify_receipt(
                args.manifest,
                args.base_dir,
                approved_scr=args.approved_scr,
                receipt_register_out=args.receipt_register_out,
                mode=args.mode,
                landing_root=args.landing_root,
                mc06_registry_path=args.mc06_registry,
                demo_root=args.demo_root,
                demo_registry_path=args.demo_registry,
            )
        elif args.subcommand == "scan-pii":
            exit_code, result = run_scan_pii(
                args.file,
                args.dataset,
                base_dir=args.base_dir,
                approved_scr=args.approved_scr,
            )
        else:
            exit_code, result = run_gatekeeper(
                args.manifest,
                args.base_dir,
                approved_scr=args.approved_scr,
                report_out=args.report_out,
                receipt_register_out=args.receipt_register_out,
                mode=args.mode,
                landing_root=args.landing_root,
                mc06_registry_path=args.mc06_registry,
                demo_root=args.demo_root,
                demo_registry_path=args.demo_registry,
            )
    except ValueError as exc:
        exit_code = EXIT_RECEIPT_OR_SCOPE_REJECTED
        result = {
            "command": args.subcommand,
            "gate_version": "slice3-1.1",
            "governance_mode": getattr(args, "mode", contracts.MODE_SYNTHETIC_FIXTURE),
            "outcome": OUTCOME_REJECTED_CONTRACT,
            "errors": [str(exc)],
        }
    except Exception as exc:
        # AUD-07: never expose tracebacks, local paths, or exception messages on stderr
        exit_code = EXIT_RECEIPT_OR_SCOPE_REJECTED
        result = {
            "command": args.subcommand,
            "gate_version": "slice3-1.1",
            "governance_mode": getattr(args, "mode", contracts.MODE_SYNTHETIC_FIXTURE),
            "outcome": OUTCOME_REJECTED_CONTRACT,
            "errors": [f"INTERNAL_EXECUTION_ERROR: {type(exc).__name__}"],
        }

    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
