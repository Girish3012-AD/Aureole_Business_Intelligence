"""Builds KPI workbook, Sizing & ROI workbook, and enriched Data Dictionary workbook.
SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA (Track 2 Isolated Sandbox)"""
import json
import os
import pathlib
import re
import sqlite3
from contextlib import closing

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = pathlib.Path(__file__).resolve().parents[1]
L = "SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA (TRACK 2 SANDBOX)"
F = Font(name="Arial", size=10)
B = Font(name="Arial", size=10, bold=True)
BLUE = Font(name="Arial", size=10, color="0000FF")
HF = PatternFill("solid", fgColor="D9E2F3")
WARN = Font(name="Arial", size=10, bold=True, color="B00020")
INP = PatternFill("solid", fgColor="FFF2CC")


def sheet(wb, name, first=False):
    ws = wb.active if first else wb.create_sheet()
    ws.title = name
    ws["A1"] = L
    ws["A1"].font = WARN
    return ws


def put(ws, r, c, v, font=F, fill=None, fmt=None):
    x = ws.cell(r, c, v)
    x.font = font
    if fill:
        x.fill = fill
    if fmt:
        x.number_format = fmt
    x.alignment = Alignment(vertical="top", wrap_text=True)
    return x


def hdr(ws, r, vals):
    for i, v in enumerate(vals, 1):
        put(ws, r, i, v, B, HF)


def widths(ws, w):
    for i, x in enumerate(w, 1):
        ws.column_dimensions[get_column_letter(i)].width = x


# ---- 1. KPI workbook ----
with open(ROOT / "06_ANALYTICS/kpi/kpi_results.json", encoding="utf-8") as fh:
    K = json.load(fh)

wb = Workbook()
ws = sheet(wb, "KPI_Catalogue", True)
hdr(ws, 3, ["KPI ID", "Requirement area", "Definition (SQL)", "Source tables", "Status"])
for i, (k, v) in enumerate(K.items(), 4):
    tb = sorted(set(re.findall(r"(?:FROM|JOIN)\s+(\w+)", v["sql"])))
    put(ws, i, 1, k)
    put(ws, i, 2, v["requirement"])
    put(ws, i, 3, v["sql"])
    put(ws, i, 4, ", ".join(tb))
    put(ws, i, 5, "Calculated from synthetic SQLite sandbox data only")
widths(ws, [30, 32, 90, 45, 38])

ws = sheet(wb, "KPI_Results")
hdr(ws, 3, ["KPI ID", "Group / value 1", "Metric", "Value", "Data Provenance"])
r = 4
for k, v in K.items():
    for row in v["result"]:
        keys = list(row)
        g = str(row[keys[0]]) if isinstance(row[keys[0]], str) else ""
        for m in keys:
            if isinstance(row[m], (int, float)):
                put(ws, r, 1, k)
                put(ws, r, 2, g)
                put(ws, r, 3, m)
                put(ws, r, 4, row[m], fmt="#,##0.00")
                put(ws, r, 5, "SYNTHETIC")
                r += 1
widths(ws, [32, 18, 34, 18, 16])

ws = sheet(wb, "Service_Mix_Check")
hdr(ws, 3, ["Coverage", "Tickets", "Share %"])
rows = K["K06_service_by_coverage"]["result"]
for i, x in enumerate(rows, 4):
    put(ws, i, 1, x["coverage_type"])
    put(ws, i, 2, x["tickets"])
    put(ws, i, 3, f"=B{i}/$B$7", fmt="0.0%")
put(ws, 7, 1, "Total", B)
put(ws, 7, 2, "=SUM(B4:B6)", B)
put(ws, 8, 1, "Ties to K11 total tickets")
put(ws, 8, 2, K["K11_tickets_per_service_engineer"]["result"][0]["tickets"])
put(ws, 8, 3, '=IF(B7=B8,"OK","MISMATCH")')
widths(ws, [34, 14, 12])
wb.save(ROOT / "06_ANALYTICS/workbooks/KPI_Workbook.xlsx")


