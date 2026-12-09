"""ETL: raw -> staging -> curated -> SQLite test DB (idempotent upsert). Quarantines unrecoverable rows, logs, reconciles.
SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA (Track 2 Isolated Sandbox)
Run: python 05_DATA_ENGINEERING/pipelines/etl_pipeline.py [--reset]"""
import datetime as dt
import json
import logging
import pathlib
import sqlite3
import sys
from collections import defaultdict
from contextlib import closing

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]
CL = ROOT / "03_SYNTHETIC_DATA/01_canonical_clean"
RAW = ROOT / "03_SYNTHETIC_DATA/02_raw_messy_exports"
WORK = ROOT / "05_DATA_ENGINEERING/_runtime"
WORK.mkdir(exist_ok=True)
DB = WORK / "aureole_synth.sqlite"
LABEL = "SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(WORK / "etl.log", encoding="utf-8"), logging.StreamHandler()],
)
log = logging.getLogger("etl")

BOOL_COLS = {"is_approved_for_expansion", "is_active", "is_spare_part", "is_covered_cost"}


def pdate(s):
    s = s.astype(str).str.strip()
    out = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
    for fmt in ("%d/%m/%Y", "%d-%b-%Y"):
        out = out.fillna(pd.to_datetime(s, format=fmt, errors="coerce"))
    bad = (out.isna()) & (s != "")
    if bad.any():
        raise ValueError(f"unparseable dates: {s[bad].head().tolist()}")
    return out.dt.strftime("%Y-%m-%d").where(out.notna(), "")


def base(df, pk, upper=()):
    df = df.copy()
    for c in df.columns:
        df[c] = df[c].astype(str).str.strip()
    for c in upper:
        df[c] = df[c].str.upper()
    n0 = len(df)
    df = df.drop_duplicates(subset=[pk]).reset_index(drop=True)
    return df, n0 - len(df)


def build_coverage_intervals(warranty_df, amc_df):
    """Build interval lists per equipment_id so 0, 1, or N AMC/warranty rows are handled safely."""
    w_map = defaultdict(list)
    for r in warranty_df.itertuples(index=False):
        if r.start_date and r.end_date:
            w_map[r.equipment_id].append((r.start_date, r.end_date))
    a_map = defaultdict(list)
    for r in amc_df.itertuples(index=False):
        if r.start_date and r.end_date:
            a_map[r.equipment_id].append((r.start_date, r.end_date))
    return w_map, a_map


def resolve_ticket_coverage(equipment_id, opened_on, w_map, a_map):
    if any(ws <= opened_on <= we for ws, we in w_map.get(equipment_id, ())):
        return "Warranty"
    if any(as_ <= opened_on <= ae for as_, ae in a_map.get(equipment_id, ())):
        return "AMC"
    return "Chargeable"


