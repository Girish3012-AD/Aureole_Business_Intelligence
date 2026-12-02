"""Validates canonical datasets: PK uniqueness, FK validity, label, counts, business rules; and raw-vs-defect-log consistency.
SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"""
import pandas as pd, pathlib, json, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/"tools"))
ROOT=pathlib.Path(__file__).resolve().parents[2]; CL=ROOT/"03_SYNTHETIC_DATA/01_canonical_clean"; LABEL="SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"
import importlib.util; spec=importlib.util.spec_from_file_location("b",ROOT/"tools/build_sql_and_dictionary.py"); src=open(ROOT/"tools/build_sql_and_dictionary.py").read().replace("\nmain()\n","\n")
ns={"__file__":str(ROOT/"tools/build_sql_and_dictionary.py")}; exec(compile(src,"b","exec"),ns); FK=ns["FK"]; AREA=ns["AREA"]
T={f.stem:pd.read_csv(f,dtype=str,keep_default_na=False) for f in sorted(CL.glob("*.csv"))}; res=[]
for t,df in T.items():
    pk=df.columns[0]; fk_bad=0; fk_cols=0
    for c in df.columns:
        if c in FK and FK[c]!=t and c!=pk:
            fk_cols+=1; ref=set(T[FK[c]].iloc[:,0]); v=df[c][df[c]!=""]; fk_bad+=int((~v.isin(ref)).sum())
    nulls=int((df.drop(columns=["_data_label"])=="").sum().sum())
    res.append({"dataset":t,"area":AREA[t],"records":len(df),"columns":len(df.columns),"pk_unique":bool(df[pk].is_unique),"fk_columns":fk_cols,"fk_orphans":fk_bad,"label_ok":bool((df._data_label==LABEL).all()),"blank_cells":nulls})
R=pd.DataFrame(res)
# business rules
eq=T["equipment_master"]; tk=T["service_tickets"]; w=T["warranty_terms"]; checks={}
checks["24_service_engineers"]=int((T["employees"].role=="Service Engineer").sum())==24
checks["tickets_after_commissioning"]=bool((tk.merge(eq[["equipment_id","commissioning_date"]],on="equipment_id").eval("opened_on>=commissioning_date")).all())
checks["warranty_end_after_start"]=bool((w.end_date>w.start_date).all())
checks["amc_after_warranty"]=bool((T["amc_register"].merge(w[["equipment_id","end_date"]],on="equipment_id",suffixes=("","_w")).eval("start_date>end_date_w")).all())
checks["closed_tickets_have_close_date"]=bool(((tk.status=="Closed")==(tk.closed_on!="")).all())
checks["one_warranty_per_equipment"]=bool(w.equipment_id.is_unique)
checks["no_future_dates"]=bool((tk.opened_on<="2025-12-31").all() and (eq.commissioning_date<="2025-12-31").all())
# raw vs defect log
L=pd.read_csv(ROOT/"03_SYNTHETIC_DATA/04_defect_logs/injected_defects_log.csv",dtype=str,keep_default_na=False); raw_ok=True; detail={}
for rf,col in [("PM01_equipment_master","equipment_id"),("PM06_service_tickets","ticket_id"),("PM05_amc_register","amc_id"),("PM04_warranty_terms","warranty_id")]:
    raw=pd.read_csv(ROOT/f"03_SYNTHETIC_DATA/02_raw_messy_exports/{rf}_raw.csv",dtype=str,keep_default_na=False); l=L[L.raw_file==rf]
    dup_logged=int((l.defect_type=="duplicate_row").sum()); dup_actual=int(len(raw)-raw[col].nunique())
    miss_logged=int((l.defect_type=="missing_value").sum()); ok=dup_logged==dup_actual; raw_ok&=ok; detail[rf]={"dup_logged":dup_logged,"dup_actual":dup_actual,"missing_logged":miss_logged}
    # spot check: every logged (key,column,injected) occurs in raw
    sample=l[~l.defect_type.isin(["duplicate_row","missing_value"])]
    hit=0
    for r in sample.itertuples(): hit+= (raw.loc[raw[col]==r.record_key, r.column]==r.injected_value).any()
    detail[rf]["logged_value_matches"]=f"{hit}/{len(sample)}"; raw_ok&=(hit==len(sample))
checks["defect_log_matches_raw_exports"]=bool(raw_ok)
print(R.to_string(index=False)); print(checks); print(detail)
R.to_csv(ROOT/"05_DATA_ENGINEERING/validation/dataset_validation_results.csv",index=False)
json.dump({"business_rules":checks,"defect_log_vs_raw":detail},open(ROOT/"05_DATA_ENGINEERING/validation/validation_summary.json","w"),indent=1)
