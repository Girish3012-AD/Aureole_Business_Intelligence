"""Runs 06_ANALYTICS/sql/kpi_queries.sql against the test DB; writes kpi_results.json/csv with source-row traceability.
SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"""
import sqlite3, re, json, pathlib, pandas as pd
ROOT=pathlib.Path(__file__).resolve().parents[2]; DB=ROOT/"05_DATA_ENGINEERING/_runtime/aureole_synth.sqlite"
sql=(ROOT/"06_ANALYTICS/sql/kpi_queries.sql").read_text(encoding="utf-8"); con=sqlite3.connect(DB); out={}; rows=[]
for blk in re.split(r"-- name: ",sql)[1:]:
    head,q=blk.split("\n",1); name,req=[x.strip() for x in head.split("| Requirement:")]; df=pd.read_sql(q.strip().rstrip(";"),con); out[name]={"requirement":req,"sql":q.strip(),"result":df.to_dict("records"),"label":"SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"}
    for r in df.to_dict("records"): rows.append({"kpi":name,"requirement":req,**r})
json.dump(out,open(ROOT/"06_ANALYTICS/kpi/kpi_results.json","w"),indent=1,default=str); pd.DataFrame(rows).to_csv(ROOT/"06_ANALYTICS/kpi/kpi_results.csv",index=False)
for k,v in out.items(): print(k,v["result"][:3])
