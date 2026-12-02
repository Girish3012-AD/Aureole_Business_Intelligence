"""Seeded generator for the linked synthetic dataset (20 business areas).
SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA
Run: python tools/generate_synthetic_data.py   (writes 03_SYNTHETIC_DATA/01_canonical_clean/*.csv)
"""
import numpy as np, pandas as pd, pathlib, datetime as dt
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT/"03_SYNTHETIC_DATA/01_canonical_clean"; OUT.mkdir(parents=True, exist_ok=True)
LABEL = "SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"
AS_OF = pd.Timestamp("2025-12-31"); START = pd.Timestamp("2023-01-01")
rng = np.random.default_rng(42)
pick = lambda seq, n=None, p=None: rng.choice(seq, size=n, p=p)
def rdate(a, b, n): return a + pd.to_timedelta(rng.integers(0, max((b-a).days,1)+1, n), unit="D")
D = {}
def save(name, df):
    df = df.copy(); df["_data_label"] = LABEL; D[name] = df
    df.to_csv(OUT/f"{name}.csv", index=False, date_format="%Y-%m-%d", encoding="utf-8")

CITIES = [("Pune","Maharashtra"),("Mumbai","Maharashtra"),("Nashik","Maharashtra"),("Ahmedabad","Gujarat"),("Bengaluru","Karnataka"),("Chennai","Tamil Nadu"),("Hyderabad","Telangana"),("Delhi","Delhi"),("Kolkata","West Bengal"),("Jaipur","Rajasthan")]
# D01 corporate
save("entities", pd.DataFrame({"entity_id":["ENT01","ENT02","ENT03"],"entity_name":["Synthetic Aureole Manufacturing Ltd","Synthetic Aureole Service Pvt Ltd","Synthetic Aureole Exports Ltd"],"entity_type":["Manufacturing","Service","Export"],"is_approved_for_expansion":[True,True,False]}))
dept_names = ["Corporate Management","Finance","Sales","Marketing","Procurement","Stores","Manufacturing","Quality","Engineering","R&D","Logistics","Installation","Service","HR","IT"]
save("departments", pd.DataFrame({"department_id":[f"DEP{i+1:02d}" for i in range(len(dept_names))],"department_name":dept_names,"entity_id":"ENT01"}))
dep = dict(zip(dept_names, D["departments"].department_id))
# D18 HR  (24 service engineers - fixes earlier 13 vs 24 defect)
rows=[]; eid=1
def emp(role, d, n):
    global eid
    for _ in range(n):
        rows.append((f"EMP{eid:04d}", f"Employee {eid:04d}", role, dep[d], "ENT02" if d in("Service","Installation") else "ENT01",
                     str((START-pd.Timedelta(days=int(rng.integers(100,3500)))).date()), pick(["Pune","Mumbai","Nashik","Ahmedabad","Bengaluru"]), True)); eid+=1