# ---- 2. Sizing & ROI workbook ----
with closing(sqlite3.connect(ROOT / "05_DATA_ENGINEERING/_runtime/aureole_synth.sqlite")) as c:
    tot = sum(
        c.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
        for (t,) in c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    )
dbsize = os.path.getsize(ROOT / "05_DATA_ENGINEERING/_runtime/aureole_synth.sqlite") / 1e6

wb = Workbook()
ws = sheet(wb, "README", True)
notes = [
    "TRACK 2 ISOLATED SANDBOX WORKBOOK — NOT AN AUTHORITATIVE AUREOLE GROUP FINANCIAL MODEL.",
    "Legend: yellow cells with blue text = editable HYPOTHETICAL INPUT ASSUMPTIONS. Black = Excel formulas.",
    "Classification: CALCULATED_SYNTHETIC (measured on synthetic SQLite DB) | SYNTHETIC_ASSUMPTION | HYPOTHETICAL_PLACEHOLDER.",
    "CRITICAL WARNING: INR 3.0M-3.5M development cost, operating cost, benefits, NPV, and payback figures are HYPOTHETICAL PLACEHOLDERS — NOT verified Aureole Group estimates.",
    "Real Aureole financials (F01-F15) remain UNAVAILABLE (pending MC-01..MC-06). Replace ALL inputs before any management financial decision.",
]
for i, t in enumerate(notes, 3):
    put(ws, i, 1, t, WARN if "CRITICAL" in t else F)
widths(ws, [130])

ws = sheet(wb, "Sizing_Inputs")
hdr(ws, 3, ["Input", "Value", "Classification", "Note"])
I = [
    ("Synthetic total rows (current test DB)", tot, "CALCULATED_SYNTHETIC", "Measured sum of 29 synthetic tables in SQLite sandbox"),
    ("Synthetic DB size MB (SQLite file)", round(dbsize, 2), "CALCULATED_SYNTHETIC", "Measured local SQLite file size"),
    ("Annual growth in rows (x)", 1.35, "SYNTHETIC_ASSUMPTION", "Hypothetical growth assumption"),
    ("Years to project", 5, "SYNTHETIC_ASSUMPTION", "Hypothetical horizon"),
    ("Volume multiplier if real data is larger than synthetic", 20, "HYPOTHETICAL_PLACEHOLDER", "Unknown until company data is shared"),
    ("Index/overhead factor", 2.0, "SYNTHETIC_ASSUMPTION", "Estimated PostgreSQL index + WAL + bloat factor"),
    ("Backup copies retained", 3, "SYNTHETIC_ASSUMPTION", "Illustrative backup retention"),
]
for i, (a, b, cat, n) in enumerate(I, 4):
    put(ws, i, 1, a)
    put(ws, i, 2, b, BLUE, INP)
    put(ws, i, 3, cat)
    put(ws, i, 4, n)
widths(ws, [55, 16, 28, 52])

ws = sheet(wb, "Sizing_Projection")
hdr(ws, 3, ["Year", "Projected rows", "Primary storage MB", "Total incl. overhead & backups MB", "Total GB", "Classification"])
for y in range(1, 6):
    r = 3 + y
    put(ws, r, 1, y)
    put(ws, r, 2, f"=Sizing_Inputs!$B$4*Sizing_Inputs!$B$8*Sizing_Inputs!$B$6^{y}", fmt="#,##0")
    put(ws, r, 3, f"=B{r}/Sizing_Inputs!$B$4*Sizing_Inputs!$B$5", fmt="#,##0.0")
    put(ws, r, 4, f"=C{r}*Sizing_Inputs!$B$9*(1+Sizing_Inputs!$B$10)", fmt="#,##0.0")
    put(ws, r, 5, f"=D{r}/1024", fmt="0.00")
    put(ws, r, 6, "HYPOTHETICAL PROJECTION (synthetic base)")
