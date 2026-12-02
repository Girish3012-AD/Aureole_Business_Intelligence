"""Builds PostgreSQL DDL + SQLite test DB + data dictionary from canonical CSVs.
SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"""
import pandas as pd, pathlib, re, sqlite3, json
ROOT=pathlib.Path(__file__).resolve().parents[1]; CL=ROOT/"03_SYNTHETIC_DATA/01_canonical_clean"
FK={"entity_id":"entities","department_id":"departments","customer_id":"customers","supplier_id":"suppliers","product_id":"products","item_id":"items","sales_order_id":"sales_orders","equipment_id":"equipment_master","ticket_id":"service_tickets","work_order_id":"work_orders","campaign_id":"marketing_campaigns","asset_id":"it_assets","converted_customer_id":"customers",
    **{c:"employees" for c in ["sales_rep_id","engineer_id","supervisor_id","inspector_id","coordinator_id","buyer_id","raised_by","lead_id","assigned_to"]}}
AREA={"entities":"Corporate management","departments":"Corporate management","employees":"HR","customers":"Customer management","suppliers":"Procurement","products":"Sales","items":"Inventory","sales_orders":"Sales","sales_order_lines":"Sales","marketing_campaigns":"Marketing","marketing_leads":"Marketing","work_orders":"Manufacturing","qc_inspections":"Quality control","shipments":"Logistics","equipment_master":"Installation (PM01)","installations":"Installation","warranty_terms":"Warranty (PM04)","amc_register":"AMC (PM05)","service_tickets":"Service operations (PM06)","spare_part_consumption":"Spare parts","ar_invoices":"Finance and accounting","finance_cost_ledger":"Finance and accounting","purchase_orders":"Procurement","supplier_performance":"Supplier performance","inventory_balance":"Inventory","engineering_changes":"Engineering","rnd_projects":"Research and development","it_assets":"IT","it_incidents":"IT"}
def load():
    T={}
    for f in sorted(CL.glob("*.csv")): T[f.stem]=pd.read_csv(f)
    return T
def ctype(s):
    if s.dtype==bool or set(s.dropna().astype(str).unique())<={"True","False"}: return "BOOLEAN"
    if pd.api.types.is_integer_dtype(s): return "INTEGER"
    if pd.api.types.is_float_dtype(s): return "NUMERIC(14,2)"
    v=s.dropna().astype(str)
    if len(v) and v.str.match(r"^\d{4}-\d{2}-\d{2}$").all(): return "DATE"
    return "TEXT"
def deps(t,T,col_t):
    return {FK[c] for c in T[t].columns if c in FK and FK[c]!=t and c!=T[t].columns[0]}
def order(T):
    done=[];rem=set(T)
    while rem:
        for t in sorted(rem):
            if deps(t,T,None)<=set(done): done.append(t); rem.remove(t); break
        else: raise SystemExit("cyclic")
    return done
def main():
    T=load(); od=order(T); ddl=["-- SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA","-- PostgreSQL 15/16 schema (NOT executed in build environment: no PostgreSQL available)","CREATE SCHEMA IF NOT EXISTS aureole_synth;","SET search_path=aureole_synth;"]
    lite=[]; dd=[]; types={}
    for t in od:
        df=T[t]; pk=df.columns[0]; cols=[]; fks=[]
        for c in df.columns:
            ty=ctype(df[c]) if c!="_data_label" else "TEXT"; types[(t,c)]=ty
            nn=" NOT NULL" if (c==pk or df[c].notna().all()) else ""
            cols.append(f"  {c} {ty}{nn}")
            if c in FK and FK[c]!=t and c!=pk: fks.append(f"  FOREIGN KEY ({c}) REFERENCES {FK[c]}({T[FK[c]].columns[0]})")
            dd.append((t,AREA[t],c,ty,"PK" if c==pk else ("FK->"+FK[c] if c in FK else ""),"Y" if df[c].isna().any() else "N",int(df[c].nunique()),"SYNTHETIC label column" if c=="_data_label" else ""))
        body=",\n".join(cols+[f"  PRIMARY KEY ({pk})"]+fks)
        ddl.append(f"CREATE TABLE {t} (\n{body}\n);"); lite.append(f"CREATE TABLE {t} (\n{body.replace('NUMERIC(14,2)','REAL').replace('BOOLEAN','INTEGER').replace('DATE','TEXT')}\n);")
        for c in df.columns:
            if c in FK and c!=pk: ddl.append(f"CREATE INDEX idx_{t}_{c} ON {t}({c});")
    ddl+=["","-- Constraints","ALTER TABLE service_tickets ADD CONSTRAINT chk_priority CHECK (priority IN ('Low','Medium','High','Critical'));","ALTER TABLE warranty_terms ADD CONSTRAINT chk_warranty_dates CHECK (end_date>start_date);","ALTER TABLE amc_register ADD CONSTRAINT chk_amc_dates CHECK (end_date>start_date);","ALTER TABLE qc_inspections ADD CONSTRAINT chk_qc_result CHECK (result IN ('Pass','Fail'));"]
    (ROOT/"04_DATABASE/schema/01_schema_postgres.sql").write_text("\n".join(ddl)+"\n",encoding="utf-8")
    (ROOT/"04_DATABASE/schema/01_schema_sqlite_testdb.sql").write_text("\n".join(lite)+"\n",encoding="utf-8")
    pd.DataFrame(dd,columns=["table","business_area","column","pg_type","key","has_nulls","distinct_values","note"]).to_csv(ROOT/"04_DATABASE/data_dictionary/data_dictionary.csv",index=False)
    json.dump(od,open(ROOT/"04_DATABASE/schema/load_order.json","w"))
    print("tables:",len(od),"columns:",len(dd))
main()
