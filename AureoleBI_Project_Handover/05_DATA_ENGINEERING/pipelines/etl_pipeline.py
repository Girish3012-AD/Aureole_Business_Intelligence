"""ETL: raw -> staging -> curated -> SQLite test DB (idempotent). Quarantines unrecoverable rows, logs, reconciles.
SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA
Run: python 05_DATA_ENGINEERING/pipelines/etl_pipeline.py [--reset]"""
import pandas as pd, numpy as np, sqlite3, pathlib, json, sys, logging, datetime as dt
ROOT=pathlib.Path(__file__).resolve().parents[2]; CL=ROOT/"03_SYNTHETIC_DATA/01_canonical_clean"; RAW=ROOT/"03_SYNTHETIC_DATA/02_raw_messy_exports"
WORK=ROOT/"05_DATA_ENGINEERING/_runtime"; WORK.mkdir(exist_ok=True); DB=WORK/"aureole_synth.sqlite"
logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s",handlers=[logging.FileHandler(WORK/"etl.log"),logging.StreamHandler()])
log=logging.getLogger("etl"); LABEL="SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"
def pdate(s):
    s=s.astype(str).str.strip(); out=pd.to_datetime(s,format="%Y-%m-%d",errors="coerce")
    for f in ("%d/%m/%Y","%d-%b-%Y"): out=out.fillna(pd.to_datetime(s,format=f,errors="coerce"))
    bad=(out.isna())&(s!="")
    if bad.any(): raise ValueError(f"unparseable dates: {s[bad].head().tolist()}")
    return out.dt.strftime("%Y-%m-%d").where(out.notna(),"")
def base(df,pk,upper=()):
    df=df.copy()
    for c in df.columns: df[c]=df[c].astype(str).str.strip()
    for c in upper: df[c]=df[c].str.upper()
    n0=len(df); df=df.drop_duplicates(subset=[pk]).reset_index(drop=True); return df,n0-len(df)
def run():
    stats={}; refs={t:pd.read_csv(CL/f"{t}.csv",dtype=str,keep_default_na=False) for t in ["customers","suppliers","products","employees","sales_orders"]}
    cur={}
    # customers
    d=pd.read_csv(RAW/"customers_raw.csv",dtype=str,keep_default_na=False); d,dup=base(d,"customer_id"); d["onboarded_on"]=pdate(d.onboarded_on); d["segment"]=d.segment.str.title(); d["credit_days"]=d.credit_days; cur["customers"]=d; stats["customers"]={"raw":len(d)+dup,"dups_removed":dup}
    d=pd.read_csv(RAW/"suppliers_raw.csv",dtype=str,keep_default_na=False); d,dup=base(d,"supplier_id"); d["category"]=d.category.str.title(); cur["suppliers"]=d; stats["suppliers"]={"raw":len(d)+dup,"dups_removed":dup}
    # equipment (PM01)
    e,dup=base(pd.read_csv(RAW/"PM01_equipment_master_raw.csv",dtype=str,keep_default_na=False),"equipment_id",("serial_no",)); e["commissioning_date"]=pdate(e.commissioning_date); e["status"]=e.status.str.title()
    city=cur["customers"].set_index("customer_id").city; miss=e.site_city==""; e.loc[miss,"site_city"]=e.loc[miss,"customer_id"].map(city); cur["equipment_master"]=e; stats["equipment_master"]={"raw":len(e)+dup,"dups_removed":dup,"recovered_site_city":int(miss.sum())}
    # warranty (PM04)
    w,dup=base(pd.read_csv(RAW/"PM04_warranty_terms_raw.csv",dtype=str,keep_default_na=False),"warranty_id"); 
    for c in("start_date","end_date"): w[c]=pdate(w[c])
    w["coverage"]=w.coverage.str.title(); m=w.warranty_months==""
    w.loc[m,"warranty_months"]=((pd.to_datetime(w.end_date[m]).dt.year-pd.to_datetime(w.start_date[m]).dt.year)*12+(pd.to_datetime(w.end_date[m]).dt.month-pd.to_datetime(w.start_date[m]).dt.month)).astype(str)
    cur["warranty_terms"]=w; stats["warranty_terms"]={"raw":len(w)+dup,"dups_removed":dup,"recovered_months":int(m.sum())}
    # amc (PM05)
    a,dup=base(pd.read_csv(RAW/"PM05_amc_register_raw.csv",dtype=str,keep_default_na=False),"amc_id")
    for c in("start_date","end_date"): a[c]=pdate(a[c])
    a["amc_type"]=a.amc_type.str.title().str.replace("-N","-N"); a["annual_fee"]=a.annual_fee.str.replace("INR","",regex=False).str.strip(); m=a.term_months==""
    sd,ed=pd.to_datetime(a.start_date[m]),pd.to_datetime(a.end_date[m]+"")+pd.Timedelta(days=1)
    a.loc[m,"term_months"]=((ed.dt.year-sd.dt.year)*12+(ed.dt.month-sd.dt.month)).astype(str); cur["amc_register"]=a; stats["amc_register"]={"raw":len(a)+dup,"dups_removed":dup,"recovered_term":int(m.sum())}
    # tickets (PM06)
    t,dup=base(pd.read_csv(RAW/"PM06_service_tickets_raw.csv",dtype=str,keep_default_na=False),"ticket_id")
    for c in("opened_on","closed_on"): t[c]=pdate(t[c])
    t["priority"]=t.priority.str.title(); bad=~t.equipment_id.isin(cur["equipment_master"].equipment_id)
    q=t[bad].copy(); t=t[~bad].copy(); q.to_csv(WORK/"quarantine_PM06_invalid_equipment_ref.csv",index=False)
    # recover coverage_type from warranty / AMC windows
    wend=cur["warranty_terms"].set_index("equipment_id").end_date; astart=cur["amc_register"].set_index("equipment_id")
    m=t.coverage_type==""
    def cov(r):
        d=r.opened_on
        if d<=wend.get(r.equipment_id,"0000"): return "Warranty"
        if r.equipment_id in astart.index and astart.loc[r.equipment_id,"start_date"]<=d<=astart.loc[r.equipment_id,"end_date"]: return "AMC"
        return "Chargeable"
    t.loc[m,"coverage_type"]=t[m].apply(cov,axis=1); cur["service_tickets"]=t.reset_index(drop=True); stats["service_tickets"]={"raw":len(t)+len(q)+dup,"dups_removed":dup,"quarantined_invalid_ref":len(q),"recovered_coverage":int(m.sum())}
    for k in list(cur): cur[k]["_data_label"]=LABEL
    return cur,stats