put(ws, 10, 1, "All rows above are HYPOTHETICAL sizing projections derived from CALCULATED_SYNTHETIC base + SYNTHETIC_ASSUMPTION inputs.", WARN)
widths(ws, [10, 18, 22, 34, 12, 40])

ws = sheet(wb, "ROI_Inputs")
put(ws, 2, 1, "HYPOTHETICAL ASSUMPTIONS ONLY — INR 3.0M–3.5M dev cost & savings are synthetic placeholders, NOT Aureole estimates.", WARN)
hdr(ws, 3, ["Input", "Conservative", "Base", "Optimistic", "Classification"])
R = [
    ("One-time development cost (INR) [HYPOTHETICAL]", 3500000, 3000000, 2600000),
    ("Annual operating cost (INR) [HYPOTHETICAL]", 1200000, 1000000, 900000),
    ("Annual benefit: reduced warranty/service cost (INR) [HYPOTHETICAL]", 800000, 1800000, 3200000),
    ("Annual benefit: inventory working-capital saving (INR) [HYPOTHETICAL]", 500000, 1200000, 2200000),
    ("Annual benefit: reporting time saved (INR) [HYPOTHETICAL]", 300000, 600000, 900000),
    ("Discount rate [HYPOTHETICAL]", 0.14, 0.12, 0.10),
    ("Horizon (years) [HYPOTHETICAL]", 5, 5, 5),
]
for i, row in enumerate(R, 4):
    put(ws, i, 1, row[0])
    for j, v in enumerate(row[1:], 2):
        put(ws, i, j, v, BLUE, INP, "0%" if "rate" in row[0] else "#,##0")
    put(ws, i, 5, "HYPOTHETICAL PLACEHOLDER — NOT AUREOLE DATA")
widths(ws, [62, 16, 16, 16, 48])

ws = sheet(wb, "ROI_Scenarios")
put(ws, 2, 1, "CALCULATED OUTPUTS FROM HYPOTHETICAL PLACEHOLDERS — DO NOT PRESENT AS AUREOLE FORECAST OR ACTUAL ROI.", WARN)
hdr(ws, 3, ["Metric", "Conservative", "Base", "Optimistic", "Classification"])
for j, col in enumerate("BCD", 2):
    put(ws, 4, j, f"=SUM(ROI_Inputs!{col}6:{col}8)-ROI_Inputs!{col}5", fmt="#,##0")
    put(ws, 5, j, f"=-ROI_Inputs!{col}4+PV(ROI_Inputs!{col}9,ROI_Inputs!{col}10,-{col}4)", fmt="#,##0")
    put(ws, 6, j, f"=IF(ROI_Inputs!{col}4=0,0,{col}5/ROI_Inputs!{col}4)", fmt="0%")
    put(ws, 7, j, f'=IF({col}4<=0,"n/a",ROI_Inputs!{col}4/{col}4)', fmt="0.0")
for r, t in zip(
    range(4, 8),
    [
        "Net annual benefit (INR) [HYPOTHETICAL]",
        "NPV over horizon (INR) [HYPOTHETICAL]",
        "NPV / development cost [HYPOTHETICAL]",
        "Simple payback (years) [HYPOTHETICAL]",
    ],
):
    put(ws, r, 1, t)
    put(ws, r, 5, "HYPOTHETICAL SCENARIO OUTPUT — NOT AUREOLE ESTIMATE")
put(ws, 9, 1, "Illustrative scenario output only; replace all ROI_Inputs with verified finance data (F01-F15) before executive decisions.", WARN)
widths(ws, [42, 18, 18, 18, 48])

ws = sheet(wb, "Sensitivity_NPV")
put(ws, 2, 1, "HYPOTHETICAL SENSITIVITY GRID — DERIVED FROM PLACEHOLDER ASSUMPTIONS, NOT AUREOLE FINANCIALS.", WARN)
put(ws, 3, 1, "Base-case hypothetical NPV vs benefit realisation (rows) and operating cost multiplier (cols)", B)
mult = [0.8, 1.0, 1.2, 1.5]
real = [0.5, 0.75, 1.0, 1.25]
for j, m in enumerate(mult, 2):
    put(ws, 4, j, m, B, HF, "0.0x")
