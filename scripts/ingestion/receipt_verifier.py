"""Export Receipt, Authoritative Scope, Path-Boundary & TOCTOU Verifier (Batch 4, Slice 3)."""

from __future__ import annotations

import hashlib
import json
import os
import re
import stat
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any, Dict, List, Optional, Tuple, Union

import openpyxl

from . import contracts
from .contracts import (
    APPROVED_TRACK1_DATASETS,
    BATCH_ID_RE,
    DATASET_DISPLAY_IDS,
    DEMO_ALL_DATASETS,
    DEMO_AUTH_REF_RE,
    DEMO_DATASET_FORMATS,
    DEMO_FORBIDDEN_PROD_SOURCE_TAGS,
    DEMO_SYNTHETIC_CLASSIFICATIONS,
    FILENAME_RE,
    ISO_DATE_RE,
    MC06_REF_RE,
    MODE_INDEPENDENT_DEMO,
    MODE_STAGE3B_AUTHORIZED,
    MODE_SYNTHETIC_FIXTURE,
    OPTIONAL_SCR_DATASETS,
    OUTCOME_REJECTED_CONTRACT,
    RECEIPT_REGISTER_COLUMNS,
    SHA256_RE,
    SOURCE_SYSTEM_TAG_RE,
    SUPPORTED_DATASET_FORMATS,
    TARGET_ENTITY_CODE,
)

PERCENT_ENCODED_RE = re.compile(r"%[0-9A-Fa-f]{2}|%")
WINDOWS_DRIVE_RE = re.compile(r"^[A-Za-z]:")


