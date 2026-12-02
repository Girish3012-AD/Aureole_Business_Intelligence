"""ML experiment 1: predict service-ticket resolution_hours. Time-based split; baselines vs GradientBoosting.
SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA. Results do NOT indicate real-world predictive performance."""
import pandas as pd, numpy as np, sqlite3, json, pathlib
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score
ROOT=pathlib.Path(__file__).resolve().parents[1]; con=sqlite3.connect(ROOT/"05_DATA_ENGINEERING/_runtime/aureole_synth.sqlite")
df=pd.read_sql("""select t.ticket_id,t.opened_on,t.priority,t.fault_category,t.coverage_type,t.resolution_hours,e.product_id,e.commissioning_date,e.site_city
 from service_tickets t join equipment_master e using(equipment_id) where t.status='Closed'""",con)
df["age_days"]=(pd.to_datetime(df.opened_on)-pd.to_datetime(df.commissioning_date)).dt.days; df["month"]=pd.to_datetime(df.opened_on).dt.month
df=df.sort_values("opened_on"); cut=int(len(df)*.8); tr,te=df.iloc[:cut],df.iloc[cut:]
y=lambda d:d.resolution_hours
feats=["priority","fault_category","coverage_type","product_id","site_city","age_days","month"]
X=lambda d:pd.get_dummies(d[feats],columns=["priority","fault_category","coverage_type","product_id","site_city"]).astype(float)
Xtr=X(tr);Xte=X(te).reindex(columns=Xtr.columns,fill_value=0)
b_global=np.full(len(te),y(tr).mean()); pm=tr.groupby("priority").resolution_hours.mean(); b_pri=te.priority.map(pm).values
m=GradientBoostingRegressor(random_state=0,n_estimators=150,max_depth=3).fit(Xtr,y(tr)); p=m.predict(Xte)
res={"label":"SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA","target":"resolution_hours (closed tickets)","train_rows":len(tr),"test_rows":len(te),"split":"time-ordered 80/20",
 "baseline_global_mean":{"MAE":round(mean_absolute_error(y(te),b_global),2)},"baseline_priority_mean":{"MAE":round(mean_absolute_error(y(te),b_pri),2),"R2":round(r2_score(y(te),b_pri),3)},
 "gradient_boosting":{"MAE":round(mean_absolute_error(y(te),p),2),"R2":round(r2_score(y(te),p),3)}}
res["decision"]="Model does not materially beat the priority-mean baseline; no further development justified on synthetic data. Re-assess with real ticket history (parts, symptoms, engineer skill, site)." if res["gradient_boosting"]["MAE"]>res["baseline_priority_mean"]["MAE"]*0.95 else "Model beats baseline on synthetic data; re-validate on real data before any use."
res["limitations"]=["Resolution hours were generated from priority only, so signal beyond priority is absent by construction.","Single time split; no confidence intervals.","Not evidence of real predictive performance."]
json.dump(res,open(ROOT/"08_MACHINE_LEARNING/ml_resolution_time_results.json","w"),indent=1); print(json.dumps(res,indent=1))