def load(cur,reset=False):
    schema=(ROOT/"04_DATABASE/schema/01_schema_sqlite_testdb.sql").read_text(encoding="utf-8")
    if reset and DB.exists(): DB.unlink()
    con=sqlite3.connect(DB); con.execute("PRAGMA foreign_keys=ON")
    if not con.execute("select count(*) from sqlite_master where type='table'").fetchone()[0]: con.executescript(schema)
    order=json.load(open(ROOT/"04_DATABASE/schema/load_order.json")); ins={}
    for t in order:
        df=cur[t] if t in cur else pd.read_csv(CL/f"{t}.csv",dtype=str,keep_default_na=False)
        if t=="spare_part_consumption":
            ok=df.ticket_id.isin(cur["service_tickets"].ticket_id); df[~ok].to_csv(WORK/"quarantine_spare_part_consumption_orphan_ticket.csv",index=False); log.info("quarantined %d dependent spare_part_consumption rows",int((~ok).sum())); df=df[ok]
        cols=list(pd.read_csv(CL/f"{t}.csv",nrows=0).columns); df=df[cols].replace("",None).astype(object).where(lambda x:x.notna(),None)
        df=df.replace({"True":1,"False":0}) if t=="entities" or "is_" in "".join(cols) else df
        before=con.execute(f"select count(*) from {t}").fetchone()[0]
        con.executemany(f"INSERT OR IGNORE INTO {t} ({','.join(cols)}) VALUES ({','.join('?'*len(cols))})",df.values.tolist())
        ins[t]=con.execute(f"select count(*) from {t}").fetchone()[0]-before
    con.commit(); fk=con.execute("PRAGMA foreign_key_check").fetchall(); con.close(); return ins,fk
def reconcile(cur):
    res={}
    for t in ["customers","suppliers","equipment_master","warranty_terms","amc_register","service_tickets"]:
        can=pd.read_csv(CL/f"{t}.csv",dtype=str,keep_default_na=False); c=cur[t]; pk=can.columns[0]
        m=can.merge(c,on=pk,how="outer",suffixes=("_can","_cur"),indicator=True)
        both=m[m._merge=="both"]; diffs=0
        for col in can.columns[1:]:
            if col=="_data_label": continue
            a=both[col+"_can"].astype(str).str.strip(); b=both[col+"_cur"].astype(str).str.strip()
            try: eq=(pd.to_numeric(a,errors="coerce").round(2)==pd.to_numeric(b,errors="coerce").round(2))|(a==b)
            except Exception: eq=a==b
            diffs+=int((~eq).sum())
        res[t]={"canonical":len(can),"curated":len(c),"missing_in_curated":int((m._merge=="left_only").sum()),"extra_in_curated":int((m._merge=="right_only").sum()),"cell_mismatches_vs_canonical":diffs}
    return res
if __name__=="__main__":
    log.info("ETL start (synthetic)"); cur,stats=run(); log.info("clean stats %s",stats)
    ins,fk=load(cur,reset="--reset" in sys.argv); rec=reconcile(cur)
    log.info("rows inserted this run: %s",{k:v for k,v in ins.items()}); log.info("FK violations: %d",len(fk)); log.info("reconciliation: %s",rec)
    json.dump({"run_at":dt.datetime.now().isoformat(),"clean_stats":stats,"rows_inserted":ins,"fk_violations":len(fk),"reconciliation":rec,"label":LABEL},open(WORK/"last_run.json","w"),indent=1)