for i, rl in enumerate(real, 5):
    put(ws, i, 1, rl, B, HF, "0%")
    for j in range(2, 6):
        col = chr(64 + j)
        put(
            ws,
            i,
            j,
            f"=-ROI_Inputs!$C$4+PV(ROI_Inputs!$C$9,ROI_Inputs!$C$10,-(SUM(ROI_Inputs!$C$6:$C$8)*$A{i}-ROI_Inputs!$C$5*{col}$4))",
            fmt="#,##0",
        )
widths(ws, [22, 18, 18, 18, 18])
wb.save(ROOT / "10_FINANCIAL_ANALYSIS/Sizing_and_ROI_Workbook.xlsx")


# ---- 3. Enriched Synthetic Data Dictionary workbook ----
pg_ddl = (ROOT / "04_DATABASE/schema/01_schema_postgres.sql").read_text(encoding="utf-8")
nullable_map = {}
pk_map = {}
fk_map = {}
for m in re.finditer(r"CREATE TABLE (\w+)\s*\((.*?)\);", pg_ddl, re.S):
    tname, body = m.group(1), m.group(2)
    pk_m = re.search(r"PRIMARY KEY\s*\((\w+)\)", body)
    pk_col = pk_m.group(1) if pk_m else ""
    pk_map[tname] = pk_col
    for fk_m in re.finditer(r"FOREIGN KEY\s*\((\w+)\)\s*REFERENCES\s*(\w+\(\w+\))", body):
        fk_map[(tname, fk_m.group(1))] = fk_m.group(2)
    for line in body.splitlines():
        s = line.strip().rstrip(",")
        if not s or s.startswith(("PRIMARY KEY", "FOREIGN KEY")):
            continue
        cname = s.split()[0]
        nullable_map[(tname, cname)] = "NO" if "NOT NULL" in s.upper() else "YES"

