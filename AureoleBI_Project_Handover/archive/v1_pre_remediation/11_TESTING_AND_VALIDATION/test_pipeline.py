"""Unit/integration/ETL tests. Run: python -m unittest 11_TESTING_AND_VALIDATION/test_pipeline.py -v
SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"""
import unittest, sqlite3, pathlib, json, subprocess, sys, pandas as pd
ROOT=pathlib.Path(__file__).resolve().parents[1]; DB=ROOT/"05_DATA_ENGINEERING/_runtime/aureole_synth.sqlite"; LABEL="SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"
def counts(): 
    c=sqlite3.connect(DB); r={t:c.execute(f"select count(*) from {t}").fetchone()[0] for (t,) in c.execute("select name from sqlite_master where type='table'").fetchall()}; c.close(); return r
class Data(unittest.TestCase):
    def test_29_datasets(self): self.assertEqual(len(list((ROOT/"03_SYNTHETIC_DATA/01_canonical_clean").glob("*.csv"))),29)
    def test_labels(self):
        for f in (ROOT/"03_SYNTHETIC_DATA/01_canonical_clean").glob("*.csv"): self.assertTrue((pd.read_csv(f)._data_label==LABEL).all(),f.name)
    def test_24_service_engineers(self):
        e=pd.read_csv(ROOT/"03_SYNTHETIC_DATA/01_canonical_clean/employees.csv"); self.assertEqual((e.role=="Service Engineer").sum(),24)
    def test_generator_deterministic(self):
        a=pd.read_csv(ROOT/"03_SYNTHETIC_DATA/01_canonical_clean/service_tickets.csv"); self.assertEqual(len(a),2111)
class Validation(unittest.TestCase):
    def test_summary(self):
        s=json.load(open(ROOT/"05_DATA_ENGINEERING/validation/validation_summary.json")); self.assertTrue(all(s["business_rules"].values()),s["business_rules"])
    def test_no_orphans_no_dup_pk(self):
        r=pd.read_csv(ROOT/"05_DATA_ENGINEERING/validation/dataset_validation_results.csv"); self.assertEqual(r.fk_orphans.sum(),0); self.assertTrue(r.pk_unique.all())
class ETL(unittest.TestCase):
    def test_reconciliation(self):
        r=json.load(open(ROOT/"05_DATA_ENGINEERING/_runtime/last_run.json"))["reconciliation"]
        for t,v in r.items(): self.assertEqual(v["cell_mismatches_vs_canonical"],0,t); self.assertEqual(v["extra_in_curated"],0,t)
        self.assertEqual(r["service_tickets"]["missing_in_curated"],31)
    def test_idempotent_rerun(self):
        before=counts(); p=subprocess.run([sys.executable,str(ROOT/"05_DATA_ENGINEERING/pipelines/etl_pipeline.py")],capture_output=True,text=True); self.assertEqual(p.returncode,0,p.stderr[-500:]); self.assertEqual(before,counts())
    def test_fk_enforced_in_db(self):
        c=sqlite3.connect(DB); c.execute("PRAGMA foreign_keys=ON")
        with self.assertRaises(sqlite3.IntegrityError): c.execute("insert into service_tickets(ticket_id,equipment_id,opened_on,engineer_id,priority,fault_category,coverage_type,response_hours,resolution_hours,closed_on,status,_data_label) values('TX','NOPE','2025-01-01','EMP0001','Low','x','AMC',1,1,'2025-01-02','Closed','l')")
        c.close()
    def test_quarantine_files(self): self.assertEqual(len(pd.read_csv(ROOT/"05_DATA_ENGINEERING/_runtime/quarantine_PM06_invalid_equipment_ref.csv")),31)
class KPI(unittest.TestCase):
    def test_kpi_traceable(self):
        k=json.load(open(ROOT/"06_ANALYTICS/kpi/kpi_results.json")); self.assertEqual(len(k),12)
        c=sqlite3.connect(DB); self.assertEqual(k["K11_tickets_per_service_engineer"]["result"][0]["tickets"],c.execute("select count(*) from service_tickets").fetchone()[0])
        self.assertEqual(k["K04_qc_first_pass_yield"]["result"][0]["inspections"],c.execute("select count(*) from qc_inspections").fetchone()[0])
        for v in k.values(): self.assertEqual(v["label"],LABEL)
if __name__=="__main__": unittest.main()
