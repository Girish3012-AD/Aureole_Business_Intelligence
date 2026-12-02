"""Creates deliberately messy raw exports + injected_defects_log.csv (every defect logged as actually injected).
SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"""
import pandas as pd, numpy as np, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]; CL=ROOT/"03_SYNTHETIC_DATA/01_canonical_clean"; RAW=ROOT/"03_SYNTHETIC_DATA/02_raw_messy_exports"
rng=np.random.default_rng(7); LOG=[]
SRC={"PM01_equipment_master":"equipment_master","PM04_warranty_terms":"warranty_terms","PM05_amc_register":"amc_register","PM06_service_tickets":"service_tickets","customers":"customers","suppliers":"suppliers"}
def log(f,key,col,typ,orig,new): LOG.append((f"DEF{len(LOG)+1:05d}",f,key,col,typ,"" if orig is None else orig,"" if new is None else new))
def inject(name,df,pk,date_cols,ws_cols,case_cols,miss_cols,ref_col=None,fmt_col=None):
    df=df.astype(object).where(df.notna(),"").astype(str); n=len(df); idx=lambda frac:rng.choice(n,int(n*frac),replace=False); touched=set()
    for c in date_cols:
        for i in idx(.06):
            v=df.at[i,c]
            if not v or (i,c) in touched: continue
            touched.add((i,c))
            t=pd.Timestamp(v); new=t.strftime("%d/%m/%Y") if rng.random()<.5 else t.strftime("%d-%b-%Y"); log(name,df.at[i,pk],c,"inconsistent_date_format",v,new); df.at[i,c]=new
    for c in ws_cols:
        for i in idx(.05):
            if (i,c) in touched: continue
            touched.add((i,c)); v=df.at[i,c]; new=" "+v+"  "; log(name,df.at[i,pk],c,"whitespace",v,new); df.at[i,c]=new
    for c in case_cols:
        for i in idx(.05):
            if (i,c) in touched: continue
            touched.add((i,c)); v=df.at[i,c]; new=v.upper() if rng.random()<.5 else v.lower(); 
            if new!=v: log(name,df.at[i,pk],c,"inconsistent_naming_case",v,new); df.at[i,c]=new
    for c in miss_cols:
        for i in idx(.03):
            if (i,c) in touched: continue
            touched.add((i,c)); v=df.at[i,c]; log(name,df.at[i,pk],c,"missing_value",v,""); df.at[i,c]=""
    if fmt_col:
        for i in idx(.04):
            if (i,fmt_col) in touched: continue
            touched.add((i,fmt_col)); v=df.at[i,fmt_col]; new="INR "+v; log(name,df.at[i,pk],fmt_col,"incorrect_format_currency_prefix",v,new); df.at[i,fmt_col]=new
    if ref_col:
        for i in idx(.015):
            if (i,ref_col) in touched: continue
            touched.add((i,ref_col)); v=df.at[i,ref_col]; new=f"EQP9{rng.integers(1000,9999)}"; log(name,df.at[i,pk],ref_col,"invalid_reference",v,new); df.at[i,ref_col]=new
    d=df.iloc[idx(.02)]
    for _,r in d.iterrows(): log(name,r[pk],"*","duplicate_row",r[pk],r[pk])
    df=pd.concat([df,d]).sample(frac=1,random_state=3).reset_index(drop=True)
    return df
CFG={"PM01_equipment_master":dict(pk="equipment_id",date_cols=["commissioning_date"],ws_cols=["serial_no"],case_cols=["status"],miss_cols=["site_city"]),
"PM04_warranty_terms":dict(pk="warranty_id",date_cols=["start_date","end_date"],ws_cols=["coverage"],case_cols=["coverage"],miss_cols=["warranty_months"]),
"PM05_amc_register":dict(pk="amc_id",date_cols=["start_date","end_date"],ws_cols=["amc_type"],case_cols=["amc_type"],miss_cols=["term_months"],fmt_col="annual_fee"),
"PM06_service_tickets":dict(pk="ticket_id",date_cols=["opened_on","closed_on"],ws_cols=["fault_category"],case_cols=["priority"],miss_cols=["coverage_type"],ref_col="equipment_id"),
"customers":dict(pk="customer_id",date_cols=["onboarded_on"],ws_cols=["customer_name","city"],case_cols=["segment"],miss_cols=[]),
"suppliers":dict(pk="supplier_id",date_cols=[],ws_cols=["supplier_name"],case_cols=["category"],miss_cols=[])}
for raw,src in SRC.items():
    df=pd.read_csv(CL/f"{src}.csv",dtype=str,keep_default_na=False)
    out=inject(raw,df,**CFG[raw]); out.to_csv(RAW/f"{raw}_raw.csv",index=False,encoding="utf-8"); print(raw,len(df),"->",len(out))
L=pd.DataFrame(LOG,columns=["defect_id","raw_file","record_key","column","defect_type","original_value","injected_value"])
L.to_csv(ROOT/"03_SYNTHETIC_DATA/04_defect_logs/injected_defects_log.csv",index=False); print(L.groupby("defect_type").size())