for role,d,n in [("Service Engineer","Service",24),("Installation Engineer","Installation",10),("Sales Executive","Sales",12),("Procurement Officer","Procurement",6),("Production Supervisor","Manufacturing",14),("QC Inspector","Quality",8),("Design Engineer","Engineering",10),("R&D Scientist","R&D",6),("Accountant","Finance",8),("Logistics Coordinator","Logistics",6),("Marketing Executive","Marketing",5),("HR Executive","HR",4),("IT Engineer","IT",5),("Stores Keeper","Stores",5),("Manager","Corporate Management",6)]: emp(role,d,n)
save("employees", pd.DataFrame(rows, columns=["employee_id","employee_name","role","department_id","entity_id","hire_date","base_city","is_active"]))
emps=D["employees"]; svc_eng=emps[emps.role=="Service Engineer"].employee_id.tolist(); assert len(svc_eng)==24
# reference: customers, suppliers, products, items
n=150; cs=[CITIES[i] for i in rng.integers(0,len(CITIES),n)]
save("customers", pd.DataFrame({"customer_id":[f"CUS{i+1:04d}" for i in range(n)],"customer_name":[f"Synthetic Customer {i+1:04d} Pvt Ltd" for i in range(n)],"segment":pick(["Pharma","Food","Auto","Textile","Chemical","Packaging"],n),"city":[c[0] for c in cs],"state":[c[1] for c in cs],"credit_days":pick([30,45,60,90],n),"onboarded_on":rdate(pd.Timestamp("2020-01-01"),pd.Timestamp("2024-12-31"),n)}))
n=40; save("suppliers", pd.DataFrame({"supplier_id":[f"SUP{i+1:03d}" for i in range(n)],"supplier_name":[f"Synthetic Supplier {i+1:03d} Industries" for i in range(n)],"category":pick(["Electronics","Mechanical","Castings","Electrical","Pneumatics","Consumables"],n),"city":pick([c[0] for c in CITIES],n),"reliability_bias":np.round(rng.uniform(0.6,0.98,n),3)}))
pm=[("PRD01","Series A Packer",1800000,12),("PRD02","Series A Packer Plus",2400000,24),("PRD03","Series B Filler",3100000,12),("PRD04","Series B Filler Pro",3900000,24),("PRD05","Series C Labeler",950000,12),("PRD06","Series C Labeler Max",1250000,12),("PRD07","Series D Inspection Unit",2200000,24),("PRD08","Series D Inspection Pro",2800000,24),("PRD09","Series E Conveyor",700000,12),("PRD10","Series E Conveyor XL",1100000,12)]
save("products", pd.DataFrame(pm, columns=["product_id","product_name","list_price","default_warranty_months"]))
n=80; save("items", pd.DataFrame({"item_id":[f"ITM{i+1:04d}" for i in range(n)],"item_name":[f"Synthetic Component {i+1:04d}" for i in range(n)],"supplier_id":pick(D["suppliers"].supplier_id,n),"unit_cost":np.round(rng.lognormal(7,1,n),2),"is_spare_part":rng.random(n)<0.7,"reorder_level":rng.integers(5,60,n)}))
# D03 sales
nso=600; so_date=rdate(START,pd.Timestamp("2025-09-30"),nso); so_date=np.sort(so_date)
cust=pick(D["customers"].customer_id,nso); rep=pick(emps[emps.role=="Sales Executive"].employee_id,nso)
save("sales_orders", pd.DataFrame({"sales_order_id":[f"SO{i+1:05d}" for i in range(nso)],"order_date":so_date,"customer_id":cust,"sales_rep_id":rep,"entity_id":pick(["ENT01","ENT03"],nso,p=[.9,.1]),"status":pick(["Delivered","Delivered","Delivered","In Production","Cancelled"],nso,p=[.8,.0,.0,.12,.08])}))
lines=[]; li=1
prod=D["products"].set_index("product_id")
for r in D["sales_orders"].itertuples():
    for _ in range(int(rng.choice([1,2],p=[.7,.3]))):
        p=pick(prod.index); q=int(rng.choice([1,1,2,3],p=[.5,.2,.2,.1])); disc=float(rng.choice([0,.03,.05,.08,.1]))
        lines.append((f"SOL{li:05d}",r.sales_order_id,p,q,round(prod.list_price[p]*(1-disc),2),disc)); li+=1
save("sales_order_lines", pd.DataFrame(lines, columns=["line_id","sales_order_id","product_id","quantity","unit_price","discount_pct"]))
# D04 marketing
nc=30; save("marketing_campaigns", pd.DataFrame({"campaign_id":[f"CMP{i+1:03d}" for i in range(nc)],"campaign_name":[f"Synthetic Campaign {i+1:03d}" for i in range(nc)],"channel":pick(["Trade Show","Email","Webinar","Digital Ads","Referral"],nc),"start_date":rdate(START,pd.Timestamp("2025-06-30"),nc),"budget":rng.integers(50,800,nc)*1000}))
nl=800; conv=rng.random(nl)<0.25
save("marketing_leads", pd.DataFrame({"lead_id":[f"LED{i+1:05d}" for i in range(nl)],"campaign_id":pick(D["marketing_campaigns"].campaign_id,nl),"lead_date":rdate(START,pd.Timestamp("2025-11-30"),nl),"segment":pick(["Pharma","Food","Auto","Textile","Chemical","Packaging"],nl),"converted_customer_id":np.where(conv,pick(D["customers"].customer_id,nl),None)}))
# unit-level: work orders -> equipment
sol=D["sales_order_lines"].merge(D["sales_orders"],on="sales_order_id"); sol=sol[sol.status=="Delivered"]
units=[]
for r in sol.itertuples():
    for _ in range(r.quantity): units.append((r.sales_order_id,r.line_id,r.product_id,r.customer_id,pd.Timestamp(r.order_date),r.unit_price))
