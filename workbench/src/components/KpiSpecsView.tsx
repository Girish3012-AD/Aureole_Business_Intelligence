import { useMemo, useState } from 'react';
import { AlertTriangle, Search } from 'lucide-react';
import type { KpiRegistryPayload, KpiSpecItem } from '../lib/types';

interface KpiSpecsViewProps {
  data: KpiRegistryPayload;
}

type StatusFilter = 'all' | 'proposed' | 'blocked' | 'conditional';

function statusColor(status: string): string {
  if (status.startsWith('BLOCKED')) return 'text-red-700 font-semibold';
  if (status.startsWith('CONDITIONAL')) return 'text-amber-700 font-semibold';
  return 'text-blue-700 font-semibold';
}

export function KpiSpecsView({ data }: KpiSpecsViewProps) {
  const [filter, setFilter] = useState<StatusFilter>('all');
  const [query, setQuery] = useState('');
  const [selectedId, setSelectedId] = useState<string>(data.kpis[0]?.kpi_id ?? 'REQ-KPI-01');

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return data.kpis.filter((kpi) => {
      if (filter === 'proposed' && !kpi.epistemic_status.startsWith('PROPOSED')) return false;
      if (filter === 'blocked' && !kpi.epistemic_status.startsWith('BLOCKED')) return false;
      if (filter === 'conditional' && !kpi.epistemic_status.startsWith('CONDITIONAL')) return false;
      if (!q) return true;
      return (
        kpi.kpi_id.toLowerCase().includes(q) ||
        kpi.name.toLowerCase().includes(q) ||
        kpi.business_purpose.toLowerCase().includes(q) ||
        Object.keys(kpi.dependencies).some((t) => t.toLowerCase().includes(q))
      );
    });
  }, [data.kpis, filter, query]);

  const activeKpi: KpiSpecItem | undefined =
    filtered.find((k) => k.kpi_id === selectedId) ?? filtered[0];

  const counts = useMemo(() => {
    const proposed = data.kpis.filter((k) => k.epistemic_status.startsWith('PROPOSED')).length;
    const blocked = data.kpis.filter((k) => k.epistemic_status.startsWith('BLOCKED')).length;
    const conditional = data.kpis.filter((k) => k.epistemic_status.startsWith('CONDITIONAL')).length;
    return { total: data.kpis.length, proposed, blocked, conditional };
  }, [data.kpis]);

  return (
    <div className="space-y-6">
      <section className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
        <div>
          <p className="text-xs font-medium text-slate-500">
            {data.metadata.slice} · {data.metadata.authorization} · {data.metadata.management_approved_kpis}/{data.metadata.total_kpis} Management Approved
          </p>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 mt-1 text-balance">
            Pre-Validation KPI Specification Registry
          </h1>
          <p className="text-sm text-slate-600 mt-1 max-w-3xl break-words">
            Loaded live from the Batch 4 Slice 4 KPI registry. Preserves epistemic guardrails: REQ-KPI-03 (MTBF) carries zero executable SQL until all four MC-04 criteria are signed, and REQ-KPI-09 stays disabled pending PM12 SCR.
          </p>
        </div>
      </section>

      {/* Toolbar: Segmented status filter + search */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
        <div
          role="group"
          aria-label="Filter KPIs by epistemic status"
          className="inline-flex items-center gap-1 p-1 bg-slate-200/70 rounded-lg self-start overflow-x-auto max-w-full"
        >
          {(
            [
              ['all', `All (${counts.total})`],
              ['proposed', `Proposed Spec (${counts.proposed})`],
              ['blocked', `Blocked (${counts.blocked})`],
              ['conditional', `Conditional Tier 2 (${counts.conditional})`],
            ] as Array<[StatusFilter, string]>
          ).map(([value, label]) => (
            <button
              key={value}
              type="button"
              onClick={() => setFilter(value)}
              className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors whitespace-nowrap shrink-0 ${
                filter === value
                  ? 'bg-white text-slate-900 shadow-xs'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              {label}
            </button>
          ))}
        </div>

        <div className="relative w-full md:w-72">
          <Search
            className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none"
            aria-hidden="true"
          />
          <label htmlFor="kpi-search" className="sr-only">
            Search KPI specifications
          </label>
          <input
            id="kpi-search"
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Filter by ID, metric, or table..."
            className="w-full pl-9 pr-3 py-2 text-sm bg-white border border-slate-200 rounded-lg placeholder:text-slate-400"
          />
        </div>
      </div>

      {/* Master-Detail Split */}
      {filtered.length === 0 ? (
        <div className="bg-white border border-slate-200 rounded-lg p-10 text-center space-y-3">
          <p className="text-sm font-medium text-slate-900">
            No KPI specifications match your current filter.
          </p>
          <button
            type="button"
            onClick={() => {
              setFilter('all');
              setQuery('');
            }}
            className="px-4 py-2 text-xs font-medium text-white bg-blue-700 rounded-lg hover:bg-blue-800"
          >
            Reset Filters
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-start">
          <div className="xl:col-span-5 bg-white border border-slate-200 rounded-lg overflow-hidden divide-y divide-slate-200">
            {filtered.map((kpi) => {
              const isSelected = activeKpi?.kpi_id === kpi.kpi_id;
              return (
                <button
                  key={kpi.kpi_id}
                  type="button"
                  onClick={() => setSelectedId(kpi.kpi_id)}
                  className={`w-full text-left px-4 py-3.5 transition-colors ${
                    isSelected ? 'bg-blue-50/70' : 'hover:bg-slate-50'
                  }`}
                >
                  <div className="flex items-center justify-between gap-2 text-xs">
                    <span className="font-mono font-semibold text-slate-900">{kpi.kpi_id}</span>
                    <span className={statusColor(kpi.epistemic_status)}>{kpi.epistemic_status}</span>
                  </div>
                  <p className="text-sm font-semibold text-slate-900 mt-1">{kpi.name}</p>
                  <p className="text-xs text-slate-500 mt-1">
                    {kpi.priority} · Evidence {kpi.evidence_class} ·{' '}
                    {kpi.formula_coded_in_sql
                      ? `${kpi.sql_contracts.length} SQL contract${kpi.sql_contracts.length === 1 ? '' : 's'}`
                      : 'Zero SQL Permitted'}
                  </p>
                </button>
              );
            })}
          </div>

          {activeKpi && (
            <div className="xl:col-span-7 bg-white border border-slate-200 rounded-lg p-6 space-y-5">
              <div className="border-b border-slate-200 pb-4">
                <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                  <span className="font-mono font-semibold text-slate-500">
                    {activeKpi.kpi_id} · Evidence Class {activeKpi.evidence_class} · {activeKpi.priority}
                  </span>
                  <span className={statusColor(activeKpi.epistemic_status)}>
                    {activeKpi.epistemic_status}
                  </span>
                </div>
                <h2 className="text-lg font-bold text-slate-900 mt-1.5">{activeKpi.name}</h2>
                <p className="text-sm text-slate-600 mt-1.5 leading-relaxed">
                  {activeKpi.business_purpose}
                </p>
              </div>

              {activeKpi.forbidden_logic_guards.length > 0 && (
                <div className="bg-red-50/80 border border-red-200 rounded-lg p-4 space-y-1.5">
                  <div className="flex items-center gap-2 text-xs font-semibold text-red-800">
                    <AlertTriangle className="w-4 h-4 shrink-0" aria-hidden="true" />
                    <span>Forbidden-Logic Governance Guards</span>
                  </div>
                  <ul className="list-disc pl-5 text-xs text-red-900 space-y-1">
                    {activeKpi.forbidden_logic_guards.map((g) => (
                      <li key={g}>{g}</li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="space-y-4 text-sm">
                <div>
                  <h3 className="text-xs font-semibold text-slate-500 mb-1">
                    Calculation Methodology & Scope
                  </h3>
                  <p className="text-slate-700 leading-relaxed">{activeKpi.calculation_methodology}</p>
                  <p className="text-xs text-slate-500 mt-1.5">{activeKpi.entity_scope_and_grain}</p>
                </div>

                <div>
                  <h3 className="text-xs font-semibold text-slate-500 mb-1.5">
                    SQL Dependencies & Contracts ({activeKpi.sql_contracts.length > 0 ? activeKpi.sql_contracts.join(', ') : 'None — Blocked'})
                  </h3>
                  <div className="space-y-2">
                    {Object.entries(activeKpi.dependencies).map(([table, cols]) => (
                      <div key={table} className="bg-slate-50 border border-slate-200 rounded-md p-3">
                        <p className="font-mono text-xs font-semibold text-slate-900">{table}</p>
                        <p className="font-mono text-xs text-slate-600 mt-1 leading-relaxed">
                          {cols.join(', ')}
                        </p>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2 border-t border-slate-200">
                  <div>
                    <h3 className="text-xs font-semibold text-slate-500 mb-1">
                      Blockers & Open Unknowns
                    </h3>
                    <ul className="list-disc pl-4 text-xs text-slate-700 space-y-1">
                      {activeKpi.blockers_and_unknowns.map((b) => (
                        <li key={b}>{b}</li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <h3 className="text-xs font-semibold text-slate-500 mb-1">
                      Management Approval Requirements
                    </h3>
                    <p className="text-xs text-slate-700 leading-relaxed">
                      {activeKpi.management_approval_requirements}
                    </p>
                    <p className="text-xs text-slate-500 mt-2">
                      Reconciliation: <span className="text-slate-700">{activeKpi.validation_and_reconciliation}</span>
                    </p>
                  </div>
                </div>

                <div className="pt-2 border-t border-slate-200 text-xs text-slate-500 flex flex-wrap gap-x-4 gap-y-1 font-mono">
                  <span>FLDs: {activeKpi.traceability.fld_ids.length}</span>
                  <span>VRs: {activeKpi.traceability.vr_ids.length}</span>
                  <span>SMAPs: {activeKpi.traceability.smap_ids.join(', ')}</span>
                  <span>Sources: {activeKpi.traceability.source_ids.join(', ')}</span>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Discrepancy Register D-01..D-07 */}
      <section className="bg-white border border-slate-200 rounded-lg overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-200">
          <h2 className="text-base font-semibold text-slate-900">
            Cross-Baseline Discrepancies Documented (D-01–D-07)
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Protected baselines (Database_Schema.sql v2.0, 05, 07, Data_Dictionary.xlsx) remain untouched; deltas are resolved transparently.
          </p>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 text-slate-600 font-semibold">
                <th className="py-2.5 px-4 whitespace-nowrap">ID</th>
                <th className="py-2.5 px-4 whitespace-nowrap">Severity</th>
                <th className="py-2.5 px-4 whitespace-nowrap">Affected KPIs</th>
                <th className="py-2.5 px-4">Discrepancy & Slice 4 Resolution</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {data.discrepancies.map((d) => (
                <tr key={d.id} className="hover:bg-slate-50/70">
                  <td className="py-3 px-4 font-mono font-semibold text-slate-900 align-top">
                    {d.id}
                  </td>
                  <td
                    className={`py-3 px-4 font-semibold align-top whitespace-nowrap ${
                      d.severity === 'HIGH'
                        ? 'text-red-700'
                        : d.severity === 'MEDIUM'
                          ? 'text-amber-700'
                          : 'text-slate-600'
                    }`}
                  >
                    {d.severity}
                  </td>
                  <td className="py-3 px-4 font-mono text-slate-700 align-top whitespace-nowrap">
                    {d.affected_kpis.join(', ')}
                  </td>
                  <td className="py-3 px-4 text-slate-700 space-y-1 align-top">
                    <p>{d.summary}</p>
                    <p className="text-slate-500">
                      <span className="font-semibold text-slate-700">Resolution:</span> {d.resolution}
                    </p>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
