"""Builds KPI workbook, Sizing & ROI workbook, data dictionary workbook. SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"""
import json, pathlib, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
ROOT=pathlib.Path(__file__).resolve().parents[1]; L="SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"
F=Font(name="Arial",size=10); B=Font(name="Arial",size=10,bold=True); BLUE=Font(name="Arial",size=10,color="0000FF"); HF=PatternFill("solid",fgColor="D9E2F3"); WARN=Font(name="Arial",size=10,bold=True,color="B00020"); INP=PatternFill("solid",fgColor="FFF2CC")
def sheet(wb,name,first=False):
    ws=wb.active if first else wb.create_sheet(); ws.title=name; ws["A1"]=L; ws["A1"].font=WARN; return ws
def put(ws,r,c,v,font=F,fill=None,fmt=None):
    x=ws.cell(r,c,v); x.font=font; 
    if fill: x.fill=fill
    if fmt: x.number_format=fmt
    return x
def hdr(ws,r,vals):
    for i,v in enumerate(vals,1): put(ws,r,i,v,B,HF)
def widths(ws,w):
    for i,x in enumerate(w): ws.column_dimensions[chr(65+i)].width=x
# ---- KPI workbook
K=json.load(open(ROOT/"06_ANALYTICS/kpi/kpi_results.json")); wb=Workbook(); ws=sheet(wb,"KPI_Catalogue",True); hdr(ws,3,["KPI ID","Requirement area","Definition (SQL)","Source tables","Status"])
for i,(k,v) in enumerate(K.items(),4):
    tb=sorted(set(__import__("re").findall(r"(?:FROM|JOIN)\s+(\w+)",v["sql"]))); put(ws,i,1,k); put(ws,i,2,v["requirement"]); put(ws,i,3,v["sql"]); put(ws,i,4,", ".join(tb)); put(ws,i,5,"Calculated from synthetic data")
widths(ws,[30,32,90,45,30]); ws=sheet(wb,"KPI_Results"); hdr(ws,3,["KPI ID","Group / value 1","Metric","Value"]); r=4
for k,v in K.items():
    for row in v["result"]:
        keys=list(row); g=str(row[keys[0]]) if isinstance(row[keys[0]],str) else ""
        for m in keys:
            if isinstance(row[m],(int,float)) : put(ws,r,1,k); put(ws,r,2,g); put(ws,r,3,m); put(ws,r,4,row[m],fmt="#,##0.00"); r+=1
widths(ws,[32,18,34,18])
ws=sheet(wb,"Service_Mix_Check"); hdr(ws,3,["Coverage","Tickets","Share %"]); rows=K["K06_service_by_coverage"]["result"]
for i,x in enumerate(rows,4): put(ws,i,1,x["coverage_type"]); put(ws,i,2,x["tickets"]); put(ws,i,3,f"=B{i}/$B$7",fmt="0.0%")
put(ws,7,1,"Total",B); put(ws,7,2,"=SUM(B4:B6)",B); put(ws,8,1,"Ties to K11 total tickets"); put(ws,8,2,K["K11_tickets_per_service_engineer"]["result"][0]["tickets"]); put(ws,8,3,'=IF(B7=B8,"OK","MISMATCH")')
widths(ws,[34,14,12]); wb.save(ROOT/"06_ANALYTICS/workbooks/KPI_Workbook.xlsx")
# ---- Sizing & ROI
import sqlite3,os; c=sqlite3.connect(ROOT/"05_DATA_ENGINEERING/_runtime/aureole_synth.sqlite"); tot=sum(c.execute(f"select count(*) from {t}").fetchone()[0] for (t,) in c.execute("select name from sqlite_master where type='table'")); dbsize=os.path.getsize(ROOT/"05_DATA_ENGINEERING/_runtime/aureole_synth.sqlite")/1e6
wb=Workbook(); ws=sheet(wb,"README",True)
for i,t in enumerate(["Legend: yellow cells with blue text = editable INPUT ASSUMPTIONS. Black = formulas.","Category column: CALCULATED (from synthetic DB) / SYNTHETIC ASSUMPTION / ILLUSTRATIVE ESTIMATE. No ACTUAL VERIFIED AUREOLE values are present; all must be replaced with company-verified values before decisions.","All INR amounts are illustrative placeholders, not Aureole financial figures."],3): put(ws,i,1,t)
widths(ws,[140]); ws=sheet(wb,"Sizing_Inputs"); hdr(ws,3,["Input","Value","Category","Note"])
I=[("Synthetic total rows (current test DB)",tot,"CALCULATED","Sum of all table row counts after ETL"),("Synthetic DB size MB (SQLite file)",round(dbsize,2),"CALCULATED","Measured file size"),("Annual growth in rows (x)",1.35,"SYNTHETIC ASSUMPTION","Illustrative"),("Years to project",5,"SYNTHETIC ASSUMPTION",""),("Volume multiplier if real data is larger than synthetic",20,"SYNTHETIC ASSUMPTION","Unknown until company data is shared"),("Index/overhead factor",2.0,"SYNTHETIC ASSUMPTION","PostgreSQL indexes+WAL+bloat"),("Backup copies retained",3,"SYNTHETIC ASSUMPTION","")]
for i,(a,b,cat,n) in enumerate(I,4): put(ws,i,1,a); put(ws,i,2,b,BLUE,INP); put(ws,i,3,cat); put(ws,i,4,n)
widths(ws,[55,16,24,45]); ws=sheet(wb,"Sizing_Projection"); hdr(ws,3,["Year","Projected rows","Primary storage MB","Total incl. overhead & backups MB","Total GB"])
for y in range(1,6):
    r=3+y; put(ws,r,1,y); put(ws,r,2,f"=Sizing_Inputs!$B$4*Sizing_Inputs!$B$8*Sizing_Inputs!$B$6^{y}",fmt="#,##0"); put(ws,r,3,f"=B{r}/Sizing_Inputs!$B$4*Sizing_Inputs!$B$5",fmt="#,##0.0"); put(ws,r,4,f"=C{r}*Sizing_Inputs!$B$9*(1+Sizing_Inputs!$B$10)",fmt="#,##0.0"); put(ws,r,5,f"=D{r}/1024",fmt="0.00")
