import { useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { AlertTriangle, ExternalLink } from 'lucide-react';
import { formatInrCompact } from '../lib/parsers';
import type { SandboxPayload } from '../lib/types';

interface SandboxDashboardViewProps {
  data: SandboxPayload;
}

export function SandboxDashboardView({ data }: SandboxDashboardViewProps) {
  const kpiKeys = Object.keys(data.kpis);
  const [selectedKpiKey, setSelectedKpiKey] = useState<string>(kpiKeys[0] ?? 'K01_revenue_by_year');

  const k01Rows = (data.kpis.K01_revenue_by_year?.result ?? []).map((r) => ({
    year: String(r.year),
    orderValueM: Number(r.order_value ?? 0) / 1_000_000,
    orders: Number(r.orders ?? 0),
  }));
  const totalOrderValue = (data.kpis.K01_revenue_by_year?.result ?? []).reduce(
    (sum, r) => sum + Number(r.order_value ?? 0),
    0,
  );

  const k03 = data.kpis.K03_supplier_on_time_pct?.result?.[0];
  const k04 = data.kpis.K04_qc_first_pass_yield?.result?.[0];
  const k05 = data.kpis.K05_manufacturing_late_pct?.result?.[0];
  const k08 = data.kpis.K08_amc_attach_and_revenue?.result?.[0];
  const k11 = data.kpis.K11_tickets_per_service_engineer?.result?.[0];

  const k06Rows = (data.kpis.K06_service_by_coverage?.result ?? []).map((r) => ({
    coverage: String(r.coverage_type),
    tickets: Number(r.tickets ?? 0),
    avgResolutionHours: Number(r.avg_resolution_hours ?? 0),
  }));

  const k10Rows = (data.kpis.K10_lead_conversion_by_channel?.result ?? []).map((r) => ({
    channel: String(r.channel),
    conversionPct: Number(r.conversion_pct ?? 0),
    leads: Number(r.leads ?? 0),
  }));

  const k12Rows = (data.kpis.K12_cost_by_category?.result ?? []).map((r) => ({
    category: String(r.category),
    costM: Number(r.total_cost ?? 0) / 1_000_000,
  }));

  const selectedKpi = data.kpis[selectedKpiKey];

  return (
    <div className="space-y-6">
      {/* Mandatory DEC-016 Isolation Banner */}
      <div
        role="alert"
        className="bg-red-700 text-white px-4 py-3 rounded-lg flex flex-col sm:flex-row sm:items-center justify-between gap-2"
      >
        <div className="flex items-center gap-2.5 text-xs font-bold tracking-wide">
          <AlertTriangle className="w-4 h-4 shrink-0" aria-hidden="true" />
          <span>{data.banner}</span>
        </div>
        <a
          href="/sandbox/legacy-dashboard"
          target="_blank"
          rel="noreferrer"
          className="inline-flex items-center gap-1.5 text-xs font-medium text-red-50 hover:text-white underline whitespace-nowrap shrink-0"
        >
          <span>Open Original HTML Report</span>
          <ExternalLink className="w-3.5 h-3.5" aria-hidden="true" />
        </a>
      </div>

      <section>
        <p className="text-xs font-medium text-slate-500">
          Track 2 · Isolated Synthetic Development Sandbox (aureole_synth · 29 Tables · 14,861 Synthetic Records)
        </p>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900 mt-1 text-balance">
          Synthetic Management Overview & ML Benchmark
        </h1>
        <p className="text-sm text-slate-600 mt-1 max-w-3xl break-words">
          Loaded live from the Track 2 handover KPI and ML benchmark artifacts. Strictly quarantined from Track 1 authoritative APE records per DEC-016.
        </p>
      </section>

      {/* 6 Synthetic KPI Summary Cards */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        <div className="bg-white border border-slate-200 rounded-lg p-4">
          <p className="text-xs text-slate-500">Order Value (2023–25)</p>
          <p className="text-xl font-bold font-mono tabular-nums text-slate-900 mt-1">
            {formatInrCompact(totalOrderValue)}
          </p>
          <p className="text-xs text-slate-500 mt-1">Non-cancelled · K01</p>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-4">
          <p className="text-xs text-slate-500">Supplier On-Time</p>
          <p className="text-xl font-bold font-mono tabular-nums text-slate-900 mt-1">
            {k03?.on_time_pct ?? '—'}%
          </p>
          <p className="text-xs text-slate-500 mt-1">{k03?.pos ?? 0} POs · K03</p>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-4">
          <p className="text-xs text-slate-500">QC First-Pass Yield</p>
          <p className="text-xl font-bold font-mono tabular-nums text-emerald-700 mt-1">
            {k04?.first_pass_yield_pct ?? '—'}%
          </p>
          <p className="text-xs text-slate-500 mt-1">{k04?.inspections ?? 0} checks · K04</p>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-4">
          <p className="text-xs text-slate-500">Late Work Orders</p>
          <p className="text-xl font-bold font-mono tabular-nums text-amber-700 mt-1">
            {k05?.late_work_orders_pct ?? '—'}%
          </p>
          <p className="text-xs text-slate-500 mt-1">Avg +{k05?.avg_delay_days ?? 0}d · K05</p>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-4">
          <p className="text-xs text-slate-500">AMC Attach Rate</p>
          <p className="text-xl font-bold font-mono tabular-nums text-slate-900 mt-1">
            {k08?.amc_attach_pct ?? '—'}%
          </p>
          <p className="text-xs text-slate-500 mt-1">{k08?.amc_contracts ?? 0} contracts · K08</p>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-4">
          <p className="text-xs text-slate-500">Tickets / Engineer</p>
          <p className="text-xl font-bold font-mono tabular-nums text-slate-900 mt-1">
            {k11?.tickets_per_engineer ?? '—'}
          </p>
          <p className="text-xs text-slate-500 mt-1">{k11?.service_engineers ?? 0} engineers · K11</p>
        </div>
      </section>

      {/* 2x2 Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <section className="bg-white border border-slate-200 rounded-lg p-5">
          <h2 className="text-sm font-semibold text-slate-900">
            Order Value by Year (INR Millions · K01)
          </h2>
          <p className="text-xs text-slate-500 mt-0.5 mb-4">
            Synthetic order book across 557 non-cancelled sales orders
          </p>
          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={k01Rows} margin={{ top: 8, right: 16, left: 0, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                <XAxis dataKey="year" tick={{ fontSize: 12, fill: '#475569' }} />
                <YAxis tick={{ fontSize: 12, fill: '#475569' }} unit="M" />
                <Tooltip
                  formatter={(v: number) => [`INR ${v.toFixed(1)}M`, 'Order Value']}
                  contentStyle={{ fontSize: 12, borderRadius: 8, borderColor: '#e2e8f0' }}
                />
                <Bar dataKey="orderValueM" fill="#1d4ed8" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="bg-white border border-slate-200 rounded-lg p-5">
          <h2 className="text-sm font-semibold text-slate-900">
            Service Tickets by Coverage Type (K06)
          </h2>
          <p className="text-xs text-slate-500 mt-0.5 mb-4">
            2,080 synthetic tickets across Warranty, Chargeable, and AMC coverage
          </p>
          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={k06Rows} margin={{ top: 8, right: 16, left: 0, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                <XAxis dataKey="coverage" tick={{ fontSize: 12, fill: '#475569' }} />
                <YAxis tick={{ fontSize: 12, fill: '#475569' }} />
                <Tooltip
                  formatter={(v: number) => [v.toLocaleString(), 'Tickets']}
                  contentStyle={{ fontSize: 12, borderRadius: 8, borderColor: '#e2e8f0' }}
                />
                <Bar dataKey="tickets" fill="#0f766e" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="bg-white border border-slate-200 rounded-lg p-5">
          <h2 className="text-sm font-semibold text-slate-900">
            Lead Conversion by Marketing Channel (% · K10)
          </h2>
          <p className="text-xs text-slate-500 mt-0.5 mb-4">
            Conversion efficiency across 800 synthetic leads
          </p>
          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={k10Rows} margin={{ top: 8, right: 16, left: 0, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                <XAxis dataKey="channel" tick={{ fontSize: 11, fill: '#475569' }} />
                <YAxis tick={{ fontSize: 12, fill: '#475569' }} unit="%" />
                <Tooltip
                  formatter={(v: number) => [`${v}%`, 'Conversion']}
                  contentStyle={{ fontSize: 12, borderRadius: 8, borderColor: '#e2e8f0' }}
                />
                <Bar dataKey="conversionPct" fill="#334155" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="bg-white border border-slate-200 rounded-lg p-5">
          <h2 className="text-sm font-semibold text-slate-900">
            Operating Cost by Category (INR Millions · K12)
          </h2>
          <p className="text-xs text-slate-500 mt-0.5 mb-4">
            Synthetic finance_cost_ledger distribution across 8 cost centers
          </p>
          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={k12Rows}
                layout="vertical"
                margin={{ top: 4, right: 16, left: 16, bottom: 0 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" horizontal={false} />
                <XAxis type="number" tick={{ fontSize: 11, fill: '#475569' }} unit="M" />
                <YAxis
                  dataKey="category"
                  type="category"
                  width={82}
                  tick={{ fontSize: 11, fill: '#475569' }}
                />
                <Tooltip
                  formatter={(v: number) => [`INR ${v.toFixed(1)}M`, 'Total Cost']}
                  contentStyle={{ fontSize: 12, borderRadius: 8, borderColor: '#e2e8f0' }}
                />
                <Bar dataKey="costM" fill="#475569" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>

      {/* SQL Query Inspector + ML Resolution-Time Benchmark */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-start">
        <section className="xl:col-span-7 bg-white border border-slate-200 rounded-lg p-5 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <h2 className="text-sm font-semibold text-slate-900">
                Sandbox SQL KPI Contract Inspector (K01–K12)
              </h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Inspect exact SQLite queries and synthetic results from kpi_results.json
              </p>
            </div>
            <div>
              <label htmlFor="sandbox-kpi-select" className="sr-only">
                Select sandbox KPI query
              </label>
              <select
                id="sandbox-kpi-select"
                value={selectedKpiKey}
                onChange={(e) => setSelectedKpiKey(e.target.value)}
                className="px-3 py-2 text-xs font-mono bg-white border border-slate-200 rounded-lg text-slate-800"
              >
                {kpiKeys.map((k) => (
                  <option key={k} value={k}>
                    {k}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {selectedKpi && (
            <div className="space-y-3">
              <p className="text-xs text-slate-600">
                Domain: <span className="font-semibold text-slate-900">{selectedKpi.requirement}</span>
              </p>
              <pre className="p-3 bg-slate-900 text-slate-100 rounded-lg text-xs font-mono overflow-x-auto leading-relaxed">
                {selectedKpi.sql}
              </pre>
              <div className="overflow-x-auto border border-slate-200 rounded-lg">
                <table className="w-full text-left border-collapse text-xs">
                  <thead>
                    <tr className="bg-slate-50 border-b border-slate-200 text-slate-600 font-semibold">
                      {Object.keys(selectedKpi.result[0] ?? {}).map((col) => (
                        <th key={col} className="py-2 px-3 font-mono whitespace-nowrap">
                          {col}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-200">
                    {selectedKpi.result.map((row, idx) => (
                      <tr key={idx}>
                        {Object.values(row).map((val, cIdx) => (
                          <td
                            key={cIdx}
                            className="py-2 px-3 font-mono tabular-nums text-slate-800 whitespace-nowrap"
                          >
                            {typeof val === 'number' ? val.toLocaleString('en-IN') : String(val ?? '—')}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </section>

        <section className="xl:col-span-5 space-y-6">
          <div className="bg-white border border-slate-200 rounded-lg p-5 space-y-3">
            <h2 className="text-sm font-semibold text-slate-900">
              ML Benchmark: Ticket Resolution Time
            </h2>
            <p className="text-xs text-slate-500">
              Target: {data.mlResults.target} · {data.mlResults.split} ({data.mlResults.train_rows} train / {data.mlResults.test_rows} test)
            </p>
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500">
                  <th className="py-2">Model</th>
                  <th className="py-2 text-right">MAE (hrs)</th>
                  <th className="py-2 text-right">R²</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 font-mono tabular-nums">
                <tr>
                  <td className="py-2 font-sans text-slate-700">Global Mean Baseline</td>
                  <td className="py-2 text-right">{data.mlResults.baseline_global_mean.MAE.toFixed(2)}</td>
                  <td className="py-2 text-right text-slate-400">—</td>
                </tr>
                <tr className="bg-emerald-50/50">
                  <td className="py-2 font-sans font-semibold text-slate-900">Priority Mean Baseline</td>
                  <td className="py-2 text-right font-semibold text-emerald-800">
                    {data.mlResults.baseline_priority_mean.MAE.toFixed(2)}
                  </td>
                  <td className="py-2 text-right font-semibold text-emerald-800">
                    {data.mlResults.baseline_priority_mean.R2.toFixed(3)}
                  </td>
                </tr>
                <tr>
                  <td className="py-2 font-sans text-slate-700">Gradient Boosting</td>
                  <td className="py-2 text-right text-amber-700">
                    {data.mlResults.gradient_boosting.MAE.toFixed(2)}
                  </td>
                  <td className="py-2 text-right">{data.mlResults.gradient_boosting.R2.toFixed(3)}</td>
                </tr>
              </tbody>
            </table>
            <p className="text-xs text-slate-700 bg-slate-50 border border-slate-200 rounded-md p-3 leading-relaxed">
              <span className="font-semibold text-slate-900">Engineering Verdict:</span>{' '}
              {data.mlResults.decision}
            </p>
          </div>

          <div className="bg-white border border-slate-200 rounded-lg p-5 space-y-3">
            <h2 className="text-sm font-semibold text-slate-900">
              Synthetic Dataset Validation Summary
            </h2>
            <div className="grid grid-cols-2 gap-2 text-xs">
              {Object.entries(data.validationSummary.business_rules).map(([rule, ok]) => (
                <div key={rule} className="flex items-center justify-between gap-2 py-1 border-b border-slate-100">
                  <span className="font-mono text-slate-600 truncate">{rule}</span>
                  <span className={ok ? 'text-emerald-700 font-semibold' : 'text-red-700 font-semibold'}>
                    {ok ? 'PASS' : 'FAIL'}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </section>
      </div>

      {/* Bottom Mirror Banner */}
      <div className="bg-red-700 text-white px-4 py-2.5 rounded-lg text-xs font-bold tracking-wide text-center">
        {data.banner}
      </div>
    </div>
  );
}
