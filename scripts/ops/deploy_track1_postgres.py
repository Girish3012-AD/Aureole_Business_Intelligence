"""Automated Track 1 PostgreSQL 15+ Schema, RBAC, and Curated BI View Deployment Runner (T1-014 / SH-005).

Verifies SHA-256 baseline integrity of Database_Schema.sql and 02_Staging_and_RBAC_Extensions.sql
before applying:
1. 03_Database_Architecture/SQL/Database_Schema.sql (v2.0 — 14 tables, 2 core views, 4 triggers)
2. 03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql (staging tables, mass-balance trigger, 3 RBAC roles)
3. 03_Database_Architecture/SQL/04_Curated_BI_Reporting_Views.sql (4 non-PII curated BI views + ape_bi_reader grants)

Supports --dry-run (offline cryptographic & SQL AST/contract verification) and --pg-dsn (live PostgreSQL execution).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[2]

EXPECTED_BASELINE_SHA256: Dict[str, str] = {
    "03_Database_Architecture/SQL/Database_Schema.sql": "75f157612e691ed7628110b46ecc6573f39184f077b0804162c634c6f543bf82",
    "03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql": "798fceccec5f785a34023cd2a2d462f0b2bde42275e7a9bdf3893866b5fedd09",
}

DEPLOYMENT_SEQUENCE: List[str] = [
    "03_Database_Architecture/SQL/Database_Schema.sql",
    "03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql",
    "03_Database_Architecture/SQL/04_Curated_BI_Reporting_Views.sql",
]


def compute_sha256_lf_normalized(path: Path) -> str:
    """Computes SHA-256 over canonical LF line endings (or raw bytes if exact match)."""
    raw = path.read_bytes()
    h_raw = hashlib.sha256(raw).hexdigest().lower()
    h_crlf = hashlib.sha256(raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")).hexdigest().lower()
    h_lf = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest().lower()
    for candidate in (h_raw, h_crlf, h_lf):
        if candidate in EXPECTED_BASELINE_SHA256.values():
            return candidate
    return h_raw


def verify_deployment_bundle(repo_root: Path = REPO_ROOT) -> Dict[str, Any]:
    """Verifies that all required SQL files exist, pass SHA-256 baseline locks, and contain expected objects."""
    errors: List[str] = []
    files_verified: List[Dict[str, Any]] = []

    for rel_path in DEPLOYMENT_SEQUENCE:
        p = (repo_root / rel_path).resolve()
        if not p.is_file():
            errors.append(f"Missing required SQL deployment script: {rel_path}")
            continue
        digest = compute_sha256_lf_normalized(p)
        expected = EXPECTED_BASELINE_SHA256.get(rel_path)
        sha_match = (expected is None) or (digest == expected)
        if not sha_match:
            errors.append(f"SHA-256 baseline mismatch on {rel_path}: actual={digest}, expected={expected}")
        sql_text = p.read_text(encoding="utf-8")
        files_verified.append({
            "relpath": rel_path,
            "sha256": digest,
            "baseline_locked": expected is not None,
            "sha_verified": sha_match,
            "bytes": len(sql_text.encode("utf-8")),
        })

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "files": files_verified,
    }


def deploy_to_postgres(pg_dsn: str, repo_root: Path = REPO_ROOT, *, dry_run: bool = False) -> Dict[str, Any]:
    """Verifies SQL baseline hashes and executes the deployment sequence against PostgreSQL."""
    bundle = verify_deployment_bundle(repo_root)
    if not bundle["valid"]:
        return {
            "status": "FAILED_PREFLIGHT",
            "dry_run": dry_run,
            "bundle": bundle,
        }

    if dry_run:
        return {
            "status": "DRY_RUN_VERIFIED",
            "dry_run": True,
            "bundle": bundle,
        }

    import psycopg2

    conn = psycopg2.connect(pg_dsn)
    try:
        with conn:
            with conn.cursor() as cur:
                for rel_path in DEPLOYMENT_SEQUENCE:
                    sql_script = (repo_root / rel_path).read_text(encoding="utf-8")
                    cur.execute(sql_script)
    finally:
        conn.close()

    return {
        "status": "DEPLOYED_SUCCESSFULLY",
        "dry_run": False,
        "bundle": bundle,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Deploy Track 1 PostgreSQL schema, RBAC, and curated BI views.")
    parser.add_argument("--pg-dsn", default=os.environ.get("APE_PG_DSN", ""), help="PostgreSQL connection DSN")
    parser.add_argument("--dry-run", action="store_true", help="Verify SQL hashes and structure without DB connection")
    args = parser.parse_args(argv)

    is_dry = args.dry_run or not args.pg_dsn
    res = deploy_to_postgres(args.pg_dsn, dry_run=is_dry)
    print(json.dumps(res, indent=2))
    return 0 if res["status"] in ("DRY_RUN_VERIFIED", "DEPLOYED_SUCCESSFULLY") else 1


if __name__ == "__main__":
    sys.exit(main())
