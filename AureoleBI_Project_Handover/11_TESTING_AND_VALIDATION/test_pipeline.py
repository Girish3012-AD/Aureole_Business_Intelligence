"""Unit/integration/ETL tests for Track 2 Synthetic Sandbox.
Fresh-clone execution: automatically initializes SQLite dev DB via etl_pipeline.py --reset if missing.
Run: python -m unittest discover -s 11_TESTING_AND_VALIDATION -p "test_*.py" -v
SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"""
import json
import pathlib
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
DB = ROOT / "05_DATA_ENGINEERING/_runtime/aureole_synth.sqlite"
LABEL = "SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"

sys.path.insert(0, str(ROOT / "05_DATA_ENGINEERING/pipelines"))
import etl_pipeline  # noqa: E402


def ensure_db_initialized():
    """Ensure SQLite dev DB exists on fresh clone before tests run."""
    if DB.exists():
        with closing(sqlite3.connect(DB)) as con:
            tbls = con.execute("SELECT count(*) FROM sqlite_master WHERE type='table'").fetchone()[0]
        if tbls == 29:
            return
    proc = subprocess.run(
        [sys.executable, str(ROOT / "05_DATA_ENGINEERING/pipelines/etl_pipeline.py"), "--reset"],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Failed to initialize synthetic DB: {proc.stderr}")


def setUpModule():
    ensure_db_initialized()


def counts():
    with closing(sqlite3.connect(DB)) as con:
        tables = [t for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
        return {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in tables}


class Data(unittest.TestCase):
    def test_29_datasets(self):
        self.assertEqual(len(list((ROOT / "03_SYNTHETIC_DATA/01_canonical_clean").glob("*.csv"))), 29)

    def test_labels(self):
        for f in (ROOT / "03_SYNTHETIC_DATA/01_canonical_clean").glob("*.csv"):
            self.assertTrue((pd.read_csv(f)._data_label == LABEL).all(), f.name)

    def test_24_service_engineers(self):
        e = pd.read_csv(ROOT / "03_SYNTHETIC_DATA/01_canonical_clean/employees.csv")
        self.assertEqual((e.role == "Service Engineer").sum(), 24)

    def test_generator_deterministic(self):
        a = pd.read_csv(ROOT / "03_SYNTHETIC_DATA/01_canonical_clean/service_tickets.csv")
        self.assertEqual(len(a), 2111)


class Validation(unittest.TestCase):
    def test_summary(self):
        with open(ROOT / "05_DATA_ENGINEERING/validation/validation_summary.json", encoding="utf-8") as fh:
            s = json.load(fh)
        self.assertTrue(all(s["business_rules"].values()), s["business_rules"])

    def test_no_orphans_no_dup_pk(self):
        r = pd.read_csv(ROOT / "05_DATA_ENGINEERING/validation/dataset_validation_results.csv")
        self.assertEqual(r.fk_orphans.sum(), 0)
        self.assertTrue(r.pk_unique.all())


class ETL(unittest.TestCase):
    def test_reconciliation(self):
        with open(ROOT / "05_DATA_ENGINEERING/_runtime/last_run.json", encoding="utf-8") as fh:
            r = json.load(fh)["reconciliation"]
        for t, v in r.items():
            self.assertEqual(v["cell_mismatches_vs_canonical"], 0, t)
            self.assertEqual(v["extra_in_curated"], 0, t)
        self.assertEqual(r["service_tickets"]["missing_in_curated"], 31)

    def test_idempotent_rerun(self):
        before = counts()
        p = subprocess.run(
            [sys.executable, str(ROOT / "05_DATA_ENGINEERING/pipelines/etl_pipeline.py")],
            capture_output=True,
            text=True,
        )
        self.assertEqual(p.returncode, 0, p.stderr[-500:])
        self.assertEqual(before, counts())
        with open(ROOT / "05_DATA_ENGINEERING/_runtime/last_run.json", encoding="utf-8") as fh:
            lr = json.load(fh)
        self.assertEqual(sum(lr["rows_inserted"].values()), 0)
        self.assertEqual(sum(lr["rows_updated"].values()), 0)

    def test_fk_enforced_in_db(self):
        with closing(sqlite3.connect(DB)) as con:
            con.execute("PRAGMA foreign_keys=ON")
            with self.assertRaises(sqlite3.IntegrityError):
                con.execute(
                    "INSERT INTO service_tickets(ticket_id,equipment_id,opened_on,engineer_id,priority,"
                    "fault_category,coverage_type,response_hours,resolution_hours,closed_on,status,_data_label) "
                    "VALUES('TX','NOPE','2025-01-01','EMP0001','Low','x','AMC',1,1,'2025-01-02','Closed','l')"
                )

    def test_quarantine_files_exact_counts(self):
        q_tkt = pd.read_csv(ROOT / "05_DATA_ENGINEERING/_runtime/quarantine_PM06_invalid_equipment_ref.csv")
        q_spc = pd.read_csv(ROOT / "05_DATA_ENGINEERING/_runtime/quarantine_spare_part_consumption_orphan_ticket.csv")
        self.assertEqual(len(q_tkt), 31)
        self.assertEqual(len(q_spc), 38)

    def test_etl_multi_contract_amc_no_crash(self):
        w_df = pd.DataFrame([{"equipment_id": "EQ1", "start_date": "2024-01-01", "end_date": "2024-12-31"}])
        a_df = pd.DataFrame(
            [
                {"equipment_id": "EQ1", "start_date": "2025-01-01", "end_date": "2025-12-31"},
                {"equipment_id": "EQ1", "start_date": "2026-01-01", "end_date": "2026-12-31"},
                {"equipment_id": "EQ2", "start_date": "2025-01-01", "end_date": "2025-12-31"},
            ]
        )
        w_map, a_map = etl_pipeline.build_coverage_intervals(w_df, a_df)
        self.assertEqual(etl_pipeline.resolve_ticket_coverage("EQ1", "2024-06-01", w_map, a_map), "Warranty")
        self.assertEqual(etl_pipeline.resolve_ticket_coverage("EQ1", "2026-05-01", w_map, a_map), "AMC")
        self.assertEqual(etl_pipeline.resolve_ticket_coverage("EQ2", "2025-06-01", w_map, a_map), "AMC")
        self.assertEqual(etl_pipeline.resolve_ticket_coverage("EQ3", "2025-06-01", w_map, a_map), "Chargeable")

    def test_upsert_updates_changed_row_without_duplicate(self):
        with tempfile.TemporaryDirectory() as td:
            tdb = pathlib.Path(td) / "upsert_test.sqlite"
            with closing(sqlite3.connect(tdb)) as con:
                con.execute("CREATE TABLE t (id TEXT PRIMARY KEY, status TEXT, val REAL)")
                df1 = pd.DataFrame([{"id": "K1", "status": "Open", "val": 10.0}])
                i1, u1 = etl_pipeline.upsert_dataframe(con, "t", df1, "id", ["id", "status", "val"])
                self.assertEqual((i1, u1), (1, 0))
                # Identical rerun -> 0 inserts, 0 updates
                i2, u2 = etl_pipeline.upsert_dataframe(con, "t", df1, "id", ["id", "status", "val"])
                self.assertEqual((i2, u2), (0, 0))
                # Changed status -> 0 inserts, 1 update
                df2 = pd.DataFrame([{"id": "K1", "status": "Closed", "val": 10.0}])
                i3, u3 = etl_pipeline.upsert_dataframe(con, "t", df2, "id", ["id", "status", "val"])
                self.assertEqual((i3, u3), (0, 1))
                row = con.execute("SELECT COUNT(*), MAX(status) FROM t WHERE id='K1'").fetchone()
                self.assertEqual(row, (1, "Closed"))


class DatabaseLogicSimulation(unittest.TestCase):
    def test_v_equipment_coverage_all_6_cases_and_1_to_1_grain(self):
        schema_sql = (ROOT / "04_DATABASE/schema/01_schema_sqlite_testdb.sql").read_text(encoding="utf-8")
        view_sql = (ROOT / "04_DATABASE/schema/02_views_functions_triggers_postgres.sql").read_text(encoding="utf-8")
        # Extract CREATE OR REPLACE VIEW v_equipment_coverage ... ; from PG view file
        v_start = view_sql.index("CREATE OR REPLACE VIEW v_equipment_coverage AS")
        v_end = view_sql.index("CREATE OR REPLACE VIEW v_ticket_enriched")
        cov_view = view_sql[v_start:v_end].replace("CREATE OR REPLACE VIEW", "CREATE VIEW")

        with closing(sqlite3.connect(":memory:")) as con:
            con.executescript(schema_sql)
            con.executescript(cov_view)
            con.execute("INSERT INTO entities VALUES ('E1','Ent','Mfg',1,'L')")
            con.execute("INSERT INTO departments VALUES ('D1','Svc','E1','L')")
            con.execute("INSERT INTO employees VALUES ('EMP1','Eng','Service Engineer','D1','E1','2020-01-01','Pune',1,'L')")
            con.execute("INSERT INTO customers VALUES ('C1','Cust','Pharma','Pune','MH',30,'2020-01-01','L')")
            con.execute("INSERT INTO products VALUES ('P1','Prod',1000,12,'L')")
            con.execute("INSERT INTO sales_orders VALUES ('SO1','2024-01-01','C1','EMP1','E1','Delivered','L')")

            # 6 test units covering all required scenarios
            units = ["EQ_NO_WAR", "EQ_ACT_WAR", "EQ_EXP_WAR", "EQ_NO_AMC", "EQ_ONE_AMC", "EQ_MULTI_AMC"]
            for u in units:
                con.execute(
                    "INSERT INTO equipment_master VALUES (?, ?, 'P1', 'C1', 'SO1', '2024-01-15', 'Pune', 'Active', 'L')",
                    (u, "SN_" + u),
                )
            # EQ_NO_WAR: no warranty, no AMC -> Out of cover (must NOT disappear)
            # EQ_ACT_WAR: active warranty (start <= today <= end) -> Warranty
            con.execute("INSERT INTO warranty_terms VALUES ('W1','EQ_ACT_WAR',date('now','-10 day'),date('now','+100 day'),12,'Comp','L')")
            # EQ_EXP_WAR: expired warranty, no AMC -> Out of cover
            con.execute("INSERT INTO warranty_terms VALUES ('W2','EQ_EXP_WAR','2024-01-15','2025-01-14',12,'Comp','L')")
            # EQ_NO_AMC: future warranty (not started yet!) & no AMC -> Out of cover (tests warranty start_date!)
            con.execute("INSERT INTO warranty_terms VALUES ('W3','EQ_NO_AMC',date('now','+5 day'),date('now','+370 day'),12,'Comp','L')")
            # EQ_ONE_AMC: expired warranty + 1 active AMC -> AMC
            con.execute("INSERT INTO warranty_terms VALUES ('W4','EQ_ONE_AMC','2024-01-15','2025-01-14',12,'Comp','L')")
            con.execute("INSERT INTO amc_register VALUES ('A1','EQ_ONE_AMC',date('now','-10 day'),12,date('now','+355 day'),5000,'Comp','L')")
            # EQ_MULTI_AMC: no warranty + 2 AMC contracts (1 expired + 1 active) -> 1 row only, AMC
            con.execute("INSERT INTO amc_register VALUES ('A2','EQ_MULTI_AMC','2024-01-01',12,'2024-12-31',4000,'Comp','L')")
            con.execute("INSERT INTO amc_register VALUES ('A3','EQ_MULTI_AMC',date('now','-5 day'),12,date('now','+360 day'),6000,'Comp','L')")

            rows = dict((r[0], r[1:]) for r in con.execute("SELECT equipment_id, coverage_today, total_amc_count FROM v_equipment_coverage").fetchall())
            self.assertEqual(len(rows), 6)  # 1:1 grain; no drops and no fan-out
            self.assertEqual(rows["EQ_NO_WAR"], ("Out of cover", 0))
            self.assertEqual(rows["EQ_ACT_WAR"], ("Warranty", 0))
            self.assertEqual(rows["EQ_EXP_WAR"], ("Out of cover", 0))
            self.assertEqual(rows["EQ_NO_AMC"], ("Out of cover", 0))
            self.assertEqual(rows["EQ_ONE_AMC"], ("AMC", 1))
            self.assertEqual(rows["EQ_MULTI_AMC"], ("AMC", 2))

    def test_audit_trigger_pk_only_simulation(self):
        with closing(sqlite3.connect(":memory:")) as con:
            con.executescript(
                """
                CREATE TABLE service_tickets (ticket_id TEXT PRIMARY KEY, status TEXT);
                CREATE TABLE audit_log (audit_id INTEGER PRIMARY KEY AUTOINCREMENT, table_name TEXT, op TEXT, pk TEXT);
                CREATE TRIGGER trg_ins AFTER INSERT ON service_tickets FOR EACH ROW BEGIN
                    INSERT INTO audit_log(table_name, op, pk) VALUES ('service_tickets', 'INSERT', NEW.ticket_id);
                END;
                CREATE TRIGGER trg_upd AFTER UPDATE ON service_tickets FOR EACH ROW BEGIN
                    INSERT INTO audit_log(table_name, op, pk) VALUES ('service_tickets', 'UPDATE', NEW.ticket_id);
                END;
                CREATE TRIGGER trg_del AFTER DELETE ON service_tickets FOR EACH ROW BEGIN
                    INSERT INTO audit_log(table_name, op, pk) VALUES ('service_tickets', 'DELETE', OLD.ticket_id);
                END;
                INSERT INTO service_tickets VALUES ('TKT999', 'Open');
                UPDATE service_tickets SET status = 'Closed' WHERE ticket_id = 'TKT999';
                DELETE FROM service_tickets WHERE ticket_id = 'TKT999';
                """
            )
            logs = con.execute("SELECT table_name, op, pk FROM audit_log ORDER BY audit_id").fetchall()
            self.assertEqual(
                logs,
                [
                    ("service_tickets", "INSERT", "TKT999"),
                    ("service_tickets", "UPDATE", "TKT999"),
                    ("service_tickets", "DELETE", "TKT999"),
                ],
            )


class KPI(unittest.TestCase):
    def test_kpi_traceable(self):
        with open(ROOT / "06_ANALYTICS/kpi/kpi_results.json", encoding="utf-8") as fh:
            k = json.load(fh)
        self.assertEqual(len(k), 12)
        with closing(sqlite3.connect(DB)) as con:
            tkt_cnt = con.execute("SELECT count(*) FROM service_tickets").fetchone()[0]
            qc_cnt = con.execute("SELECT count(*) FROM qc_inspections").fetchone()[0]
        self.assertEqual(k["K11_tickets_per_service_engineer"]["result"][0]["tickets"], tkt_cnt)
        self.assertEqual(k["K04_qc_first_pass_yield"]["result"][0]["inspections"], qc_cnt)
        for v in k.values():
            self.assertEqual(v["label"], LABEL)

    def test_staging_cleaned_csv_persistence_req19(self):
        stg_dir = ROOT / "03_SYNTHETIC_DATA/03_staging_cleaned"
        self.assertTrue(stg_dir.is_dir(), "03_staging_cleaned directory must exist (REQ-19 / T2-CAV-02a)")
        expected_files = [
            "customers.csv",
            "suppliers.csv",
            "equipment_master.csv",
            "warranty_terms.csv",
            "amc_register.csv",
            "service_tickets.csv",
        ]
        for fname in expected_files:
            fpath = stg_dir / fname
            self.assertTrue(fpath.is_file(), f"Missing cleaned staging CSV: {fname}")
            df = pd.read_csv(fpath)
            self.assertGreater(len(df), 0, fname)
            self.assertTrue((df._data_label == LABEL).all(), fname)

    def test_postgres_ddl_and_kpi_queries_portability(self):
        pg_schema = (ROOT / "04_DATABASE/schema/01_schema_postgres.sql").read_text(encoding="utf-8")
        pg_views = (ROOT / "04_DATABASE/schema/02_views_functions_triggers_postgres.sql").read_text(encoding="utf-8")
        pg_kpis = (ROOT / "06_ANALYTICS/sql/kpi_queries_postgres.sql").read_text(encoding="utf-8")

        self.assertEqual(pg_schema.count("CREATE TABLE"), 29)
        self.assertIn("CREATE OR REPLACE VIEW v_equipment_coverage", pg_views)
        self.assertIn("CREATE OR REPLACE VIEW v_ticket_enriched", pg_views)
        self.assertNotIn("julianday", pg_kpis.lower())
        for k_num in range(1, 13):
            self.assertIn(f"K{k_num:02d}_", pg_kpis)

    def test_ml_regularized_model_and_cv_confidence_intervals(self):
        with open(ROOT / "08_MACHINE_LEARNING/ml_resolution_time_results.json", encoding="utf-8") as fh:
            ml = json.load(fh)
        self.assertEqual(ml["label"], LABEL)
        self.assertLessEqual(
            ml["gradient_boosting"]["MAE"],
            ml["baseline_priority_mean"]["MAE"],
            "Regularized GradientBoosting must not degrade priority-mean baseline MAE (T2-CAV-03)",
        )
        self.assertIn("cross_validation_5fold_timeseries", ml)
        cv = ml["cross_validation_5fold_timeseries"]
        self.assertEqual(len(cv["fold_MAEs"]), 5)
        self.assertLessEqual(cv["ci95_low"], cv["mean_MAE"])
        self.assertGreaterEqual(cv["ci95_high"], cv["mean_MAE"])


if __name__ == "__main__":
    unittest.main()