def run(raw_dir=RAW):
    stats = {}
    cur = {}

    # customers
    d, dup = base(pd.read_csv(raw_dir / "customers_raw.csv", dtype=str, keep_default_na=False), "customer_id")
    d["onboarded_on"] = pdate(d.onboarded_on)
    d["segment"] = d.segment.str.title()
    cur["customers"] = d
    stats["customers"] = {"raw": len(d) + dup, "dups_removed": dup}

    # suppliers
    d, dup = base(pd.read_csv(raw_dir / "suppliers_raw.csv", dtype=str, keep_default_na=False), "supplier_id")
    d["category"] = d.category.str.title()
    cur["suppliers"] = d
    stats["suppliers"] = {"raw": len(d) + dup, "dups_removed": dup}

    # equipment (PM01)
    e, dup = base(
        pd.read_csv(raw_dir / "PM01_equipment_master_raw.csv", dtype=str, keep_default_na=False),
        "equipment_id",
        ("serial_no",),
    )
    e["commissioning_date"] = pdate(e.commissioning_date)
    e["status"] = e.status.str.title()
    city = cur["customers"].set_index("customer_id").city
    miss = e.site_city == ""
    e.loc[miss, "site_city"] = e.loc[miss, "customer_id"].map(city)
    cur["equipment_master"] = e
    stats["equipment_master"] = {"raw": len(e) + dup, "dups_removed": dup, "recovered_site_city": int(miss.sum())}

    # warranty (PM04)
    w, dup = base(pd.read_csv(raw_dir / "PM04_warranty_terms_raw.csv", dtype=str, keep_default_na=False), "warranty_id")
    for c in ("start_date", "end_date"):
        w[c] = pdate(w[c])
    w["coverage"] = w.coverage.str.title()
    m = w.warranty_months == ""
    if m.any():
        w.loc[m, "warranty_months"] = (
            (pd.to_datetime(w.end_date[m]).dt.year - pd.to_datetime(w.start_date[m]).dt.year) * 12
            + (pd.to_datetime(w.end_date[m]).dt.month - pd.to_datetime(w.start_date[m]).dt.month)
        ).astype(str)
    cur["warranty_terms"] = w
    stats["warranty_terms"] = {"raw": len(w) + dup, "dups_removed": dup, "recovered_months": int(m.sum())}

    # amc (PM05) — supports 0, 1, or multiple AMC contracts per equipment_id
    a, dup = base(pd.read_csv(raw_dir / "PM05_amc_register_raw.csv", dtype=str, keep_default_na=False), "amc_id")
    for c in ("start_date", "end_date"):
        a[c] = pdate(a[c])
    a["amc_type"] = a.amc_type.str.title()
    a["annual_fee"] = a.annual_fee.str.replace("INR", "", regex=False).str.strip()
    m = a.term_months == ""
    if m.any():
        sd = pd.to_datetime(a.start_date[m])
        ed = pd.to_datetime(a.end_date[m]) + pd.Timedelta(days=1)
        a.loc[m, "term_months"] = ((ed.dt.year - sd.dt.year) * 12 + (ed.dt.month - sd.dt.month)).astype(str)
    cur["amc_register"] = a
    stats["amc_register"] = {"raw": len(a) + dup, "dups_removed": dup, "recovered_term": int(m.sum())}

    # tickets (PM06)
    t, dup = base(pd.read_csv(raw_dir / "PM06_service_tickets_raw.csv", dtype=str, keep_default_na=False), "ticket_id")
    for c in ("opened_on", "closed_on"):
        t[c] = pdate(t[c])
    t["priority"] = t.priority.str.title()
    bad = ~t.equipment_id.isin(cur["equipment_master"].equipment_id)
    q = t[bad].copy()
    t = t[~bad].copy()
    q.to_csv(WORK / "quarantine_PM06_invalid_equipment_ref.csv", index=False)

    # recover coverage_type safely across multi-contract warranty / AMC windows
    w_map, a_map = build_coverage_intervals(cur["warranty_terms"], cur["amc_register"])
    m = t.coverage_type == ""
    if m.any():
        t.loc[m, "coverage_type"] = t.loc[m].apply(
            lambda r: resolve_ticket_coverage(r.equipment_id, r.opened_on, w_map, a_map), axis=1
        )
    cur["service_tickets"] = t.reset_index(drop=True)
    stats["service_tickets"] = {
        "raw": len(t) + len(q) + dup,
        "dups_removed": dup,
        "quarantined_invalid_ref": len(q),
        "recovered_coverage": int(m.sum()),
    }

    stg_dir = ROOT / "03_SYNTHETIC_DATA/03_staging_cleaned"
    stg_dir.mkdir(parents=True, exist_ok=True)
    for k in list(cur):
        cur[k]["_data_label"] = LABEL
        cur[k].to_csv(stg_dir / f"{k}.csv", index=False)
    return cur, stats


def upsert_dataframe(con, table, df, pk, cols):
    """Idempotent UPSERT: inserts new rows and updates only rows whose non-PK values changed."""
    placeholders = ",".join("?" * len(cols))
    col_list = ",".join(cols)
    non_pk = [c for c in cols if c != pk]
    total_changes_before = con.total_changes
    before_rows = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

    if non_pk:
        set_clause = ", ".join(f"{c}=excluded.{c}" for c in non_pk)
        diff_cond = " OR ".join(f"{table}.{c} IS NOT excluded.{c}" for c in non_pk)
        sql = (
            f"INSERT INTO {table} ({col_list}) VALUES ({placeholders}) "
            f"ON CONFLICT({pk}) DO UPDATE SET {set_clause} WHERE {diff_cond}"
        )
    else:
        sql = f"INSERT OR IGNORE INTO {table} ({col_list}) VALUES ({placeholders})"

    con.executemany(sql, df.values.tolist())
    after_rows = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    inserted = after_rows - before_rows
    total_modified = con.total_changes - total_changes_before
    updated = max(0, total_modified - inserted)
    return inserted, updated