@dataclass(frozen=True)
class ReceiptValidationResult:
    """Deterministic outcome of receipt, path-boundary, SHA-256, and Track 1 scope validation."""

    accepted: bool
    status: str
    errors: List[str]
    batch_id: Optional[str]
    dataset_id: Optional[str]
    original_filename: Optional[str]
    file_format: Optional[str]
    resolved_path: Optional[str]
    raw_storage_relpath: Optional[str]
    actual_sha256: Optional[str]
    file_size_bytes: Optional[int]
    data_classification: Optional[str]
    scr_override_ref: Optional[str]
    source_system_tag: Optional[str]
    mc06_release_ref: Optional[str]
    received_date: Optional[str]
    verified_bytes: Optional[bytes] = field(default=None, repr=False, compare=False)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes non-sensitive receipt validation metadata into JSON without raw payload bytes."""
        data = asdict(self)
        data.pop("verified_bytes", None)
        return data


def _is_reparse_or_link(path: Path) -> bool:
    """Checks whether an unresolved path node is a symbolic link or Windows NTFS junction."""
    if path.is_symlink():
        return True
    if hasattr(os.path, "isjunction") and os.path.isjunction(path):
        return True
    if hasattr(path, "is_junction") and path.is_junction():
        return True
    return False


def _assert_no_raw_path_tricks(raw_str: str, label: str) -> None:
    """Rejects UNC prefixes, empty/control chars, and unresolved '..' segments before resolution."""
    if not raw_str or raw_str != raw_str.strip() or any(ord(ch) < 32 for ch in raw_str):
        raise ValueError(f"{label} contains empty string, edge whitespace, or control characters")
    if raw_str.startswith("\\\\") or raw_str.startswith("//"):
        raise ValueError(f"{label} prohibits UNC or network share paths")
    if ".." in Path(raw_str).parts or ".." in PurePosixPath(raw_str.replace("\\", "/")).parts:
        raise ValueError(f"{label} prohibits unresolved '..' traversal segments")


def _assert_no_links_in_chain(raw_path: Path, label: str) -> Path:
    """Inspects unresolved node and every ancestor component for symlinks/junctions before resolve()."""
    _assert_no_raw_path_tricks(str(raw_path), label)
    if raw_path.drive and not raw_path.root:
        raise ValueError(f"{label} prohibits Windows drive-relative paths without root separator")
    abs_unresolved = raw_path if raw_path.is_absolute() else (Path.cwd() / raw_path)
    if ".." in abs_unresolved.parts:
        raise ValueError(f"{label} prohibits '..' segments")

    chain = [ancestor for ancestor in reversed(abs_unresolved.parents)] + [abs_unresolved]
    for node in chain:
        if _is_reparse_or_link(node):
            raise ValueError(f"Symlink/junction component rejected in {label}")
    return abs_unresolved


def _assert_not_in_prohibited_data_dirs(candidate: Path, *, raw_hint: Optional[str] = None) -> None:
    """Blocks access to data/raw, data/staging, and data/processed case-insensitively."""
    resolved_cand = candidate.resolve()
    cand_norm = os.path.normcase(str(resolved_cand))
    for prohibited in contracts.PROHIBITED_DATA_DIRS:
        prohibited_res = prohibited.resolve()
        proh_norm = os.path.normcase(str(prohibited_res))
        if resolved_cand.is_relative_to(prohibited_res) or cand_norm == proh_norm or cand_norm.startswith(proh_norm + os.sep):
            raise ValueError(f"Access inside prohibited data directory '{prohibited.name}' is forbidden under Slice 3")
    if raw_hint:
        norm_hint = raw_hint.replace("\\", "/").lower()
        for blocked in ("data/raw", "data/staging", "data/processed"):
            if blocked in norm_hint:
                raise ValueError(f"Path reference to '{blocked}' is forbidden under Slice 3")


def _get_verified_permitted_root() -> Path:
    """Verifies permitted synthetic fixture root has no symlinks/junctions and returns its resolved Path."""
    root = contracts.PERMITTED_FIXTURES_DIR
    _assert_no_links_in_chain(root, "PERMITTED_FIXTURES_DIR")
    resolved = root.resolve()
    if not resolved.is_dir():
        raise ValueError("Permitted synthetic fixtures root directory does not exist")
    return resolved


def validate_permitted_base_dir(base_dir: Union[Path, str]) -> Path:
    """Validates --base-dir against link chains, prohibited dirs, and containment inside fixtures root."""
    if base_dir is None:
        raise ValueError("PATH_SECURITY_REJECTED: explicit base_dir inside fixtures root is required")
    raw_str = str(base_dir)
    if PERCENT_ENCODED_RE.search(raw_str):
        raise ValueError("PATH_SECURITY_REJECTED: base_dir contains percent-encoded characters")

    unresolved = _assert_no_links_in_chain(Path(raw_str), "base_dir")
    _assert_not_in_prohibited_data_dirs(unresolved, raw_hint=raw_str)
    resolved_base = unresolved.resolve()
    if not resolved_base.is_dir():
        raise ValueError("PATH_SECURITY_REJECTED: base_dir does not exist or is not a directory")

    permitted_root = _get_verified_permitted_root()
    if not resolved_base.is_relative_to(permitted_root):
        raise ValueError("PATH_SECURITY_REJECTED: base_dir escapes permitted synthetic fixtures directory")
    _assert_not_in_prohibited_data_dirs(resolved_base)
    return resolved_base


def validate_permitted_manifest_path(manifest_path: Union[Path, str]) -> Path:
    """Validates manifest path containment inside permitted fixtures root and rejects symlinks/junctions."""
    if manifest_path is None:
        raise ValueError("PATH_SECURITY_REJECTED: manifest_path is required")
    raw_str = str(manifest_path)
    if PERCENT_ENCODED_RE.search(raw_str):
        raise ValueError("PATH_SECURITY_REJECTED: manifest_path contains percent-encoded characters")

    unresolved = _assert_no_links_in_chain(Path(raw_str), "manifest_path")
    _assert_not_in_prohibited_data_dirs(unresolved, raw_hint=raw_str)
    resolved_manifest = unresolved.resolve()
    permitted_root = _get_verified_permitted_root()
    if not resolved_manifest.is_relative_to(permitted_root):
        raise ValueError("PATH_SECURITY_REJECTED: manifest_path escapes permitted synthetic fixtures directory")
    _assert_not_in_prohibited_data_dirs(resolved_manifest)
    if not resolved_manifest.is_file():
        raise ValueError(f"Manifest file not found: {resolved_manifest.name}")
    return resolved_manifest


def validate_safe_relpath(
    raw_relpath: str,
    base_dir: Union[Path, str],
    *,
    synthetic_only: bool = True,
    landing_root: Optional[Union[Path, str]] = None,
    mode: Optional[str] = None,
    demo_root: Optional[Union[Path, str]] = None,
) -> Path:
    """Validates POSIX relative paths inside permitted base_dir without resolving links first."""
    eff_mode = mode if mode is not None else (MODE_SYNTHETIC_FIXTURE if synthetic_only else MODE_STAGE3B_AUTHORIZED)
    if eff_mode == MODE_SYNTHETIC_FIXTURE:
        resolved_base = validate_permitted_base_dir(base_dir)
        permitted_root = _get_verified_permitted_root()
    elif eff_mode == MODE_INDEPENDENT_DEMO:
        permitted_root = validate_demo_root(demo_root)
        unresolved_b = _assert_no_links_in_chain(Path(str(base_dir)), "base_dir")
        resolved_base = unresolved_b.resolve()
        if not resolved_base.is_dir() or not resolved_base.is_relative_to(permitted_root):
            raise ValueError("PATH_SECURITY_REJECTED: base_dir escapes independent demo platform root")
    else:
        permitted_root = validate_stage3b_landing_root(landing_root)
        unresolved_b = _assert_no_links_in_chain(Path(str(base_dir)), "base_dir")
        resolved_base = unresolved_b.resolve()
        if not resolved_base.is_dir() or not resolved_base.is_relative_to(permitted_root):
            raise ValueError("PATH_SECURITY_REJECTED: base_dir escapes authorized Stage 3B landing root")

    if not isinstance(raw_relpath, str) or not raw_relpath:
        raise ValueError("file_relpath must be a non-empty relative path string")
    if any(ch.isspace() or ord(ch) < 32 for ch in raw_relpath):
        raise ValueError("file_relpath must not contain whitespace or control characters")
    if "\\" in raw_relpath or "//" in raw_relpath:
        raise ValueError("file_relpath must use canonical POSIX forward slashes without duplicate separators")
    if raw_relpath.startswith("/") or WINDOWS_DRIVE_RE.match(raw_relpath) or ":" in raw_relpath:
        raise ValueError("file_relpath must not be absolute, drive-prefixed, or contain ':' stream separators")
    if PERCENT_ENCODED_RE.search(raw_relpath):
        raise ValueError("file_relpath contains prohibited percent-encoded path characters")

    posix = PurePosixPath(raw_relpath)
    parts = posix.parts
    if not parts or any(part in ("", ".", "..") for part in parts):
        raise ValueError("file_relpath contains invalid or directory-traversal segments")

    walk_path = resolved_base
    for part in parts:
        walk_path = walk_path / part
        if _is_reparse_or_link(walk_path):
            raise ValueError(f"Symlink/junction path segment rejected: {part}")

    resolved_target = walk_path.resolve()
    if not resolved_target.is_relative_to(resolved_base) or not resolved_target.is_relative_to(permitted_root):
        raise ValueError("Resolved target escapes allowed containment boundary")
    if eff_mode in (MODE_SYNTHETIC_FIXTURE, MODE_INDEPENDENT_DEMO):
        _assert_not_in_prohibited_data_dirs(resolved_target, raw_hint=raw_relpath)
    return resolved_target


def validate_contained_file(
    file_path: Union[Path, str],
    *,
    base_dir: Optional[Union[Path, str]] = None,
) -> Path:
    """Enforces synthetic fixture containment for direct API and scan-pii invocations."""
    if base_dir is not None:
        raw_str = file_path if isinstance(file_path, str) else file_path.as_posix()
        resolved = validate_safe_relpath(raw_str, base_dir, synthetic_only=True)
    else:
        if file_path is None:
            raise ValueError("PATH_SECURITY_REJECTED: file path is required")
        raw_str = str(file_path)
        if PERCENT_ENCODED_RE.search(raw_str):
            raise ValueError("PATH_SECURITY_REJECTED: file path contains percent-encoded characters")
        unresolved = _assert_no_links_in_chain(Path(raw_str), "file_path")
        _assert_not_in_prohibited_data_dirs(unresolved, raw_hint=raw_str)
        resolved = unresolved.resolve()
        permitted_root = _get_verified_permitted_root()
        if not resolved.is_relative_to(permitted_root):
            raise ValueError("PATH_SECURITY_REJECTED: file path escapes permitted synthetic fixtures directory")
        _assert_not_in_prohibited_data_dirs(resolved)

    if not resolved.is_file():
        raise ValueError(f"Target payload file not found: {resolved.name}")
    return resolved


def read_bounded_bytes(resolved_file: Path, max_bytes: int, *, label: str = "Payload") -> bytes:
    """Reads a regular file once into an immutable bounded bytes buffer without following links."""
    if _is_reparse_or_link(resolved_file):
        raise ValueError(f"PATH_SECURITY_REJECTED: symlink/junction rejected before opening {label}")

    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(resolved_file, flags)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise ValueError(f"PATH_SECURITY_REJECTED: {label} is not a regular file")
        if st.st_size <= 0:
            raise ValueError(f"{label} file is empty (0 bytes)")
        if st.st_size > max_bytes:
            raise ValueError(f"RESOURCE_LIMIT_EXCEEDED: {label} exceeds max allowed {max_bytes} bytes")
        chunks: list[bytes] = []
        total_read = 0
        with os.fdopen(fd, "rb") as fh:
            fd = -1  # Ownership transferred to fdopen wrapper
            while True:
                remaining = (max_bytes + 1) - total_read
                if remaining <= 0:
                    break
                piece = fh.read(min(1048576, remaining))
                if not piece:
                    break
                chunks.append(piece)
                total_read += len(piece)
                if total_read > max_bytes:
                    raise ValueError(f"RESOURCE_LIMIT_EXCEEDED: {label} stream exceeded max {max_bytes} bytes")
        data = b"".join(chunks)
    finally:
        if fd != -1:
            os.close(fd)

    if not data:
        raise ValueError(f"{label} file is empty (0 bytes)")
    if len(data) > max_bytes:
        raise ValueError(f"RESOURCE_LIMIT_EXCEEDED: {label} stream exceeded max {max_bytes} bytes")
    return data


def compute_sha256_bytes(data: bytes) -> str:
    """Computes lowercase hexadecimal SHA-256 digest over an exact in-memory buffer."""
    return hashlib.sha256(data).hexdigest().lower()


def compute_sha256(path: Path) -> str:
    """Computes bounded lowercase hexadecimal SHA-256 digest for a verified regular file."""
    return compute_sha256_bytes(read_bounded_bytes(path, contracts.MAX_INPUT_FILE_BYTES))


REDACTED_DATASET_ID = "[REDACTED_DATASET_ID]"


def sanitize_dataset_id(dataset_id: Any) -> Optional[str]:
    """Returns known dataset enum IDs verbatim and redacts untrusted arbitrary strings."""
    if not isinstance(dataset_id, str):
        return None
    if dataset_id in DATASET_DISPLAY_IDS:
        return dataset_id
    return REDACTED_DATASET_ID


def _validate_raw_storage_relpath(
    raw_storage_relpath: Any,
    batch_id: str,
    filename: str,
    *,
    mode: str = MODE_SYNTHETIC_FIXTURE,
) -> Optional[str]:
    """Verifies logical SQL/demo staging path without disk access."""
    if not isinstance(raw_storage_relpath, str):
        return "raw_storage_relpath must be a string"
    if "\\" in raw_storage_relpath or "//" in raw_storage_relpath or ".." in raw_storage_relpath:
        return "raw_storage_relpath contains unsafe traversal or backslash characters"
    if not BATCH_ID_RE.match(batch_id) or not FILENAME_RE.match(filename):
        return "raw_storage_relpath cannot be verified because batch_id or original_filename format is invalid"
    prefix = "demo/raw" if mode == MODE_INDEPENDENT_DEMO else "data/raw"
    expected = f"{prefix}/{batch_id}/{filename}"
    if raw_storage_relpath != expected:
        return f"raw_storage_relpath must equal exact contract path '{expected}'"
    return None


def validate_dataset_scope(
    dataset_id: Any,
    approved_scr: Optional[str] = None,
    *,
    mode: str = MODE_SYNTHETIC_FIXTURE,
    demo_registry_entry: Optional[Dict[str, Any]] = None,
) -> Tuple[bool, Optional[str]]:
    """Enforces strict Track 1 scope with mode-isolated INDEPENDENT_DEMO handling."""
    if not isinstance(dataset_id, str) or not dataset_id or dataset_id != dataset_id.strip():
        return False, "dataset_id must be a non-empty string without leading or trailing whitespace"

    if mode == MODE_INDEPENDENT_DEMO:
        if approved_scr is not None:
            return (
                False,
                "SCR_AUTHORIZATION_DISABLED: real --approved-scr arguments are rejected in INDEPENDENT_DEMO mode",
            )
        if dataset_id not in DEMO_ALL_DATASETS:
            return False, "OUT_OF_DEMO_SCOPE: dataset_id is outside independent demo scope (PM01, PM04, PM05, PM06, PM11, PM12)"
        if dataset_id in OPTIONAL_SCR_DATASETS and demo_registry_entry is not None:
            if demo_registry_entry.get("demo_optional_datasets_enabled") is not True or demo_registry_entry.get("isolated_from_real_scr") is not True:
                return (
                    False,
                    f"DEMO_OPTIONAL_DATASET_NOT_ENABLED: '{dataset_id}' requires isolated demo authorization flags without altering real SCR",
                )
        return True, None

    if approved_scr is not None or not contracts.SCR_AUTHORIZATION_ENABLED:
        if dataset_id in OPTIONAL_SCR_DATASETS:
            return (
                False,
                f"UNAPPROVED_DATASET_NO_GOVERNED_SCR: '{dataset_id}' is excluded under Track 1 Gate 3; "
                "no authoritative SCR approval source is active and arbitrary --approved-scr values are rejected",
            )
        if approved_scr is not None:
            return (
                False,
                "SCR_AUTHORIZATION_DISABLED: arbitrary --approved-scr arguments are rejected; "
                "no governed SCR approval mechanism is enabled",
            )

    if dataset_id in APPROVED_TRACK1_DATASETS:
        return True, None

    return False, "OUT_OF_APPROVED_TRACK1_SCOPE: dataset_id is outside approved Track 1 datasets (PM01, PM04, PM05, PM06)"


def _reject_duplicate_json_keys(pairs: List[Tuple[str, Any]]) -> Dict[str, Any]:
    """Object-pairs hook rejecting any duplicate JSON object keys at any nesting level (NEW-03)."""
    result: Dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"DUPLICATE_MANIFEST_KEY: duplicate JSON key '{key}'")
        result[key] = value
    return result


def _build_rejected_result(errors: List[str], meta: Dict[str, Any]) -> ReceiptValidationResult:
    """Constructs a sanitized failed ReceiptValidationResult preserving non-sensitive metadata."""
    return ReceiptValidationResult(
        accepted=False,
        status=OUTCOME_REJECTED_CONTRACT,
        errors=errors,
        batch_id=meta.get("batch_id") if isinstance(meta.get("batch_id"), str) else None,
        dataset_id=sanitize_dataset_id(meta.get("dataset_id")),
        original_filename=meta.get("original_filename") if isinstance(meta.get("original_filename"), str) else None,
        file_format=meta.get("file_format") if isinstance(meta.get("file_format"), str) else None,
        resolved_path=None,
        raw_storage_relpath=meta.get("raw_storage_relpath") if isinstance(meta.get("raw_storage_relpath"), str) else None,
        actual_sha256=None,
        file_size_bytes=None,
        data_classification=meta.get("data_classification") if isinstance(meta.get("data_classification"), str) else None,
        scr_override_ref=None,
        source_system_tag=meta.get("source_system_tag") if isinstance(meta.get("source_system_tag"), str) else None,
        mc06_release_ref=meta.get("mc06_release_ref") if isinstance(meta.get("mc06_release_ref"), str) else None,
        received_date=meta.get("received_date") if isinstance(meta.get("received_date"), str) else None,
        verified_bytes=None,
    )


def validate_stage3b_landing_root(landing_root: Optional[Union[Path, str]]) -> Path:
    """Validates an explicit Stage 3B landing root directory outside protected baselines and fixtures (CF-07)."""
    if landing_root is None:
        raise ValueError("PATH_SECURITY_REJECTED: explicit landing_root is required for STAGE3B_AUTHORIZED mode")
    raw_str = str(landing_root)
    if PERCENT_ENCODED_RE.search(raw_str):
        raise ValueError("PATH_SECURITY_REJECTED: landing_root contains percent-encoded characters")
    unresolved = _assert_no_links_in_chain(Path(raw_str), "landing_root")
    resolved_landing = unresolved.resolve()
    if not resolved_landing.is_dir():
        raise ValueError("PATH_SECURITY_REJECTED: landing_root does not exist or is not a directory")
    fixtures_root = _get_verified_permitted_root()
    if resolved_landing == fixtures_root or resolved_landing.is_relative_to(fixtures_root):
        raise ValueError("PATH_SECURITY_REJECTED: landing_root must not reside inside synthetic fixtures directory")
    repo_root = contracts.REPO_ROOT.resolve()
    protected_dirs = (
        (repo_root / "00_Project_Management").resolve(),
        (repo_root / "01_Requirements_and_Stakeholders").resolve(),
        (repo_root / "02_Business_Problems_and_Requirements").resolve(),
        (repo_root / "02_Data_Readiness").resolve(),
        (repo_root / "03_Data_Requirements").resolve(),
        (repo_root / "03_Database_Architecture").resolve(),
        (repo_root / "04_Independent_Demo_Platform").resolve(),
        (repo_root / "AureoleBI_Project_Handover").resolve(),
        (repo_root / "scripts").resolve(),
    )
    for pdir in protected_dirs:
        if resolved_landing == pdir or resolved_landing.is_relative_to(pdir):
            raise ValueError("PATH_SECURITY_REJECTED: landing_root overlaps protected repository directory")
    return resolved_landing


def validate_demo_root(demo_root: Optional[Union[Path, str]]) -> Path:
    """Validates an isolated directory root for INDEPENDENT_DEMO synthetic collection mode."""
    if demo_root is None:
        raise ValueError("PATH_SECURITY_REJECTED: explicit demo_root is required for INDEPENDENT_DEMO mode")
    raw_str = str(demo_root)
    if PERCENT_ENCODED_RE.search(raw_str):
        raise ValueError("PATH_SECURITY_REJECTED: demo_root contains percent-encoded characters")
    unresolved = _assert_no_links_in_chain(Path(raw_str), "demo_root")
    _assert_not_in_prohibited_data_dirs(unresolved, raw_hint=raw_str)
    resolved_demo = unresolved.resolve()
    if not resolved_demo.is_dir():
        raise ValueError("PATH_SECURITY_REJECTED: demo_root does not exist or is not a directory")
    fixtures_root = _get_verified_permitted_root()
    if resolved_demo == fixtures_root or resolved_demo.is_relative_to(fixtures_root):
        raise ValueError("PATH_SECURITY_REJECTED: demo_root must not overlap synthetic fixtures directory")
    repo_root = contracts.REPO_ROOT.resolve()
    disallowed_dirs = (
        (repo_root / "00_Project_Management").resolve(),
        (repo_root / "01_Requirements_and_Stakeholders").resolve(),
        (repo_root / "02_Business_Problems_and_Requirements").resolve(),
        (repo_root / "02_Data_Readiness").resolve(),
        (repo_root / "03_Data_Requirements").resolve(),
        (repo_root / "03_Database_Architecture").resolve(),
        (repo_root / "AureoleBI_Project_Handover").resolve(),
        (repo_root / "AureoleBI_Synthetic_Stage3B_DryRun").resolve(),
        (repo_root / "scripts").resolve(),
    )
    for pdir in disallowed_dirs:
        if resolved_demo == pdir or resolved_demo.is_relative_to(pdir):
            raise ValueError("PATH_SECURITY_REJECTED: demo_root overlaps protected Track 1, Track 2, or scripts directory")
    _assert_not_in_prohibited_data_dirs(resolved_demo)
    return resolved_demo


def verify_demo_authorization_registry(
    demo_auth_ref: str,
    dataset_id: str,
    batch_id: str,
    registry_path: Optional[Union[Path, str]],
) -> Tuple[Optional[str], Optional[Dict[str, Any]]]:
    """Verifies demo_auth_ref against a dedicated INDEPENDENT_DEMO registry without touching real MC-06 or SCR."""
    if registry_path is None:
        return "DEMO_REGISTRY_REQUIRED: explicit demo_registry_path is required for INDEPENDENT_DEMO mode", None
    raw_str = str(registry_path)
    if PERCENT_ENCODED_RE.search(raw_str):
        return "DEMO_REGISTRY_REJECTED: demo_registry_path contains percent-encoded characters", None
    if not DEMO_AUTH_REF_RE.match(demo_auth_ref):
        return "DEMO_AUTH_REF_INVALID: demo_auth_ref must match ^DEMO-[A-Z0-9_-]{4,115}$", None
    try:
        unresolved = _assert_no_links_in_chain(Path(raw_str), "demo_registry_path")
        _assert_not_in_prohibited_data_dirs(unresolved, raw_hint=raw_str)
        resolved_reg = unresolved.resolve()
        if not resolved_reg.is_file():
            return "DEMO_REGISTRY_REJECTED: demo_registry_path does not exist", None
        reg_bytes = read_bounded_bytes(resolved_reg, contracts.MAX_MANIFEST_BYTES, label="Demo_Registry")
        reg_data = json.loads(reg_bytes.decode("utf-8"), object_pairs_hook=_reject_duplicate_json_keys)
    except Exception as exc:
        return f"DEMO_REGISTRY_REJECTED: {exc if isinstance(exc, ValueError) else type(exc).__name__}", None

    if not isinstance(reg_data, dict):
        return "DEMO_REGISTRY_REJECTED: registry JSON must be an object", None
    if reg_data.get("registry_mode") != MODE_INDEPENDENT_DEMO:
        return "DEMO_REGISTRY_REJECTED: registry_mode must equal 'INDEPENDENT_DEMO'", None
    if reg_data.get("real_company_data_permitted") is not False:
        return "DEMO_REGISTRY_REJECTED: registry must explicitly set real_company_data_permitted=false", None
    if str(reg_data.get("real_mc01_to_mc06_status", "")).upper() != "PENDING":
        return "DEMO_REGISTRY_REJECTED: registry must preserve real_mc01_to_mc06_status='PENDING'", None

    auth_list = reg_data.get("demo_authorizations")
    if not isinstance(auth_list, list):
        return "DEMO_REGISTRY_REJECTED: registry JSON must contain a 'demo_authorizations' array", None

    for entry in auth_list:
        if not isinstance(entry, dict):
            continue
        if entry.get("demo_auth_ref") == demo_auth_ref:
            status = str(entry.get("status", "")).upper()
            if status not in ("DEMO_APPROVED", "DEMO_ACTIVE", "SYNTHETIC_APPROVED"):
                return f"DEMO_AUTH_NOT_ACTIVE: '{demo_auth_ref}' is not active/approved for demo (status={status})", None
            if entry.get("synthetic_only") is not True or entry.get("real_company_data_permitted") is not False:
                return "DEMO_AUTH_GUARD: demo registry entry must enforce synthetic_only=true and real_company_data_permitted=false", None
            if entry.get("target_entity_code") != TARGET_ENTITY_CODE:
                return f"DEMO_AUTH_ENTITY_MISMATCH: target_entity_code must be '{TARGET_ENTITY_CODE}'", None
            allowed_datasets = entry.get("allowed_datasets")
            if not isinstance(allowed_datasets, list) or dataset_id not in allowed_datasets:
                return f"DEMO_AUTH_SCOPE_MISMATCH: demo token is not authorized for dataset '{dataset_id}'", None
            if dataset_id in OPTIONAL_SCR_DATASETS:
                if entry.get("demo_optional_datasets_enabled") is not True or entry.get("isolated_from_real_scr") is not True:
                    return f"DEMO_OPTIONAL_SCOPE_REJECTED: '{dataset_id}' requires demo_optional_datasets_enabled=true and isolated_from_real_scr=true", None
            allowed_batch = entry.get("batch_id")
            if isinstance(allowed_batch, str) and allowed_batch and allowed_batch != batch_id:
                return "DEMO_AUTH_BATCH_MISMATCH: demo token is bound to a different batch_id", None
            allowed_batches = entry.get("allowed_batches")
            if isinstance(allowed_batches, list) and batch_id not in allowed_batches:
                return "DEMO_AUTH_BATCH_MISMATCH: demo token is not authorized for batch_id", None
            return None, entry

    return "DEMO_AUTH_UNAUTHORIZED: demo_auth_ref was not found in the independent demo authorization registry", None


def verify_mc06_release_registry(
    mc06_release_ref: str,
    dataset_id: str,
    batch_id: str,
    registry_path: Optional[Union[Path, str]],
) -> Optional[str]:
    """Verifies mc06_release_ref against a signed MC-06 release registry in STAGE3B_AUTHORIZED mode (CF-09)."""
    if registry_path is None:
        return "MC06_REGISTRY_REQUIRED: explicit mc06_registry_path is required for STAGE3B_AUTHORIZED mode"
    raw_str = str(registry_path)
    if PERCENT_ENCODED_RE.search(raw_str):
        return "MC06_REGISTRY_REJECTED: registry_path contains percent-encoded characters"
    try:
        unresolved = _assert_no_links_in_chain(Path(raw_str), "mc06_registry_path")
        resolved_reg = unresolved.resolve()
        if not resolved_reg.is_file():
            return "MC06_REGISTRY_REJECTED: mc06_registry_path does not exist"
        reg_bytes = read_bounded_bytes(resolved_reg, contracts.MAX_MANIFEST_BYTES, label="MC06_Registry")
        reg_data = json.loads(reg_bytes.decode("utf-8"), object_pairs_hook=_reject_duplicate_json_keys)
    except Exception as exc:
        return f"MC06_REGISTRY_REJECTED: {exc if isinstance(exc, ValueError) else type(exc).__name__}"

    rel_list = reg_data.get("authorized_releases") if isinstance(reg_data, dict) else None
    if not isinstance(rel_list, list) and isinstance(reg_data, dict):
        rel_list = reg_data.get("releases")
    if not isinstance(rel_list, list):
        return "MC06_REGISTRY_REJECTED: registry JSON must contain an 'authorized_releases' or 'releases' array"

    for entry in rel_list:
        if not isinstance(entry, dict):
            continue
        if entry.get("mc06_release_ref") == mc06_release_ref:
            status = str(entry.get("status", "")).upper()
            if status not in ("CONFIRMED", "SIGNED", "APPROVED"):
                return f"MC06_RELEASE_NOT_SIGNED: release '{mc06_release_ref}' is not signed/approved (status={status})"
            target_ent = entry.get("target_entity_code", TARGET_ENTITY_CODE)
            if target_ent != TARGET_ENTITY_CODE:
                return f"MC06_RELEASE_ENTITY_MISMATCH: target_entity_code must be '{TARGET_ENTITY_CODE}'"
            allowed_datasets = entry.get("allowed_datasets") or entry.get("authorized_datasets")
            if isinstance(allowed_datasets, list) and dataset_id not in allowed_datasets:
                return f"MC06_RELEASE_SCOPE_MISMATCH: release token is not authorized for dataset '{dataset_id}'"
            allowed_batch = entry.get("batch_id")
            if isinstance(allowed_batch, str) and allowed_batch and allowed_batch != batch_id:
                return "MC06_RELEASE_BATCH_MISMATCH: release token is bound to a different batch_id"
            allowed_batches = entry.get("authorized_batches")
            if isinstance(allowed_batches, list) and batch_id not in allowed_batches:
                return "MC06_RELEASE_BATCH_MISMATCH: release token is not authorized for batch_id"
            return None

    return "MC06_RELEASE_UNAUTHORIZED: mc06_release_ref was not found as CONFIRMED/SIGNED in the MC-06 authorization registry"


def verify_receipt_manifest(
    manifest_path: Union[Path, str],
    base_dir: Union[Path, str],
    *,
    approved_scr: Optional[str] = None,
    synthetic_only: bool = True,
    landing_root: Optional[Union[Path, str]] = None,
    mc06_registry_path: Optional[Union[Path, str]] = None,
    mode: Optional[str] = None,
    demo_root: Optional[Union[Path, str]] = None,
    demo_registry_path: Optional[Union[Path, str]] = None,
) -> ReceiptValidationResult:
    """Validates manifest containment, governance-mode scope, path safety, SHA-256, and returns bounded verified bytes."""
    eff_mode = mode if mode is not None else (MODE_SYNTHETIC_FIXTURE if synthetic_only else MODE_STAGE3B_AUTHORIZED)
    if eff_mode not in contracts.ALL_GOVERNANCE_MODES:
        return _build_rejected_result([f"INVALID_GOVERNANCE_MODE: unsupported mode '{eff_mode}'"], {})
    if eff_mode == MODE_INDEPENDENT_DEMO and (landing_root is not None or mc06_registry_path is not None):
        return _build_rejected_result(
            ["MODE_CONFLICT_REJECTED: STAGE3B landing_root/mc06_registry_path cannot be used in INDEPENDENT_DEMO mode"],
            {},
        )
    if eff_mode == MODE_STAGE3B_AUTHORIZED and (demo_root is not None or demo_registry_path is not None):
        return _build_rejected_result(
            ["MODE_CONFLICT_REJECTED: INDEPENDENT_DEMO demo_root/demo_registry_path cannot be used in STAGE3B_AUTHORIZED mode"],
            {},
        )
    if eff_mode == MODE_SYNTHETIC_FIXTURE and (
        landing_root is not None or mc06_registry_path is not None or demo_root is not None or demo_registry_path is not None
    ):
        return _build_rejected_result(
            ["MODE_CONFLICT_REJECTED: external landing/demo arguments are forbidden in SYNTHETIC_FIXTURE_ONLY mode"],
            {},
        )

    try:
        if eff_mode == MODE_SYNTHETIC_FIXTURE:
            resolved_manifest = validate_permitted_manifest_path(manifest_path)
            resolved_base = validate_permitted_base_dir(base_dir)
        else:
            verified_root = (
                validate_demo_root(demo_root)
                if eff_mode == MODE_INDEPENDENT_DEMO
                else validate_stage3b_landing_root(landing_root)
            )
            root_label = "independent demo platform root" if eff_mode == MODE_INDEPENDENT_DEMO else "authorized Stage 3B landing root"
            if manifest_path is None or base_dir is None:
                raise ValueError("PATH_SECURITY_REJECTED: manifest_path and base_dir are required")
            for lbl, raw_p in (("manifest_path", str(manifest_path)), ("base_dir", str(base_dir))):
                if PERCENT_ENCODED_RE.search(raw_p):
                    raise ValueError(f"PATH_SECURITY_REJECTED: {lbl} contains percent-encoded characters")
            unres_m = _assert_no_links_in_chain(Path(str(manifest_path)), "manifest_path")
            unres_b = _assert_no_links_in_chain(Path(str(base_dir)), "base_dir")
            resolved_manifest = unres_m.resolve()
            resolved_base = unres_b.resolve()
            if not resolved_manifest.is_relative_to(verified_root):
                raise ValueError(f"PATH_SECURITY_REJECTED: manifest_path escapes {root_label}")
            if not resolved_base.is_relative_to(verified_root) or not resolved_base.is_dir():
                raise ValueError(f"PATH_SECURITY_REJECTED: base_dir escapes {root_label}")
            if not resolved_manifest.is_file():
                raise ValueError(f"Manifest file not found: {resolved_manifest.name}")
        manifest_bytes = read_bounded_bytes(resolved_manifest, contracts.MAX_MANIFEST_BYTES, label="Manifest")
        raw_data = json.loads(manifest_bytes.decode("utf-8"), object_pairs_hook=_reject_duplicate_json_keys)
    except ValueError as exc:
        return _build_rejected_result([str(exc)], {})
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return _build_rejected_result([f"Invalid manifest JSON or unreadable file: {type(exc).__name__}"], {})

    if not isinstance(raw_data, dict):
        return _build_rejected_result(["Manifest JSON root must be an object"], {})

    errors: List[str] = []

    required_keys = (
        "batch_id",
        "dataset_id",
        "original_filename",
        "file_relpath",
        "raw_storage_relpath",
        "sha256_checksum",
        "target_entity_code",
        "source_system_tag",
        "mc06_release_ref",
        "received_date",
        "data_classification",
    )
    missing = [k for k in required_keys if k not in raw_data or raw_data.get(k) in (None, "")]
    if missing:
        errors.append(f"Missing required manifest fields: {', '.join(missing)}")
        return _build_rejected_result(errors, raw_data)

    type_errors: List[str] = []
    for req_key in required_keys:
        req_val = raw_data[req_key]
        if not isinstance(req_val, str):
            type_errors.append(f"INVALID_MANIFEST_FIELD: '{req_key}' must be a string")
        elif req_key != "file_relpath" and req_val != req_val.strip():
            errors.append(f"INVALID_MANIFEST_FIELD: '{req_key}' must not contain leading or trailing whitespace")
    if type_errors:
        return _build_rejected_result(type_errors, raw_data)

    data_classification = raw_data["data_classification"]
    demo_entry: Optional[Dict[str, Any]] = None
    if eff_mode == MODE_SYNTHETIC_FIXTURE:
        if data_classification != "SYNTHETIC_FIXTURE":
            errors.append("SYNTHETIC_ONLY_GUARD: manifest data_classification must equal 'SYNTHETIC_FIXTURE'")
    elif eff_mode == MODE_INDEPENDENT_DEMO:
        if data_classification not in contracts.DEMO_SYNTHETIC_CLASSIFICATIONS:
            errors.append(
                "DEMO_CLASSIFICATION_GUARD: manifest data_classification must be 'SYNTHETIC' or "
                f"'{contracts.DATA_CLASSIFICATION_INDEPENDENT_DEMO}' in INDEPENDENT_DEMO mode"
            )
        if raw_data.get("synthetic_label") != "SYNTHETIC":
            errors.append("DEMO_SYNTHETIC_LABEL_REQUIRED: manifest synthetic_label must equal 'SYNTHETIC'")
    else:
        if data_classification not in (contracts.DATA_CLASSIFICATION_STAGE3B, "STAGE_3B_AUTHORIZED"):
            errors.append(
                f"STAGE3B_CLASSIFICATION_GUARD: manifest data_classification must equal '{contracts.DATA_CLASSIFICATION_STAGE3B}' or 'STAGE_3B_AUTHORIZED' in STAGE3B_AUTHORIZED mode"
            )

    dataset_id = raw_data["dataset_id"]
    batch_id = raw_data["batch_id"]
    if not BATCH_ID_RE.match(batch_id):
        errors.append("batch_id must match ^BATCH_[0-9]{8}_[0-9]{3,}$")
    else:
        try:
            datetime.strptime(batch_id.split("_")[1], "%Y%m%d")
        except ValueError:
            errors.append("batch_id contains an invalid YYYYMMDD calendar date")

    if eff_mode == MODE_INDEPENDENT_DEMO:
        demo_auth_ref = raw_data.get("demo_auth_ref")
        if not isinstance(demo_auth_ref, str) or not demo_auth_ref:
            errors.append("DEMO_AUTH_REF_REQUIRED: manifest must supply demo_auth_ref in INDEPENDENT_DEMO mode")
        else:
            demo_err, demo_entry = verify_demo_authorization_registry(
                demo_auth_ref,
                dataset_id,
                batch_id,
                demo_registry_path,
            )
            if demo_err:
                errors.append(f"DEMO_AUTHORIZATION_REJECTED: {demo_err}")

    scope_ok, scope_err = validate_dataset_scope(
        dataset_id,
        approved_scr,
        mode=eff_mode,
        demo_registry_entry=demo_entry,
    )
    if not scope_ok and scope_err:
        errors.append(scope_err)

    original_filename = raw_data["original_filename"]
    fn_match = FILENAME_RE.match(original_filename)
    file_ext: Optional[str] = fn_match.group(2) if fn_match else None
    format_map = DEMO_DATASET_FORMATS if eff_mode == MODE_INDEPENDENT_DEMO else SUPPORTED_DATASET_FORMATS
    if not fn_match:
        errors.append("original_filename fails ^(PM01|PM04|PM05|PM06|PM11|PM12)_BATCH_YYYYMMDD_NNN_<sha8>.(csv|xlsx|pdf|txt)$")
    else:
        fn_parts = original_filename.rsplit(".", 1)[0].split("_")
        fn_dataset, fn_batch = fn_parts[0], "_".join(fn_parts[1:4])
        if fn_dataset != dataset_id:
            errors.append("Filename dataset prefix does not match manifest dataset_id")
        if fn_batch != batch_id:
            errors.append("Filename batch segment does not match manifest batch_id")
        allowed_exts = format_map.get(dataset_id, frozenset())
        if file_ext not in allowed_exts:
            errors.append(f"Extension '.{file_ext}' is not supported for declared dataset_id")
        declared_fmt = raw_data.get("file_format")
        if declared_fmt is not None:
            if not isinstance(declared_fmt, str) or declared_fmt != declared_fmt.strip() or declared_fmt.lower() != file_ext:
                errors.append("Manifest file_format does not match original_filename extension")

    raw_path_err = _validate_raw_storage_relpath(
        raw_data["raw_storage_relpath"], batch_id, original_filename, mode=eff_mode
    )
    if raw_path_err:
        errors.append(raw_path_err)

    if raw_data["target_entity_code"] != TARGET_ENTITY_CODE:
        errors.append(f"target_entity_code must equal '{TARGET_ENTITY_CODE}'")
    if not SOURCE_SYSTEM_TAG_RE.match(raw_data["source_system_tag"]):
        errors.append("source_system_tag fails ^[A-Z0-9][A-Z0-9_]{2,59}$")
    elif eff_mode == MODE_INDEPENDENT_DEMO:
        src_tag_u = raw_data["source_system_tag"].upper()
        if src_tag_u in DEMO_FORBIDDEN_PROD_SOURCE_TAGS or ("SYNTH" not in src_tag_u and "DEMO" not in src_tag_u):
            errors.append("DEMO_SOURCE_TAG_GUARD: source_system_tag in INDEPENDENT_DEMO must indicate SYNTH/DEMO origin")
    if not MC06_REF_RE.match(raw_data["mc06_release_ref"]):
        errors.append("mc06_release_ref fails ^[A-Z0-9][A-Z0-9_-]{3,119}$")
    elif eff_mode == MODE_INDEPENDENT_DEMO:
        if raw_data["mc06_release_ref"].upper().startswith("MC06"):
            errors.append("DEMO_MC06_GUARD: real MC06-* release tokens are forbidden in INDEPENDENT_DEMO mode")
    elif eff_mode == MODE_STAGE3B_AUTHORIZED:
        mc06_err = verify_mc06_release_registry(
            raw_data["mc06_release_ref"],
            dataset_id,
            batch_id,
            mc06_registry_path,
        )
        if mc06_err:
            errors.append(f"MC06_AUTHORIZATION_REJECTED: {mc06_err}")

    received_date = raw_data["received_date"]
    if not ISO_DATE_RE.match(received_date):
        errors.append("received_date must follow YYYY-MM-DD")
    else:
        try:
            datetime.strptime(received_date, "%Y-%m-%d")
        except ValueError:
            errors.append("received_date is not a valid calendar date")

    manifest_sha = raw_data["sha256_checksum"]
    if not SHA256_RE.match(manifest_sha):
        errors.append("sha256_checksum must be 64 lowercase hexadecimal characters")

    # Strict file_size_bytes validation rejecting booleans (subclass of int), strings, negatives, and out-of-range
    declared_size = raw_data.get("file_size_bytes")
    if declared_size is not None:
        if isinstance(declared_size, bool) or not isinstance(declared_size, int):
            errors.append("INVALID_FILE_SIZE_TYPE: file_size_bytes must be a non-boolean integer")
        elif declared_size <= 0:
            errors.append("INVALID_FILE_SIZE_RANGE: file_size_bytes must be a positive integer")
        elif declared_size > contracts.MAX_INPUT_FILE_BYTES:
            errors.append(f"RESOURCE_LIMIT_EXCEEDED: file_size_bytes exceeds max allowed {contracts.MAX_INPUT_FILE_BYTES} bytes")

    resolved_file: Optional[Path] = None
    try:
        resolved_file = validate_safe_relpath(
            raw_data["file_relpath"],
            resolved_base,
            synthetic_only=(eff_mode == MODE_SYNTHETIC_FIXTURE),
            landing_root=landing_root,
            mode=eff_mode,
            demo_root=demo_root,
        )
    except ValueError as exc:
        errors.append(f"PATH_SECURITY_REJECTED: {exc}")

    if resolved_file is not None:
        if resolved_file.name != original_filename:
            errors.append("Resolved file basename does not match original_filename")
        if not resolved_file.is_file():
            errors.append("Target payload file does not exist")

    if errors or resolved_file is None:
        return _build_rejected_result(errors, raw_data)

    # Single bounded read eliminates TOCTOU race between verification and PII scan (AUD-05, AUD-06)
    try:
        payload_bytes = read_bounded_bytes(resolved_file, contracts.MAX_INPUT_FILE_BYTES, label="Payload")
    except (ValueError, OSError) as exc:
        return _build_rejected_result([f"PAYLOAD_READ_REJECTED: {exc if isinstance(exc, ValueError) else type(exc).__name__}"], raw_data)

    actual_size = len(payload_bytes)
    if declared_size is not None and declared_size != actual_size:
        return _build_rejected_result(["file_size_bytes does not match actual file byte length"], raw_data)

    actual_sha256 = compute_sha256_bytes(payload_bytes)
    if actual_sha256 != manifest_sha:
        return _build_rejected_result(["SHA256_MISMATCH: file digest does not match manifest sha256_checksum"], raw_data)

    fn_sha8 = original_filename.rsplit(".", 1)[0].split("_")[4]
    if actual_sha256[:8] != fn_sha8:
        return _build_rejected_result(["SHA256_PREFIX_MISMATCH: filename 8-char hash prefix does not match file SHA-256"], raw_data)

    if eff_mode == MODE_INDEPENDENT_DEMO:
        from .pii_scanner import payload_contains_synthetic_marker

        if not file_ext or not payload_contains_synthetic_marker(payload_bytes, file_ext):
            return _build_rejected_result(
                ["DEMO_NON_SYNTHETIC_PAYLOAD_REJECTED: file payload lacks required uppercase 'SYNTHETIC' label for INDEPENDENT_DEMO mode"],
                raw_data,
            )

    return ReceiptValidationResult(
        accepted=True,
        status="RECEIPT_VERIFIED",
        errors=[],
        batch_id=batch_id,
        dataset_id=dataset_id,
        original_filename=original_filename,
        file_format=file_ext.upper() if file_ext else None,
        resolved_path=str(resolved_file),
        raw_storage_relpath=str(raw_data["raw_storage_relpath"]),
        actual_sha256=actual_sha256,
        file_size_bytes=actual_size,
        data_classification=data_classification,
        scr_override_ref=None,
        source_system_tag=str(raw_data["source_system_tag"]).strip(),
        mc06_release_ref=str(raw_data["mc06_release_ref"]).strip(),
        received_date=received_date,
        verified_bytes=payload_bytes,
    )


def build_receipt_register_row(
    receipt: ReceiptValidationResult,
    *,
    row_count: int,
    column_count: int,
    gate_outcome: str,
) -> Dict[str, Any]:
    """Builds a dict matching TEMPLATE_Dataset_Receipt_Register.xlsx column headings."""
    verified_flag = "YES" if gate_outcome == "PASS_ZERO_PII" else "NO"
    safe_dataset_id = sanitize_dataset_id(receipt.dataset_id)
    dataset_label = DATASET_DISPLAY_IDS.get(safe_dataset_id or "", safe_dataset_id or "UNKNOWN")
    note = f"Classification={receipt.data_classification or 'UNKNOWN'}"

    values = (
        receipt.batch_id or "",
        dataset_label,
        TARGET_ENTITY_CODE,
        receipt.original_filename or "",
        receipt.file_format or "",
        receipt.source_system_tag or "",
        receipt.mc06_release_ref or "",
        receipt.received_date or "",
        row_count,
        column_count,
        verified_flag,
        receipt.actual_sha256 or "",
        receipt.raw_storage_relpath or "",
        gate_outcome,
        note,
    )
    return dict(zip(RECEIPT_REGISTER_COLUMNS, values))


def export_receipt_register_xlsx(output_path: Path, row_data: Dict[str, Any]) -> None:
    """Writes a standalone 15-column Receipt Register workbook aligned with Template A without mutating baselines."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Dataset_Receipt_Register"
    ws.append(list(RECEIPT_REGISTER_COLUMNS))
    ws.append([row_data.get(col, "") for col in RECEIPT_REGISTER_COLUMNS])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)
    wb.close()