COL_DESC = {
    "customer_id": "Synthetic B2B customer identifier",
    "customer_name": "Synthetic unmasked customer name (Track 2 only; Track 1 enforces CP-02 CUST_xxxx masking)",
    "segment": "Synthetic customer industry segment (packaging prototype)",
    "city": "Synthetic customer city",
    "state": "Synthetic customer state",
    "credit_days": "Synthetic payment credit term in days",
    "onboarded_on": "Synthetic customer onboarding date",
    "entity_id": "Synthetic legal entity identifier (ENT01-ENT03; not verified Aureole entities)",
    "entity_name": "Synthetic entity name (Track 2 placeholder; see company-register.md for Track 1)",
    "entity_type": "Synthetic entity classification",
    "is_approved_for_expansion": "Synthetic flag simulating group expansion approval",
    "department_id": "Synthetic department identifier",
    "department_name": "Synthetic department name",
    "employee_id": "Synthetic employee identifier (Track 1 uses masked ENG_xxx)",
    "employee_name": "Synthetic unmasked employee name (Track 2 only; prohibited in Track 1)",
    "role": "Synthetic staff role (includes 24 Service Engineers)",
    "hire_date": "Synthetic employee hire date",
    "base_city": "Synthetic home base city",
    "is_active": "Synthetic active employee flag",
    "ledger_id": "Synthetic finance ledger entry ID",
    "period": "Synthetic monthly accounting period (YYYY-MM)",
    "category": "Synthetic expense or supplier category",
    "amount": "Synthetic INR ledger amount",
    "asset_id": "Synthetic internal IT asset ID",
    "asset_type": "Synthetic IT asset hardware category",
    "assigned_to": "Synthetic employee assigned to IT asset",
    "purchase_date": "Synthetic asset purchase date",
    "incident_id": "Synthetic IT support incident ID",
    "opened_on": "Synthetic record open/reported date",
    "severity": "Synthetic incident severity tier",
    "resolution_hours": "Synthetic hours to resolve ticket or IT incident",
    "campaign_id": "Synthetic marketing campaign ID",
    "campaign_name": "Synthetic campaign name",
    "channel": "Synthetic marketing lead channel",
    "start_date": "Synthetic contract, warranty, or campaign start date",
    "budget": "Synthetic campaign or R&D budget in INR",
    "lead_id": "Synthetic marketing lead ID or R&D project lead employee ID",
    "lead_date": "Synthetic lead capture date",
    "converted_customer_id": "Synthetic converted customer ID (nullable for unconverted leads)",
    "product_id": "Synthetic fictional packaging product ID (PRD01-PRD10; NOT APE autoclaves/PSGs)",
    "product_name": "Synthetic fictional packaging machine name (Series A Packer..Conveyor)",
    "list_price": "Synthetic machine list price in INR",
    "default_warranty_months": "Synthetic default warranty period in months",
    "ecn_id": "Synthetic engineering change notice ID",
    "raised_by": "Synthetic employee raising engineering change",
    "raised_on": "Synthetic engineering change date",
    "reason": "Synthetic reason for engineering change",
    "status": "Synthetic workflow/order/ticket/unit status",
    "project_id": "Synthetic R&D project ID",
    "title": "Synthetic R&D project title",
    "stage": "Synthetic R&D lifecycle stage",
    "sales_order_id": "Synthetic sales order ID",
    "order_date": "Synthetic sales order date",
    "sales_rep_id": "Synthetic sales executive employee ID",
    "invoice_id": "Synthetic accounts receivable invoice ID",
    "invoice_date": "Synthetic AR invoice date",
    "due_date": "Synthetic AR payment due date",
    "invoice_amount": "Synthetic invoice value in INR",
    "paid_on": "Synthetic payment receipt date (nullable for unpaid invoices)",
    "equipment_id": "Synthetic unit identifier (Track 1 uses unit_id in ape_service)",
    "serial_no": "Synthetic machine serial number",
    "commissioning_date": "Synthetic site commissioning date",
    "site_city": "Synthetic installation site city",
    "amc_id": "Synthetic AMC contract identifier",
    "term_months": "Synthetic AMC contract duration in months",
    "end_date": "Synthetic warranty or AMC end date",
    "annual_fee": "Synthetic annual AMC fee in INR",
    "amc_type": "Synthetic AMC tier (Comprehensive / Non-Comprehensive)",
    "installation_id": "Synthetic installation record ID",
    "engineer_id": "Synthetic field engineer employee ID",
    "installation_date": "Synthetic installation date",
    "install_hours": "Synthetic hours spent on installation",
    "line_id": "Synthetic sales order line ID",
    "quantity": "Synthetic unit or part quantity",
    "unit_price": "Synthetic unit selling or purchase price in INR",
    "discount_pct": "Synthetic line discount fraction",
    "ticket_id": "Synthetic service ticket identifier",
    "priority": "Synthetic ticket priority (Low/Medium/High/Critical)",
    "fault_category": "Synthetic fault category",
    "coverage_type": "Synthetic ticket coverage (Warranty / AMC / Chargeable)",
    "response_hours": "Synthetic initial response hours",
    "closed_on": "Synthetic ticket closure date (nullable when Open)",
    "shipment_id": "Synthetic equipment shipment ID",
    "dispatch_date": "Synthetic plant dispatch date",
    "coordinator_id": "Synthetic logistics coordinator employee ID",
    "freight_cost": "Synthetic freight cost in INR",
    "supplier_id": "Synthetic component supplier ID",
    "supplier_name": "Synthetic supplier name",
    "reliability_bias": "Synthetic generator parameter controlling supplier on-time probability",
    "item_id": "Synthetic inventory item / spare part ID",
    "item_name": "Synthetic component description",
    "unit_cost": "Synthetic standard item unit cost in INR",
    "is_spare_part": "Synthetic flag indicating service spare part",
    "reorder_level": "Synthetic reorder threshold quantity",
    "balance_id": "Synthetic inventory snapshot ID",
    "warehouse": "Synthetic warehouse code (WH-PUNE / WH-MUM)",
    "qty_on_hand": "Synthetic quantity on hand",
    "as_of_date": "Synthetic snapshot as-of date",
    "po_id": "Synthetic purchase order ID",
    "buyer_id": "Synthetic procurement officer employee ID",
    "po_date": "Synthetic PO issue date",
    "promised_date": "Synthetic supplier promised delivery date",
    "received_date": "Synthetic actual goods receipt date",
    "rejected_qty": "Synthetic rejected quantity at inward QC",
    "consumption_id": "Synthetic spare-part consumption line ID",
    "cost": "Synthetic line spare-part cost in INR",
    "is_covered_cost": "Synthetic flag indicating warranty/AMC covered spare cost",
    "scorecard_id": "Synthetic supplier scorecard row ID",
    "quarter": "Synthetic fiscal/calendar quarter (YYYYQn)",
    "po_count": "Synthetic PO count in scorecard period",
    "on_time_pct": "Synthetic on-time delivery percentage",
    "received_qty": "Synthetic total received quantity in period",
    "reject_pct": "Synthetic rejection percentage",
    "warranty_id": "Synthetic warranty record ID",
    "warranty_months": "Synthetic warranty term in months",
    "coverage": "Synthetic warranty coverage tier",
    "work_order_id": "Synthetic manufacturing work order ID",
    "planned_start": "Synthetic planned production start date",
    "planned_end": "Synthetic planned production end date",
    "actual_end": "Synthetic actual production completion date",
    "supervisor_id": "Synthetic production supervisor employee ID",
    "inspection_id": "Synthetic QC inspection ID",
    "inspector_id": "Synthetic QC inspector employee ID",
    "inspection_date": "Synthetic QC inspection date",
    "result": "Synthetic QC result (Pass / Fail)",
    "defect_count": "Synthetic defect count recorded in QC",
    "_data_label": "Mandatory synthetic-data watermark string preventing misuse as company data",
}