U=pd.DataFrame(units,columns=["sales_order_id","line_id","product_id","customer_id","order_date","unit_price"]).reset_index(drop=True)
U["wo_start"]=U.order_date+pd.to_timedelta(rng.integers(7,30,len(U)),unit="D"); U["wo_end"]=U.wo_start+pd.to_timedelta(rng.integers(14,60,len(U)),unit="D")
U["ship"]=U.wo_end+pd.to_timedelta(rng.integers(3,15,len(U)),unit="D"); U["comm"]=U.ship+pd.to_timedelta(rng.integers(5,25,len(U)),unit="D")
U=U[U.comm<=AS_OF].reset_index(drop=True)   # only equipment commissioned by as-of date
U["equipment_id"]=[f"EQP{i+1:05d}" for i in range(len(U))]; U["work_order_id"]=[f"WO{i+1:05d}" for i in range(len(U))]
U["shipment_id"]=[f"SHP{i+1:05d}" for i in range(len(U))]
# D08 manufacturing
sup_sv=emps[emps.role=="Production Supervisor"].employee_id
save("work_orders", pd.DataFrame({"work_order_id":U.work_order_id,"product_id":U.product_id,"sales_order_id":U.sales_order_id,"planned_start":U.wo_start,"planned_end":U.wo_end,"actual_end":U.wo_end+pd.to_timedelta(rng.choice([0,0,1,3,7,14],len(U),p=[.4,.2,.15,.1,.1,.05]),unit="D"),"supervisor_id":pick(sup_sv,len(U)),"status":"Completed"}))
# D09 quality
qi=pick(emps[emps.role=="QC Inspector"].employee_id,len(U)); fail=rng.random(len(U))<0.06
save("qc_inspections", pd.DataFrame({"inspection_id":[f"QCI{i+1:05d}" for i in range(len(U))],"work_order_id":U.work_order_id,"inspector_id":qi,"inspection_date":D["work_orders"].actual_end.values,"result":np.where(fail,"Fail","Pass"),"defect_count":np.where(fail,rng.integers(1,6,len(U)),0)}))
# D12 logistics
save("shipments", pd.DataFrame({"shipment_id":U.shipment_id,"sales_order_id":U.sales_order_id,"equipment_id":U.equipment_id,"dispatch_date":U.ship,"coordinator_id":pick(emps[emps.role=="Logistics Coordinator"].employee_id,len(U)),"freight_cost":rng.integers(8,60,len(U))*1000}))
# PM01 equipment master / D13 installation
cm=D["customers"].set_index("customer_id")
save("equipment_master", pd.DataFrame({"equipment_id":U.equipment_id,"serial_no":[f"SN{2023+i%3}{i+1:06d}" for i in range(len(U))],"product_id":U.product_id,"customer_id":U.customer_id,"sales_order_id":U.sales_order_id,"commissioning_date":U.comm,"site_city":cm.loc[U.customer_id,"city"].values,"status":"Active"}))
save("installations", pd.DataFrame({"installation_id":[f"INS{i+1:05d}" for i in range(len(U))],"equipment_id":U.equipment_id,"engineer_id":pick(emps[emps.role=="Installation Engineer"].employee_id,len(U)),"installation_date":U.comm-pd.to_timedelta(rng.integers(1,4,len(U)),unit="D"),"commissioning_date":U.comm,"install_hours":np.round(rng.uniform(8,60,len(U)),1)}))
# PM04 warranty
wm=U.product_id.map(prod.default_warranty_months)
save("warranty_terms", pd.DataFrame({"warranty_id":[f"WAR{i+1:05d}" for i in range(len(U))],"equipment_id":U.equipment_id,"start_date":U.comm,"end_date":[c+pd.DateOffset(months=int(m)) for c,m in zip(U.comm,wm)],"warranty_months":wm.values,"coverage":pick(["Comprehensive","Parts Only"],len(U),p=[.7,.3])}))
# PM05 AMC
W=D["warranty_terms"]; has=rng.random(len(U))<0.45
amc=pd.DataFrame({"equipment_id":U.equipment_id[has].values,"start_date":pd.to_datetime(W.end_date[has]).values+pd.Timedelta(days=1)}); amc=amc[amc.start_date<=AS_OF].reset_index(drop=True)
amc["term_months"]=pick([12,24],len(amc)); amc["end_date"]=[s+pd.DateOffset(months=int(m))-pd.Timedelta(days=1) for s,m in zip(amc.start_date,amc.term_months)]
amc["annual_fee"]=np.round(U.set_index("equipment_id").loc[amc.equipment_id,"unit_price"].values*rng.choice([.06,.08,.10],len(amc)),2)
amc.insert(0,"amc_id",[f"AMC{i+1:05d}" for i in range(len(amc))]); amc["amc_type"]=pick(["Comprehensive","Non-Comprehensive"],len(amc))
save("amc_register", amc)
# PM06 tickets
tk=[]; ti=1; wend=dict(zip(W.equipment_id,pd.to_datetime(W.end_date))); amcmap=D["amc_register"].set_index("equipment_id")
for r in U.itertuples():
    life=(AS_OF-r.comm).days; k=rng.poisson(max(life,0)/365*1.6)
    for _ in range(k):
        d=r.comm+pd.Timedelta(days=int(rng.integers(5,max(life,6))))
        if d>AS_OF: continue
        if d<=wend[r.equipment_id]: cov="Warranty"
        elif r.equipment_id in amcmap.index and amcmap.loc[r.equipment_id,"start_date"]<=d<=amcmap.loc[r.equipment_id,"end_date"]: cov="AMC"
        else: cov="Chargeable"
        pr=pick(["Low","Medium","High","Critical"],p=[.3,.4,.2,.1]); base={"Low":10,"Medium":18,"High":30,"Critical":48}[pr]
        hrs=round(float(rng.gamma(3,base/3/1.0)),1); rt=round(float(rng.gamma(2,6)),1)
        tk.append((f"TKT{ti:06d}",r.equipment_id,d,pick(svc_eng),pr,pick(["Electrical","Mechanical","Software","Sensor","Wear & Tear"]),cov,round(rt,1),hrs,d+pd.Timedelta(hours=hrs),pick(["Closed","Closed","Closed","Closed","Open"] if (AS_OF-d).days<20 else ["Closed"]))); ti+=1
