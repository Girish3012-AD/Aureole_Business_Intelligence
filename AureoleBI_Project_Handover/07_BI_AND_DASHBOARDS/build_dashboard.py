"""Static management dashboard from kpi_results.json. SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"""
import json, pathlib, html
ROOT=pathlib.Path(__file__).resolve().parents[1]; K=json.load(open(ROOT/"06_ANALYTICS/kpi/kpi_results.json")); L="SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"
r=lambda k:K[k]["result"]; fmt=lambda v:f"{v:,.1f}" if isinstance(v,float) else f"{v:,}"
def card(t,v,sub,k): return f'<div class="card"><div class="t">{html.escape(t)}</div><div class="v">{v}</div><div class="s">{html.escape(sub)} · <code>{k}</code></div></div>'
def bars(rows,lab,val,unit=""):
    mx=max(x[val] for x in rows) or 1
    return "".join(f'<div class="row"><span class="l">{html.escape(str(x[lab]))}</span><span class="b" style="width:{x[val]/mx*100:.0f}%"></span><span class="n">{fmt(x[val])}{unit}</span></div>' for x in rows)
c=[card("Order value 2023–2025 (INR)",fmt(sum(x["order_value"] for x in r("K01_revenue_by_year"))/1e6)+" M","non-cancelled orders","K01"),card("Supplier on-time",f'{r("K03_supplier_on_time_pct")[0]["on_time_pct"]}%',"400 POs","K03"),card("QC first-pass yield",f'{r("K04_qc_first_pass_yield")[0]["first_pass_yield_pct"]}%',"867 inspections","K04"),
 card("Late work orders",f'{r("K05_manufacturing_late_pct")[0]["late_work_orders_pct"]}%',"actual_end > planned_end","K05"),card("AMC attach",f'{r("K08_amc_attach_and_revenue")[0]["amc_attach_pct"]}%',"of commissioned units","K08"),card("Tickets / service engineer",r("K11_tickets_per_service_engineer")[0]["tickets_per_engineer"],"24 engineers","K11")]
page=f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Aureole BI — Synthetic Management Dashboard</title>
<style>:root{{--bg:#fff;--fg:#1a1a1a;--m:#666;--c:#f4f6f8;--a:#2a6fb0;--w:#b00020}}@media(prefers-color-scheme:dark){{:root{{--bg:#16181b;--fg:#eee;--m:#9aa;--c:#22262b;--a:#6aa8e6;--w:#ff6b81}}}}
body{{font-family:Arial,sans-serif;background:var(--bg);color:var(--fg);margin:0;padding:16px;max-width:1000px;margin:auto}}.ban{{background:var(--w);color:#fff;padding:8px 12px;font-weight:bold;border-radius:4px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin:14px 0}}.card{{background:var(--c);padding:12px;border-radius:6px}}.t{{color:var(--m);font-size:13px}}.v{{font-size:26px;font-weight:bold}}.s{{font-size:11px;color:var(--m)}}
h2{{font-size:16px;margin-top:22px}}.row{{display:flex;align-items:center;gap:8px;margin:3px 0;font-size:13px}}.l{{width:120px}}.b{{background:var(--a);height:14px;display:inline-block}}.n{{color:var(--m)}}</style>
<div class="ban">{L}</div><h1>Management Overview</h1><div class="grid">{''.join(c)}</div>
<h2>Order value by year (INR)</h2>{bars(r("K01_revenue_by_year"),"year","order_value")}
<h2>Service tickets by coverage type</h2>{bars(r("K06_service_by_coverage"),"coverage_type","tickets")}
<h2>Lead conversion by channel (%)</h2>{bars(r("K10_lead_conversion_by_channel"),"channel","conversion_pct","%")}
<h2>Cost by category (INR)</h2>{bars(r("K12_cost_by_category"),"category","total_cost")}
<p class="s">Every figure is computed by SQL in 06_ANALYTICS/sql/kpi_queries.sql over synthetic records. Known synthetic-generator artefacts: on-time collection (K02) is unrealistically low and AMC attach (K08) is below its design target — see FINAL_AUDIT.</p><div class="ban">{L}</div></html>"""
(ROOT/"07_BI_AND_DASHBOARDS/management_dashboard.html").write_text(page,encoding="utf-8"); print("dashboard written",len(page))