RAW_MAP = {
    "customers": "customers.csv (+ customers_raw.csv)",
    "suppliers": "suppliers.csv (+ suppliers_raw.csv)",
    "equipment_master": "equipment_master.csv (+ PM01_equipment_master_raw.csv)",
    "warranty_terms": "warranty_terms.csv (+ PM04_warranty_terms_raw.csv)",
    "amc_register": "amc_register.csv (+ PM05_amc_register_raw.csv)",
    "service_tickets": "service_tickets.csv (+ PM06_service_tickets_raw.csv)",
}

MC_MAP = {
    "entities": "YES (MC-01: confirm legal group entities; Track 1 excludes unconfirmed entities)",
    "customers": "YES (MC-06 / CP-02: customer_name must be masked as CUST_xxxx in Track 1)",
    "employees": "YES (MC-06 / CP-02: employee_name must be masked as ENG_xxx in Track 1)",
    "products": "YES (Stage 3B / AV-02: fictional packaging products must NOT replace APE autoclaves/PSGs)",
    "equipment_master": "YES (MC-02 / MC-06 / PM01: verify real APE installed base fields)",
    "warranty_terms": "YES (MC-02 / PM04: verify actual warranty policy duration & triggers)",
    "amc_register": "YES (MC-02 / PM05: confirm APE AMC programme & contract structure)",
    "service_tickets": "YES (MC-02 / PM06: confirm service logging process & fields)",
    "spare_part_consumption": "YES (PM12: confirm spare-parts usage granularity)",
}

dd = pd.read_csv(ROOT / "04_DATABASE/data_dictionary/data_dictionary.csv")
wb = Workbook()