def load(cur, reset=False, db_path=DB):
    schema = (ROOT / "04_DATABASE/schema/01_schema_sqlite_testdb.sql").read_text(encoding="utf-8")
    if reset and db_path.exists():
        db_path.unlink()

    with closing(sqlite3.connect(db_path)) as con:
        con.execute("PRAGMA foreign_keys=ON")
        if not con.execute("SELECT count(*) FROM sqlite_master WHERE type='table'").fetchone()[0]:
            con.executescript(schema)

        with open(ROOT / "04_DATABASE/schema/load_order.json", encoding="utf-8") as fh:
            order = json.load(fh)

        ins, upd = {}, {}
        for t in order:
            df = cur[t].copy() if t in cur else pd.read_csv(CL / f"{t}.csv", dtype=str, keep_default_na=False)
            if t == "spare_part_consumption":
                ok = df.ticket_id.isin(cur["service_tickets"].ticket_id)
                orphan_df = df[~ok]
                orphan_df.to_csv(WORK / "quarantine_spare_part_consumption_orphan_ticket.csv", index=False)
                log.info("quarantined %d dependent spare_part_consumption rows", int((~ok).sum()))
                df = df[ok].copy()

            cols = list(pd.read_csv(CL / f"{t}.csv", nrows=0).columns)
            df = df[cols].copy()
            for bc in BOOL_COLS.intersection(cols):
                df[bc] = df[bc].replace({"True": 1, "False": 0, "true": 1, "false": 0})
            df = df.replace("", None).astype(object).where(lambda x: x.notna(), None)

            pk = cols[0]
            i_cnt, u_cnt = upsert_dataframe(con, t, df, pk, cols)
            ins[t] = i_cnt
            upd[t] = u_cnt

        con.commit()
        fk = con.execute("PRAGMA foreign_key_check").fetchall()
    return ins, upd, fk


def reconcile(cur):
    res = {}
    for t in ["customers", "suppliers", "equipment_master", "warranty_terms", "amc_register", "service_tickets"]:
        can = pd.read_csv(CL / f"{t}.csv", dtype=str, keep_default_na=False)
        c = cur[t]
        pk = can.columns[0]
        m = can.merge(c, on=pk, how="outer", suffixes=("_can", "_cur"), indicator=True)
        both = m[m._merge == "both"]
        diffs = 0
        for col in can.columns[1:]:
            if col == "_data_label":
                continue
            a = both[col + "_can"].astype(str).str.strip()
            b = both[col + "_cur"].astype(str).str.strip()
            try:
                eq = (pd.to_numeric(a, errors="coerce").round(2) == pd.to_numeric(b, errors="coerce").round(2)) | (a == b)
            except Exception:
                eq = a == b
            diffs += int((~eq).sum())
        res[t] = {
            "canonical": len(can),
            "curated": len(c),
            "missing_in_curated": int((m._merge == "left_only").sum()),
            "extra_in_curated": int((m._merge == "right_only").sum()),
            "cell_mismatches_vs_canonical": diffs,
        }
    return res


if __name__ == "__main__":
    log.info("ETL start (synthetic)")
    cur, stats = run()
    log.info("clean stats %s", stats)
    ins, upd, fk = load(cur, reset="--reset" in sys.argv)
    rec = reconcile(cur)
    log.info("rows inserted this run: %s", ins)
    log.info("rows updated this run: %s", upd)
    log.info("FK violations: %d", len(fk))
    log.info("reconciliation: %s", rec)
    payload = {
        "run_at": dt.datetime.now().isoformat(),
        "clean_stats": stats,
        "rows_inserted": ins,
        "rows_updated": upd,
        "fk_violations": len(fk),
        "reconciliation": rec,
        "label": LABEL,
    }
    with open(WORK / "last_run.json", "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1)