T=pd.DataFrame(tk,columns=["ticket_id","equipment_id","opened_on","engineer_id","priority","fault_category","coverage_type","response_hours","resolution_hours","closed_on","status"])
T.loc[T.status=="Open","closed_on"]=pd.NaT; T.loc[T.status=="Open","resolution_hours"]=np.nan
save("service_tickets", T)
# D17 spare parts consumption
sp=D["items"][D["items"].is_spare_part].item_id.tolist(); cons=[]; ci=1
for r in T.itertuples():
    if rng.random()<0.55:
        for _ in range(int(rng.integers(1,4))):
            it=pick(sp); uc=D["items"].set_index("item_id").unit_cost[it]; q=int(rng.integers(1,4))
            cons.append((f"SPC{ci:06d}",r.ticket_id,it,q,round(uc*q,2),r.coverage_type!="Chargeable")); ci+=1
save("spare_part_consumption", pd.DataFrame(cons,columns=["consumption_id","ticket_id","item_id","quantity","cost","is_covered_cost"]))
# D02 finance
inv=D["sales_orders"][D["sales_orders"].status=="Delivered"].merge(D["sales_order_lines"].assign(v=lambda x:x.quantity*x.unit_price).groupby("sales_order_id").v.sum().reset_index(),on="sales_order_id")
inv=inv.merge(D["customers"][["customer_id","credit_days"]],on="customer_id")
inv["invoice_date"]=pd.to_datetime(inv.order_date)+pd.to_timedelta(rng.integers(40,120,len(inv)),unit="D"); inv=inv[inv.invoice_date<=AS_OF].reset_index(drop=True)
inv["due_date"]=inv.invoice_date+pd.to_timedelta(inv.credit_days,unit="D")
paid=rng.random(len(inv))<0.88; delay=rng.integers(-5,60,len(inv))
inv["paid_on"]=np.where(paid,inv.due_date+pd.to_timedelta(delay,unit="D"),pd.NaT); inv["paid_on"]=pd.to_datetime(inv.paid_on); inv.loc[inv.paid_on>AS_OF,"paid_on"]=pd.NaT
save("ar_invoices", pd.DataFrame({"invoice_id":[f"INV{i+1:05d}" for i in range(len(inv))],"sales_order_id":inv.sales_order_id,"customer_id":inv.customer_id,"invoice_date":inv.invoice_date,"due_date":inv.due_date,"invoice_amount":inv.v.round(2),"paid_on":inv.paid_on}))
months=pd.period_range("2023-01","2025-12",freq="M"); cats=["Salaries","Materials","Logistics","Marketing","Utilities","IT","R&D","Service Ops"]
fl=[(f"GL{i+1:05d}",str(m),e,c,round(float(rng.uniform(5,40))*1e5*(1+0.01*k),2)) for i,(m,e,c,k) in enumerate([(m,e,c,k) for k,m in enumerate(months) for e in ["ENT01","ENT02"] for c in cats])]
save("finance_cost_ledger", pd.DataFrame(fl,columns=["ledger_id","period","entity_id","category","amount"]))
# D06 procurement + D20 supplier performance
npo=400; it=pick(D["items"].item_id,npo); sid=D["items"].set_index("item_id").loc[it,"supplier_id"].values; rb=D["suppliers"].set_index("supplier_id").reliability_bias
pod=rdate(START,pd.Timestamp("2025-11-30"),npo); promised=pod+pd.to_timedelta(rng.integers(10,40,npo),unit="D")
late=rng.random(npo)>rb.loc[sid].values; actual=promised+pd.to_timedelta(np.where(late,rng.integers(1,15,npo),rng.integers(-3,1,npo)),unit="D")
rej=np.where(rng.random(npo)<(1-rb.loc[sid].values)*0.3,rng.integers(1,6,npo),0); q=rng.integers(10,200,npo)
save("purchase_orders", pd.DataFrame({"po_id":[f"PO{i+1:05d}" for i in range(npo)],"supplier_id":sid,"item_id":it,"buyer_id":pick(emps[emps.role=="Procurement Officer"].employee_id,npo),"po_date":pod,"promised_date":promised,"received_date":actual,"quantity":q,"rejected_qty":np.minimum(rej,q),"unit_price":(D["items"].set_index("item_id").loc[it,"unit_cost"].values*rng.uniform(.95,1.1,npo)).round(2)}))
P=D["purchase_orders"].assign(on_time=lambda x:pd.to_datetime(x.received_date)<=pd.to_datetime(x.promised_date),q=lambda x:pd.to_datetime(x.po_date).dt.to_period("Q").astype(str))
g=P.groupby(["supplier_id","q"]).agg(po_count=("po_id","count"),on_time_pct=("on_time","mean"),received_qty=("quantity","sum"),rejected_qty=("rejected_qty","sum")).reset_index()
g["on_time_pct"]=(g.on_time_pct*100).round(1); g["reject_pct"]=(g.rejected_qty/g.received_qty*100).round(2); g.insert(0,"scorecard_id",[f"SCR{i+1:04d}" for i in range(len(g))]); g=g.rename(columns={"q":"quarter"})
save("supplier_performance", g)
# D07 inventory
wh=["WH-PUNE","WH-MUM"]; ib=[(f"IB{i+1:04d}",it_,w,int(rng.integers(0,120)),AS_OF) for i,(it_,w) in enumerate([(a,b) for a in D["items"].item_id for b in wh])]
save("inventory_balance", pd.DataFrame(ib,columns=["balance_id","item_id","warehouse","qty_on_hand","as_of_date"]))
# D10 engineering, D11 R&D
n=60; save("engineering_changes", pd.DataFrame({"ecn_id":[f"ECN{i+1:04d}" for i in range(n)],"product_id":pick(D["products"].product_id,n),"raised_by":pick(emps[emps.role=="Design Engineer"].employee_id,n),"raised_on":rdate(START,AS_OF,n),"reason":pick(["Field failure","Cost reduction","Compliance","Performance"],n),"status":pick(["Implemented","Approved","Open"],n,p=[.6,.25,.15])}))
n=15; save("rnd_projects", pd.DataFrame({"project_id":[f"RND{i+1:03d}" for i in range(n)],"title":[f"Synthetic R&D Project {i+1:03d}" for i in range(n)],"lead_id":pick(emps[emps.role=="R&D Scientist"].employee_id,n),"start_date":rdate(START,pd.Timestamp("2025-06-30"),n),"budget":rng.integers(5,60,n)*100000,"stage":pick(["Concept","Prototype","Pilot","Closed"],n)}))
# D19 IT
n=150; save("it_assets", pd.DataFrame({"asset_id":[f"AST{i+1:04d}" for i in range(n)],"asset_type":pick(["Laptop","Desktop","Server","Network"],n,p=[.5,.3,.1,.1]),"assigned_to":pick(emps.employee_id,n),"purchase_date":rdate(pd.Timestamp("2020-01-01"),AS_OF,n)}))
n=300; save("it_incidents", pd.DataFrame({"incident_id":[f"ITI{i+1:04d}" for i in range(n)],"asset_id":pick(D["it_assets"].asset_id,n),"opened_on":rdate(START,AS_OF,n),"severity":pick(["Low","Medium","High"],n,p=[.6,.3,.1]),"resolution_hours":np.round(rng.gamma(2,6,n),1)}))
print({k:len(v) for k,v in D.items()}); print("service engineers:",len(svc_eng))