ws_gov = sheet(wb, "Governance_Notice", True)
gov_rows = [
    ("Track Classification", "Track 2 — Isolated Synthetic Development Sandbox (aureole_synth schema)"),
    ("Authoritative APE Dictionary", "03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx (ape_service schema: 14 tables, 130 cols)"),
    ("Taxonomy Warning", "Fictional packaging machinery (Series A Packer..Series E Conveyor) & synthetic entities (ENT01-ENT03) are NOT approved APE or Aureole Group taxonomies."),
    ("PII Warning", "Synthetic tables include unmasked customer_name / employee_name placeholders; Track 1 strictly prohibits unmasked PII (CP-02)."),
    ("Column Count", f"{len(dd)} columns across {dd.table.nunique()} synthetic tables."),
]
hdr(ws_gov, 3, ["Governance Topic", "Policy / Detail"])
for idx, (k, v) in enumerate(gov_rows, 4):
    put(ws_gov, idx, 1, k, B)
    put(ws_gov, idx, 2, v)
widths(ws_gov, [32, 110])

ws = sheet(wb, "Data_Dictionary")
headers_dd = [
    "Table Name", "Business Area (Synthetic)", "Column Name", "Data Type (PostgreSQL)",
    "Nullable (YES/NO)", "Is PK?", "FK Target", "Distinct Values (Synthetic)",
    "Source Dataset (Synthetic)", "Business Description (Synthetic Prototype)",
    "Technical Description", "Synthetic-Data Status", "Assumption Status",
    "Management Confirmation Dependency",
]
hdr(ws, 3, headers_dd)

for i, row in enumerate(dd.itertuples(index=False), 4):
    t, area, c, pg_t, key_str, has_nulls, dist_v, note = row
    nullable = nullable_map.get((t, c), "YES" if has_nulls == "Y" else "NO")
    is_pk = "YES" if pk_map.get(t) == c or key_str == "PK" else "NO"
    fk_t = fk_map.get((t, c), "None")
    src_ds = RAW_MAP.get(t, f"03_SYNTHETIC_DATA/01_canonical_clean/{t}.csv")
    b_desc = COL_DESC.get(c, f"Synthetic attribute {c} in {t}")
    tech_parts = [f"PG type {pg_t}", f"Nullable={nullable}"]
    if is_pk == "YES":
        tech_parts.append("Primary Key")
    if fk_t != "None":
        tech_parts.append(f"FK -> {fk_t}")
    if c == "_data_label":
        tech_parts.append("Constant watermark column")
    tech_desc = "; ".join(tech_parts)

    synth_stat = "SYNTHETIC PROTOTYPE — NOT AUREOLE DATA"
    if c == "_data_label":
        assump_stat = "TECHNICAL SANDBOX WATERMARK"
        mc_dep = "NO (Sandbox Governance Control)"
    elif t in ("products", "entities", "departments", "marketing_campaigns", "marketing_leads", "it_assets", "it_incidents", "rnd_projects"):
        assump_stat = "HYPOTHETICAL PACKAGING/ENTERPRISE MODEL — NOT APPROVED APE TAXONOMY"
        mc_dep = MC_MAP.get(t, "YES (MC-01 / MC-03: out of Track 1 APE pilot scope)")
    else:
        assump_stat = "SYNTHETIC SANDBOX ASSUMPTION — SEPARATE FROM TRACK 1 ape_service"
        mc_dep = MC_MAP.get(t, "YES (MC-01..MC-06: verify real system scope in Stage 3B)")

    vals = [
        t, area, c, pg_t, nullable, is_pk, fk_t, int(dist_v),
        src_ds, b_desc, tech_desc, synth_stat, assump_stat, mc_dep
    ]
    for j, v in enumerate(vals, 1):
        put(ws, i, j, v)

widths(ws, [22, 22, 22, 16, 14, 10, 28, 16, 36, 46, 34, 28, 38, 42])
wb.save(ROOT / "04_DATABASE/data_dictionary/Data_Dictionary.xlsx")
print("workbooks ok (KPI, Sizing/ROI, enriched 14-col Data_Dictionary)")