put(ws,10,1,"Category: ILLUSTRATIVE ESTIMATE derived from CALCULATED base and SYNTHETIC ASSUMPTIONS. Row 5-year uses fixed 5 rows above; extend if Years input changes.",F); widths(ws,[10,18,22,34,12])
ws=sheet(wb,"ROI_Inputs"); hdr(ws,3,["Input","Conservative","Base","Optimistic","Category"])
R=[("One-time development cost (INR)",3500000,3000000,2600000),("Annual operating cost (INR)",1200000,1000000,900000),("Annual benefit: reduced warranty/service cost (INR)",800000,1800000,3200000),("Annual benefit: inventory working-capital saving (INR)",500000,1200000,2200000),("Annual benefit: reporting time saved (INR)",300000,600000,900000),("Discount rate",0.14,0.12,0.10),("Horizon (years)",5,5,5)]
for i,row in enumerate(R,4):
    put(ws,i,1,row[0]); 
    for j,v in enumerate(row[1:],2): put(ws,i,j,v,BLUE,INP,"0%" if "rate" in row[0] else "#,##0")
    put(ws,i,5,"ILLUSTRATIVE ESTIMATE (placeholder — not Aureole data)")
widths(ws,[52,16,16,16,52]); ws=sheet(wb,"ROI_Scenarios"); hdr(ws,3,["Metric","Conservative","Base","Optimistic"])
for j,col in enumerate("BCD",2):
    put(ws,4,j,f"=SUM(ROI_Inputs!{col}6:{col}8)-ROI_Inputs!{col}5",fmt="#,##0"); put(ws,5,j,f"=-ROI_Inputs!{col}4+PV(ROI_Inputs!{col}9,ROI_Inputs!{col}10,-B4)".replace("B4",f"{col}4"),fmt="#,##0"); put(ws,6,j,f"=IF(ROI_Inputs!{col}4=0,0,{col}5/ROI_Inputs!{col}4)",fmt="0%"); put(ws,7,j,f"=IF({col}4<=0,\"n/a\",ROI_Inputs!{col}4/{col}4)",fmt="0.0")
for r,t in zip(range(4,8),["Net annual benefit (INR)","NPV over horizon (INR)","NPV / development cost","Simple payback (years)"]): put(ws,r,1,t)
put(ws,9,1,"Illustrative scenario output; not a forecast of Aureole results.",F); widths(ws,[36,18,18,18])
ws=sheet(wb,"Sensitivity_NPV"); put(ws,3,1,"Base-case NPV vs benefit realisation (rows) and operating cost multiplier (cols)",B); mult=[0.8,1.0,1.2,1.5]; real=[0.5,0.75,1.0,1.25]
for j,m in enumerate(mult,2): put(ws,4,j,m,B,HF,"0.0x")
for i,rl in enumerate(real,5):
    put(ws,i,1,rl,B,HF,"0%")
    for j in range(2,6): col=chr(64+j); put(ws,i,j,f"=-ROI_Inputs!$C$4+PV(ROI_Inputs!$C$9,ROI_Inputs!$C$10,-(SUM(ROI_Inputs!$C$6:$C$8)*$A{i}-ROI_Inputs!$C$5*{col}$4))",fmt="#,##0")
widths(ws,[18,16,16,16,16]); wb.save(ROOT/"10_FINANCIAL_ANALYSIS/Sizing_and_ROI_Workbook.xlsx")
# ---- data dictionary workbook
dd=pd.read_csv(ROOT/"04_DATABASE/data_dictionary/data_dictionary.csv"); wb=Workbook(); ws=sheet(wb,"Data_Dictionary",True); hdr(ws,3,list(dd.columns))
for i,row in enumerate(dd.itertuples(index=False),4):
    for j,v in enumerate(row,1): put(ws,i,j,None if pd.isna(v) else v)
widths(ws,[26,28,26,16,24,10,16,24]); wb.save(ROOT/"04_DATABASE/data_dictionary/Data_Dictionary.xlsx"); print("workbooks ok")
