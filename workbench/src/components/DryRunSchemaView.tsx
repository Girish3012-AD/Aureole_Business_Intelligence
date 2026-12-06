import { useMemo, useState } from 'react';
import { Search } from 'lucide-react';
import type { DryRunPayload } from '../lib/types';

interface DryRunSchemaViewProps {
  data: DryRunPayload;
}

type SubTab = 'workflow' | 'defects' | 'schema';

export function DryRunSchemaView({ data }: DryRunSchemaViewProps) {
  const [subTab, setSubTab] = useState<SubTab>('workflow');
  const [defectQuery, setDefectQuery] = useState('');
  const [layerFilter, setLayerFilter] = useState('ALL');
  const [selectedTable, setSelectedTable] = useState<string>(
    data.schema.tables[0]?.name ?? 'equipment_master',
  );

  const layers = useMemo(() => {
    const set = new Set(data.defects.map((d) => d.expected_layer).filter(Boolean));
    return ['ALL', ...Array.from(set)];
  }, [data.defects]);

  const filteredDefects = useMemo(() => {
    const q = defectQuery.trim().toLowerCase();
    return data.defects.filter((d) => {
      if (layerFilter !== 'ALL' && d.expected_layer !== layerFilter) return false;
      if (!q) return true;
      return (
        d.defect_id.toLowerCase().includes(q) ||
        d.pm_source.toLowerCase().includes(q) ||
        d.defect_category.toLowerCase().includes(q) ||
        d.field.toLowerCase().includes(q) ||
        d.actual_outcome.toLowerCase().includes(q)
      );
    });
  }, [data.defects, defectQuery, layerFilter]);

  const activeTable = useMemo(
    () => data.schema.tables.find((t) => t.name === selectedTable) ?? data.schema.tables[0],
    [data.schema.tables, selectedTable],
  );

  const tableRelationships = useMemo(() => {
    if (!activeTable) return [];
    return data.schema.relationships.filter(
      (r) => r.from === activeTable.name || r.to === activeTable.name,
    );
  }, [data.schema.relationships, activeTable]);

  return (
    <div className="space-y-6">
      <section className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
        <div>
          <p className="text-xs font-medium text-slate-500">
            {data.classification} · {data.pgBaseline.pg_version.split(' on ')[0]} · Database {data.pgBaseline.database}
          </p>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 mt-1 text-balance">
            Synthetic Stage 3B Dry Run & ape_service Schema
          </h1>
          <p className="text-sm text-slate-600 mt-1 max-w-3xl break-words">
            Live evidence from the Stage 3B synthetic dry-run execution summary, defect register, and ERD schema. Real-data Stage 3B remains BLOCKED; synthetic dry run verified 14 workflow steps, 41/41 adversarial defects, and 0.00 INR cost reconciliation delta.
          </p>
        </div>

        <div
          role="tablist"
          aria-label="Dry run and schema sections"
          className="inline-flex items-center gap-1 p-1 bg-slate-200/70 rounded-lg self-start shrink-0"
        >
          {(
            [
              ['workflow', '14-Step Dry Run & QA'],
              ['defects', `Defect Register (${data.defects.length})`],
              ['schema', `ape_service Schema (${data.schema.tables.length})`],
            ] as Array<[SubTab, string]>
          ).map(([id, label]) => (
            <button
              key={id}
              type="button"
              role="tab"
              aria-selected={subTab === id}
              onClick={() => setSubTab(id)}
              className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors whitespace-nowrap ${
                subTab === id
                  ? 'bg-white text-slate-900 shadow-xs'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      </section>

      {/* Summary metric strip */}
      <section className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">Dry-Run Assertions</p>
          <p className="text-2xl font-bold text-emerald-700 font-mono tabular-nums mt-1">
            {data.assertions.passed} / {data.assertions.total} PASS
          </p>
          <p className="text-xs text-slate-500 mt-1">
            Rollback isolation verified · Pass 2 idempotent
          </p>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">Adversarial Defect Suite</p>
          <p className="text-2xl font-bold text-emerald-700 font-mono tabular-nums mt-1">
            {data.defectsPassed} / {data.defectsTotal} PASS
          </p>
          <p className="text-xs text-slate-500 mt-1">
            Gatekeeper + PostgreSQL CHECK/FK/RBAC
          </p>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">v_ticket_cost_summary Delta</p>
          <p className="text-2xl font-bold text-slate-900 font-mono tabular-nums mt-1">
            INR {data.reconciliation.v_ticket_cost_summary.delta_inr}
          </p>
          <p className="text-xs text-slate-500 mt-1">
            Reconciled total: INR {Number(data.reconciliation.v_ticket_cost_summary.view_effective_total_inr).toLocaleString('en-IN')}
          </p>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">Synthetic Fleet Loaded</p>
          <p className="text-2xl font-bold text-slate-900 font-mono tabular-nums mt-1">
            {data.reconciliation.table_counts.equipment_master} Units
          </p>
          <p className="text-xs text-slate-500 mt-1">
            {data.reconciliation.table_counts.amc_contracts} AMCs · {data.reconciliation.table_counts.service_tickets} tickets · {data.reconciliation.v_equipment_amc_status.overlapping_active_units} overlaps flagged
          </p>
        </div>
      </section>

      {subTab === 'workflow' && (
        <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
          <section className="xl:col-span-8 bg-white border border-slate-200 rounded-lg overflow-hidden">
            <div className="px-5 py-4 border-b border-slate-200">
              <h2 className="text-base font-semibold text-slate-900">
                14-Step Stage 3B Ingestion Workflow Evidence
              </h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Steps 3 & 14 remain honestly blocked pending MC-01–MC-06 and Sponsor sign-off
              </p>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="border-b border-slate-200 bg-slate-50 text-slate-600 font-semibold">
                    <th className="py-2.5 px-4 whitespace-nowrap">Step</th>
                    <th className="py-2.5 px-4">Procedure</th>
                    <th className="py-2.5 px-4 whitespace-nowrap">Dry-Run Status</th>
                    <th className="py-2.5 px-4">Observed Output</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {data.workflowSteps.map((step) => (
                    <tr key={step.step} className="hover:bg-slate-50/70">
                      <td className="py-3 px-4 font-mono font-semibold text-slate-900 tabular-nums align-top">
                        {String(step.step).padStart(2, '0')}
                      </td>
                      <td className="py-3 px-4 font-medium text-slate-900 align-top whitespace-nowrap">
                        {step.name}
                      </td>
                      <td
                        className={`py-3 px-4 font-semibold whitespace-nowrap align-top ${
                          step.status.startsWith('BLOCKED')
                            ? 'text-red-700'
                            : 'text-emerald-700'
                        }`}
                      >
                        {step.status}
                      </td>
                      <td className="py-3 px-4 text-slate-600 leading-relaxed align-top">
                        {step.details}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          <section className="xl:col-span-4 space-y-6">
            <div className="bg-white border border-slate-200 rounded-lg overflow-hidden">
              <div className="px-5 py-4 border-b border-slate-200">
                <h2 className="text-base font-semibold text-slate-900">
                  Repository QA Regression Suites
                </h2>
              </div>
              <div className="divide-y divide-slate-200">
                {Object.entries(data.repoQaRegressions).map(([suite, info]) => (
                  <div key={suite} className="px-5 py-3.5 space-y-1">
                    <div className="flex items-center justify-between gap-2 text-xs font-mono">
                      <span className="font-semibold text-slate-900 truncate">{suite}</span>
                      <span className={info.passed ? 'text-emerald-700 font-semibold' : 'text-red-700 font-semibold'}>
                        {info.passed ? 'PASS' : 'FAIL'} · {info.elapsed_sec.toFixed(2)}s
                      </span>
                    </div>
                    <p className="text-xs text-slate-600 line-clamp-2">{info.summary}</p>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-white border border-slate-200 rounded-lg p-5 space-y-3">
              <h2 className="text-base font-semibold text-slate-900">
                Quarantine Severity Breakdown
              </h2>
              <div className="divide-y divide-slate-200 text-sm">
                {Object.entries(data.reconciliation.quarantine_counts_by_severity).map(
                  ([sev, count]) => (
                    <div key={sev} className="py-2 flex items-center justify-between">
                      <span className="font-mono text-xs text-slate-700">{sev}</span>
                      <span className="font-mono font-semibold tabular-nums text-slate-900">
                        {count} rows
                      </span>
                    </div>
                  ),
                )}
              </div>
              <p className="text-xs text-slate-500">
                Roles verified: <span className="font-mono">{data.pgBaseline.roles_created.join(', ')}</span>
              </p>
            </div>
          </section>
        </div>
      )}

      {subTab === 'defects' && (
        <section className="bg-white border border-slate-200 rounded-lg overflow-hidden">
          <div className="px-5 py-4 border-b border-slate-200 flex flex-col md:flex-row md:items-center justify-between gap-3">
            <div>
              <h2 className="text-base font-semibold text-slate-900">
                Adversarial Defect Register (41 Scenarios: DEF-001–DEF-036)
              </h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Showing {filteredDefects.length} of {data.defects.length} test cases loaded from Defect_Register.csv
              </p>
            </div>

            <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2.5">
              <label htmlFor="defect-layer-filter" className="sr-only">
                Filter by enforcement layer
              </label>
              <select
                id="defect-layer-filter"
                value={layerFilter}
                onChange={(e) => setLayerFilter(e.target.value)}
                className="px-3 py-2 text-xs bg-white border border-slate-200 rounded-lg text-slate-700"
              >
                {layers.map((l) => (
                  <option key={l} value={l}>
                    {l === 'ALL' ? 'All Enforcement Layers' : l}
                  </option>
                ))}
              </select>

              <div className="relative w-full sm:w-64">
                <Search
                  className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none"
                  aria-hidden="true"
                />
                <label htmlFor="defect-search" className="sr-only">
                  Search defects
                </label>
                <input
                  id="defect-search"
                  type="search"
                  value={defectQuery}
                  onChange={(e) => setDefectQuery(e.target.value)}
                  placeholder="Search DEF-ID, field, category..."
                  className="w-full pl-9 pr-3 py-2 text-xs bg-white border border-slate-200 rounded-lg"
                />
              </div>
            </div>
          </div>

          {filteredDefects.length === 0 ? (
            <div className="p-8 text-center text-sm text-slate-600 space-y-2">
              <p>No defect scenarios match your search criteria.</p>
              <button
                type="button"
                onClick={() => {
                  setDefectQuery('');
                  setLayerFilter('ALL');
                }}
                className="px-3 py-1.5 text-xs font-medium text-white bg-blue-700 rounded-md hover:bg-blue-800"
              >
                Clear Filters
              </button>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="border-b border-slate-200 bg-slate-50 text-slate-600 font-semibold">
                    <th className="py-2.5 px-4 whitespace-nowrap">Defect ID</th>
                    <th className="py-2.5 px-4 whitespace-nowrap">Source</th>
                    <th className="py-2.5 px-4">Category & Field</th>
                    <th className="py-2.5 px-4 whitespace-nowrap">Layer</th>
                    <th className="py-2.5 px-4">Actual Outcome</th>
                    <th className="py-2.5 px-4 whitespace-nowrap">Result</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {filteredDefects.map((d) => (
                    <tr key={d.defect_id} className="hover:bg-slate-50/70">
                      <td className="py-2.5 px-4 font-mono font-semibold text-slate-900 whitespace-nowrap align-top">
                        {d.defect_id}
                      </td>
                      <td className="py-2.5 px-4 font-mono text-slate-700 whitespace-nowrap align-top">
                        {d.pm_source}
                      </td>
                      <td className="py-2.5 px-4 align-top">
                        <p className="font-medium text-slate-900">{d.defect_category}</p>
                        <p className="font-mono text-slate-500 mt-0.5">{d.field}</p>
                      </td>
                      <td className="py-2.5 px-4 font-mono text-slate-600 whitespace-nowrap align-top">
                        {d.expected_layer}
                      </td>
                      <td className="py-2.5 px-4 font-mono text-slate-600 align-top max-w-md break-words">
                        {d.actual_outcome}
                      </td>
                      <td className="py-2.5 px-4 font-semibold text-emerald-700 whitespace-nowrap align-top">
                        {d.result}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}

      {subTab === 'schema' && (
        <div className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-start">
          <section className="xl:col-span-4 bg-white border border-slate-200 rounded-lg overflow-hidden">
            <div className="px-4 py-3.5 border-b border-slate-200">
              <h2 className="text-sm font-semibold text-slate-900">
                ape_service Base Tables ({data.schema.tables.length})
              </h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Parsed directly from Database_ERD.mmd
              </p>
            </div>
            <div className="divide-y divide-slate-200 max-h-[540px] overflow-y-auto">
              {data.schema.tables.map((t) => {
                const isSelected = activeTable?.name === t.name;
                return (
                  <button
                    key={t.name}
                    type="button"
                    onClick={() => setSelectedTable(t.name)}
                    className={`w-full px-4 py-2.5 flex items-center justify-between text-left transition-colors ${
                      isSelected ? 'bg-blue-50 text-blue-800' : 'hover:bg-slate-50 text-slate-800'
                    }`}
                  >
                    <span className="font-mono text-xs font-medium">{t.name}</span>
                    <span className="font-mono text-xs text-slate-500 tabular-nums">
                      {t.columns.length} cols
                    </span>
                  </button>
                );
              })}
            </div>
          </section>

          {activeTable && (
            <section className="xl:col-span-8 space-y-6">
              <div className="bg-white border border-slate-200 rounded-lg overflow-hidden">
                <div className="px-5 py-4 border-b border-slate-200 flex items-center justify-between">
                  <div>
                    <h2 className="font-mono text-base font-bold text-slate-900">
                      ape_service.{activeTable.name}
                    </h2>
                    <p className="text-xs text-slate-500 mt-0.5">
                      {activeTable.columns.length} columns · Authoritative DDL v2.0
                    </p>
                  </div>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse text-xs">
                    <thead>
                      <tr className="border-b border-slate-200 bg-slate-50 text-slate-600 font-semibold">
                        <th className="py-2.5 px-4">Column</th>
                        <th className="py-2.5 px-4">PostgreSQL Type</th>
                        <th className="py-2.5 px-4">Key</th>
                        <th className="py-2.5 px-4">Governance Note</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-200">
                      {activeTable.columns.map((col) => (
                        <tr key={col.name} className="hover:bg-slate-50/70">
                          <td className="py-2.5 px-4 font-mono font-medium text-slate-900">
                            {col.name}
                          </td>
                          <td className="py-2.5 px-4 font-mono text-slate-600">{col.type}</td>
                          <td className="py-2.5 px-4 font-mono font-semibold">
                            {col.keyType === 'PK' ? (
                              <span className="text-blue-700">PK</span>
                            ) : col.keyType === 'FK' ? (
                              <span className="text-amber-700">FK</span>
                            ) : (
                              <span className="text-slate-400">—</span>
                            )}
                          </td>
                          <td className="py-2.5 px-4 text-slate-600">{col.note ?? '—'}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="bg-white border border-slate-200 rounded-lg p-5 space-y-3">
                <h3 className="text-sm font-semibold text-slate-900">
                  Foreign-Key Relationships ({tableRelationships.length})
                </h3>
                {tableRelationships.length === 0 ? (
                  <p className="text-xs text-slate-500">No relationships parsed for this table.</p>
                ) : (
                  <div className="divide-y divide-slate-200 text-xs">
                    {tableRelationships.map((rel, idx) => (
                      <div
                        key={`${rel.from}-${rel.to}-${idx}`}
                        className="py-2 flex flex-wrap items-center justify-between gap-2"
                      >
                        <div className="font-mono">
                          <button
                            type="button"
                            onClick={() => setSelectedTable(rel.from)}
                            className="text-blue-700 hover:underline font-medium"
                          >
                            {rel.from}
                          </button>
                          <span className="text-slate-400 mx-2">→</span>
                          <button
                            type="button"
                            onClick={() => setSelectedTable(rel.to)}
                            className="text-blue-700 hover:underline font-medium"
                          >
                            {rel.to}
                          </button>
                        </div>
                        <span className="text-slate-500">{rel.label}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </section>
          )}
        </div>
      )}
    </div>
  );
}
