import { useState } from 'react';
import {
  CheckCircle2,
  Database,
  FileText,
  Lock,
  ShieldAlert,
  ShieldCheck,
} from 'lucide-react';
import type { DemoCollectionPayload } from '../lib/types';

interface DemoCollectionViewProps {
  data: DemoCollectionPayload;
}

export function DemoCollectionView({ data }: DemoCollectionViewProps) {
  const [selectedDocId, setSelectedDocId] = useState<string>(
    data.documents[0]?.id ?? 'dataset_dictionary',
  );
  const [datasetFilter, setDatasetFilter] = useState<string>('ALL');

  const { summary, registry, verification, defects, documents, phase_c_etl } = data;
  const activeDoc = documents.find((d) => d.id === selectedDocId) ?? documents[0];
  const authEntry = registry.demo_authorizations[0];

  const filteredDefects = defects.filter((d) =>
    datasetFilter === 'ALL' ? true : d.dataset_id === datasetFilter,
  );

  const mergedDefects = filteredDefects.map((d) => {
    const res = verification.adversarial_results.find((r) => r.defect_id === d.defect_id);
    return {
      ...d,
      actual_outcome: res?.actual_outcome ?? 'PENDING',
      passed: res?.passed ?? false,
    };
  });

  return (
    <div className="space-y-8">
      {/* Synthetic Isolation Header Banner */}
      <div className="bg-white border border-amber-200 rounded-lg p-6">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          <div className="space-y-1.5">
            <div className="inline-flex items-center gap-2 text-xs font-semibold text-amber-800 bg-amber-50 border border-amber-200 rounded px-2.5 py-1">
              <ShieldAlert className="w-3.5 h-3.5" aria-hidden="true" />
              <span>
                SYNTHETIC INDEPENDENT DEMO COLLECTION · MODE: {summary.governance_mode} · ZERO REAL APE DATA
              </span>
            </div>
            <h1 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight">
              Independent Demo Data Collection & Manifest Status
            </h1>
            <p className="text-sm text-slate-600 max-w-3xl">
              Deterministic Track 1 synthetic source datasets ({summary.datasets.length} datasets, seed{' '}
              <code className="font-mono text-xs">{summary.random_seed}</code>, schema{' '}
              <code className="font-mono text-xs">{summary.schema_version}</code>) authorized strictly under{' '}
              <code className="font-mono text-xs">INDEPENDENT_DEMO</code>. Real-company{' '}
              <code className="font-mono text-xs">MC-01</code>–<code className="font-mono text-xs">MC-06</code> remain{' '}
              <strong className="font-semibold text-amber-800">{summary.real_mc01_to_mc06_status}</strong> and{' '}
              <code className="font-mono text-xs">PM11/PM12</code> stay isolated from real SCR approval.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2 text-xs shrink-0">
            <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-emerald-50 text-emerald-800 border border-emerald-200 font-medium">
              <CheckCircle2 className="w-3.5 h-3.5" aria-hidden="true" />
              <span>
                Verifier: {verification.all_passed ? 'ALL CHECKS PASS' : 'CHECK FAILURES'}
              </span>
            </span>
          </div>
        </div>
      </div>

      {/* Summary KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">Synthetic Datasets Ready</p>
          <p className="mt-2 text-2xl font-bold text-emerald-700 font-mono tabular-nums">
            {summary.datasets.length} / {summary.datasets.length}
          </p>
          <p className="mt-1.5 text-xs text-slate-600">
            PM01, PM04, PM05, PM06 + Demo-Isolated PM11, PM12 (labeled SYNTHETIC)
          </p>
        </div>

        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">SHA-256 & Gatekeeper Clearance</p>
          <p className="mt-2 text-2xl font-bold text-blue-700 font-mono tabular-nums">
            {verification.checksum_total - verification.checksum_failures.length}/{verification.checksum_total} ·{' '}
            {verification.clean_bundles_passed}/{verification.clean_bundles_total}
          </p>
          <p className="mt-1.5 text-xs text-slate-600">
            {verification.checksum_total} file digests verified · {verification.clean_bundles_total} bundles PASS_ZERO_PII
          </p>
        </div>

        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">Adversarial & Isolation Accuracy</p>
          <p className="mt-2 text-2xl font-bold text-slate-900 font-mono tabular-nums">
            {verification.adversarial_passed}/{verification.adversarial_total} ·{' '}
            {verification.isolation_checks_passed}/{verification.isolation_checks_total}
          </p>
          <p className="mt-1.5 text-xs text-slate-600">
            {verification.integrity_checks_passed}/{verification.integrity_checks_total} integrity checks PASS
          </p>
        </div>

        <div className="bg-white border border-amber-200 rounded-lg p-5">
          <p className="text-xs font-medium text-amber-800">Real Company Governance Guard</p>
          <p className="mt-2 text-2xl font-bold text-amber-700 font-mono tabular-nums">
            {summary.real_company_data_used ? 'USED' : '0 Real Files'}
          </p>
          <p className="mt-1.5 text-xs text-amber-900">
            MC-01–06: {summary.real_mc01_to_mc06_status} · Real SCR: {registry.real_scr_authorization_enabled ? 'ENABLED' : 'FALSE'}
          </p>
        </div>
      </div>

      {/* Dataset Status & Volumes */}
      <section className="bg-white border border-slate-200 rounded-lg overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div className="flex items-center gap-2.5">
            <Database className="w-5 h-5 text-blue-700" aria-hidden="true" />
            <div>
              <h2 className="text-base font-bold text-slate-900">
                Synthetic Source Dataset Inventory ({summary.datasets.length} Datasets)
              </h2>
              <p className="text-xs text-slate-500">
                Generated deterministically at {summary.generated_at_utc} · Demo Token: {summary.demo_auth_ref}
              </p>
            </div>
          </div>
          <span className="text-xs font-mono font-semibold text-amber-700 whitespace-nowrap">
            Label: {summary.synthetic_label}
          </span>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200 text-slate-600 font-semibold">
                <th className="py-3 px-4">Dataset</th>
                <th className="py-3 px-4">Name</th>
                <th className="py-3 px-4">Scope Tier</th>
                <th className="py-3 px-4">Record Counts</th>
                <th className="py-3 px-4">Formats</th>
                <th className="py-3 px-4">Label</th>
                <th className="py-3 px-4">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {summary.datasets.map((ds) => (
                <tr key={ds.dataset_id} className="hover:bg-slate-50/70">
                  <td className="py-3 px-4 font-mono font-semibold text-blue-800 whitespace-nowrap">
                    {ds.dataset_id}
                  </td>
                  <td className="py-3 px-4 font-medium text-slate-900">{ds.name}</td>
                  <td className="py-3 px-4 text-slate-600 whitespace-nowrap">{ds.tier}</td>
                  <td className="py-3 px-4 font-mono text-slate-700">
                    {Object.entries(ds.record_counts)
                      .map(([k, v]) => `${k}=${Array.isArray(v) ? v.join('/') : v}`)
                      .join(', ')}
                  </td>
                  <td className="py-3 px-4 font-mono text-slate-600 whitespace-nowrap">
                    {ds.formats.join(', ')}
                  </td>
                  <td className="py-3 px-4 whitespace-nowrap">
                    <span className="px-2 py-0.5 rounded bg-amber-50 text-amber-800 border border-amber-200 font-mono font-semibold">
                      {ds.synthetic_label}
                    </span>
                  </td>
                  <td className="py-3 px-4 whitespace-nowrap">
                    <span className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-800 border border-emerald-200 font-mono font-semibold">
                      {ds.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Demo Authorization Registry & Manifest Checksums */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <section className="bg-white border border-slate-200 rounded-lg overflow-hidden">
          <div className="px-5 py-4 border-b border-slate-200 flex items-center gap-2">
            <Lock className="w-4 h-4 text-blue-700" aria-hidden="true" />
            <h2 className="text-base font-bold text-slate-900">Demo Authorization Registry</h2>
          </div>
          <div className="p-5 space-y-3 text-xs">
            <div className="flex justify-between gap-2 py-1.5 border-b border-slate-100">
              <span className="text-slate-500">Registry Mode</span>
              <span className="font-mono font-semibold text-blue-800">{registry.registry_mode}</span>
            </div>
            <div className="flex justify-between gap-2 py-1.5 border-b border-slate-100">
              <span className="text-slate-500">Active Demo Ref</span>
              <span className="font-mono font-semibold text-slate-900">{authEntry?.demo_auth_ref}</span>
            </div>
            <div className="flex justify-between gap-2 py-1.5 border-b border-slate-100">
              <span className="text-slate-500">Real Company Data Permitted</span>
              <span className="font-mono font-semibold text-red-700">
                {String(registry.real_company_data_permitted).toUpperCase()}
              </span>
            </div>
            <div className="flex justify-between gap-2 py-1.5 border-b border-slate-100">
              <span className="text-slate-500">Real MC-01–MC-06 Status</span>
              <span className="font-mono font-semibold text-amber-700">{registry.real_mc01_to_mc06_status}</span>
            </div>
            <div className="flex justify-between gap-2 py-1.5 border-b border-slate-100">
              <span className="text-slate-500">PM11 / PM12 Real SCR Status</span>
              <span className="font-mono font-semibold text-slate-900">
                {authEntry?.isolated_from_real_scr ? 'ISOLATED (SCR=False)' : 'BLOCKED'}
              </span>
            </div>
            <p className="text-slate-600 leading-relaxed pt-1">{registry.governance_note}</p>
          </div>
        </section>

        <section className="xl:col-span-2 bg-white border border-slate-200 rounded-lg overflow-hidden">
          <div className="px-5 py-4 border-b border-slate-200 flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-emerald-700" aria-hidden="true" />
              <h2 className="text-base font-bold text-slate-900">
                Clean Bundle Gatekeeper & SHA-256 Matrix ({summary.dataset_bundles.length} Bundles)
              </h2>
            </div>
            <span className="text-xs font-mono font-semibold text-emerald-700">
              {verification.clean_bundles_passed}/{verification.clean_bundles_total} PASS_ZERO_PII
            </span>
          </div>
          <div className="overflow-x-auto max-h-80">
            <table className="w-full text-left border-collapse text-xs">
              <thead className="sticky top-0 bg-slate-50 border-b border-slate-200 text-slate-600 font-semibold">
                <tr>
                  <th className="py-2.5 px-4">Dataset</th>
                  <th className="py-2.5 px-4">Batch ID</th>
                  <th className="py-2.5 px-4">Format</th>
                  <th className="py-2.5 px-4">Rows</th>
                  <th className="py-2.5 px-4">SHA-256</th>
                  <th className="py-2.5 px-4">Gate Outcome</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {summary.dataset_bundles.map((b) => {
                  const gate = verification.clean_gate_results.find(
                    (g) => g.batch_id === b.batch_id && g.file_format === b.file_format,
                  );
                  return (
                    <tr key={`${b.batch_id}_${b.file_format}`} className="hover:bg-slate-50/70">
                      <td className="py-2 px-4 font-mono font-semibold text-slate-900">{b.dataset_id}</td>
                      <td className="py-2 px-4 font-mono text-slate-700">{b.batch_id}</td>
                      <td className="py-2 px-4 font-mono text-slate-600">{b.file_format}</td>
                      <td className="py-2 px-4 font-mono tabular-nums text-slate-700">{b.row_count}</td>
                      <td className="py-2 px-4 font-mono text-slate-500">{b.sha256_checksum.slice(0, 12)}...</td>
                      <td className="py-2 px-4">
                        <span className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-800 font-mono font-semibold">
                          {gate?.outcome ?? 'PENDING'}
                        </span>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </section>
      </div>

      {/* Phase C: Track 1 PostgreSQL 16.14 ETL & KPI Execution Telemetry */}
      {phase_c_etl && (
        <section className="bg-white border border-slate-200 rounded-lg overflow-hidden">
          <div className="px-6 py-4 border-b border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-2 bg-slate-50/70">
            <div className="flex items-center gap-2.5">
              <Database className="w-5 h-5 text-blue-700" aria-hidden="true" />
              <div>
                <h2 className="text-base font-bold text-slate-900">
                  Phase C: PostgreSQL 16.14 ETL Lifecycle &amp; KPI Verification Telemetry
                </h2>
                <p className="text-xs text-slate-500">
                  {phase_c_etl.pg_version} · Identical Re-Run Verified:{' '}
                  <span className="font-mono font-semibold text-emerald-700">
                    {String(phase_c_etl.identical_rerun_verified)}
                  </span>{' '}
                  · Management Approved KPIs:{' '}
                  <span className="font-mono font-semibold text-amber-800">
                    {phase_c_etl.management_approved_kpis}/9
                  </span>{' '}
                  (Pre-Validation Synthetic Only)
                </p>
              </div>
            </div>
            <div className="inline-flex items-center gap-1.5 text-xs font-mono font-semibold px-2.5 py-1 rounded bg-emerald-50 text-emerald-800 border border-emerald-200">
              <ShieldCheck className="w-3.5 h-3.5" aria-hidden="true" />
              <span>
                KPI Reconciliation: {phase_c_etl.kpi_reconciliation.passed_checks}/
                {phase_c_etl.kpi_reconciliation.total_checks} PASS
              </span>
            </div>
          </div>

          <div className="p-6 space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
              <div className="border border-slate-200 rounded-md p-3.5 bg-slate-50/50 space-y-1.5">
                <div className="font-semibold text-slate-700 uppercase tracking-wider text-[11px]">
                  Idempotency &amp; Rollback Drills
                </div>
                <div className="font-mono text-slate-800">
                  Exact Re-Run: <strong>{phase_c_etl.idempotency_checks.exact_duplicate_status}</strong>
                </div>
                <div className="font-mono text-slate-800">
                  1-Row Delta Update: <strong>{phase_c_etl.idempotency_checks.selective_delta_updated} updated</strong>
                </div>
                <div className="font-mono text-slate-800">
                  Unchanged Re-Upsert: <strong>{phase_c_etl.idempotency_checks.unchanged_reupsert_count} unchanged</strong>
                </div>
                <div className="font-mono text-slate-800">
                  Rollback Drill: <strong>{phase_c_etl.idempotency_checks.rollback_drill_pg_status}</strong>
                </div>
              </div>

              <div className="border border-slate-200 rounded-md p-3.5 bg-slate-50/50 space-y-1.5">
                <div className="font-semibold text-slate-700 uppercase tracking-wider text-[11px]">
                  PostgreSQL Row Counts (Core + Extension)
                </div>
                <div className="grid grid-cols-2 gap-x-3 gap-y-1 font-mono text-[11px] text-slate-700">
                  {Object.entries(phase_c_etl.pg_table_counts).map(([tbl, cnt]) => (
                    <div key={tbl} className="flex justify-between gap-2">
                      <span className="truncate">{tbl.replace('ape_service.', '').replace('staging.', 'stg.')}</span>
                      <strong className="text-slate-900 tabular-nums">{cnt}</strong>
                    </div>
                  ))}
                </div>
              </div>

              <div className="border border-slate-200 rounded-md p-3.5 bg-slate-50/50 space-y-1.5">
                <div className="font-semibold text-slate-700 uppercase tracking-wider text-[11px]">
                  RBAC Isolation (ape_bi_reader 42501 Denials)
                </div>
                <div className="space-y-1 font-mono text-[11px]">
                  {Object.entries(phase_c_etl.rbac_bi_reader_denials).map(([tbl, denied]) => (
                    <div key={tbl} className="flex items-center justify-between gap-2">
                      <span className="text-slate-700 truncate">{tbl}</span>
                      <span
                        className={`px-1.5 py-0.5 rounded font-semibold ${
                          denied ? 'bg-emerald-50 text-emerald-800' : 'bg-red-50 text-red-800'
                        }`}
                      >
                        {denied ? 'DENIED (42501)' : 'EXPOSED'}
                      </span>
                    </div>
                  ))}
                </div>
                <div className="pt-1 text-[11px] text-slate-500 font-mono">
                  SCR_AUTHORIZATION_ENABLED: {String(phase_c_etl.scr_authorization_enabled)}
                </div>
              </div>
            </div>

            <div className="overflow-x-auto border border-slate-200 rounded-md">
              <table className="w-full text-left border-collapse text-xs">
                <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 font-semibold">
                  <tr>
                    <th className="py-2 px-3">Batch ID</th>
                    <th className="py-2 px-3">Dataset</th>
                    <th className="py-2 px-3">Execution</th>
                    <th className="py-2 px-3">Staging</th>
                    <th className="py-2 px-3 text-right">Source</th>
                    <th className="py-2 px-3 text-right">Inserted</th>
                    <th className="py-2 px-3 text-right">Updated</th>
                    <th className="py-2 px-3 text-right">Unchanged</th>
                    <th className="py-2 px-3 text-right">Quarantined</th>
                    <th className="py-2 px-3 text-right">Delta</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200 font-mono">
                  {phase_c_etl.mass_balance_summary.map((mb) => (
                    <tr key={`${mb.batch_id}_${mb.batch_status}`} className="hover:bg-slate-50/70">
                      <td className="py-1.5 px-3 text-slate-900 font-semibold">{mb.batch_id}</td>
                      <td className="py-1.5 px-3 text-blue-700">{mb.dataset_id}</td>
                      <td className="py-1.5 px-3 text-slate-700">{mb.batch_status}</td>
                      <td className="py-1.5 px-3 text-slate-600">{mb.staging_batch_status}</td>
                      <td className="py-1.5 px-3 text-right tabular-nums">{mb.source_rows}</td>
                      <td className="py-1.5 px-3 text-right tabular-nums">{mb.loaded_inserted}</td>
                      <td className="py-1.5 px-3 text-right tabular-nums">{mb.loaded_updated}</td>
                      <td className="py-1.5 px-3 text-right tabular-nums">{mb.unchanged_idempotent}</td>
                      <td className="py-1.5 px-3 text-right tabular-nums">{mb.quarantined_rows}</td>
                      <td className="py-1.5 px-3 text-right tabular-nums font-bold text-emerald-700">
                        {mb.mass_balance_delta}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </section>
      )}

      {/* Adversarial Defect Verification Matrix */}
      <section className="bg-white border border-slate-200 rounded-lg overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="text-base font-bold text-slate-900">
              Adversarial Defect Verification Matrix ({mergedDefects.length} of {defects.length} Cases)
            </h2>
            <p className="text-xs text-slate-500">
              Every injected defect verified deterministically against its expected layer and outcome
            </p>
          </div>
          <div className="inline-flex flex-wrap rounded-lg border border-slate-200 bg-slate-50 p-1 text-xs">
            {['ALL', 'PM01', 'PM05', 'PM06', 'PM11', 'PM12'].map((ds) => (
              <button
                key={ds}
                type="button"
                onClick={() => setDatasetFilter(ds)}
                className={`px-2.5 py-1 rounded-md font-medium transition-colors ${
                  datasetFilter === ds
                    ? 'bg-white text-blue-700 shadow-xs border border-slate-200'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                {ds}
              </button>
            ))}
          </div>
        </div>
        <div className="overflow-x-auto max-h-96">
          <table className="w-full text-left border-collapse text-xs">
            <thead className="sticky top-0 bg-slate-50 border-b border-slate-200 text-slate-600 font-semibold">
              <tr>
                <th className="py-2.5 px-4">Defect ID</th>
                <th className="py-2.5 px-4">Dataset</th>
                <th className="py-2.5 px-4">Category</th>
                <th className="py-2.5 px-4">Layer</th>
                <th className="py-2.5 px-4">Expected Outcome</th>
                <th className="py-2.5 px-4">Observed</th>
                <th className="py-2.5 px-4">Result</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {mergedDefects.map((d) => (
                <tr key={d.defect_id} className="hover:bg-slate-50/70">
                  <td className="py-2.5 px-4 font-mono font-semibold text-slate-900 whitespace-nowrap">
                    {d.defect_id}
                  </td>
                  <td className="py-2.5 px-4 font-mono text-blue-700 whitespace-nowrap">{d.dataset_id}</td>
                  <td className="py-2.5 px-4 text-slate-700">{d.defect_category}</td>
                  <td className="py-2.5 px-4 font-mono text-slate-600 whitespace-nowrap">{d.expected_layer}</td>
                  <td className="py-2.5 px-4 text-slate-700">{d.expected_outcome}</td>
                  <td className="py-2.5 px-4 font-mono text-slate-600">{d.actual_outcome}</td>
                  <td className="py-2.5 px-4 whitespace-nowrap">
                    <span
                      className={`px-2 py-0.5 rounded font-mono font-semibold ${
                        d.passed ? 'bg-emerald-50 text-emerald-800' : 'bg-red-50 text-red-800'
                      }`}
                    >
                      {d.passed ? 'PASS' : 'FAIL'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Collection Documentation Deliverables Viewer */}
      <section className="bg-white border border-slate-200 rounded-lg overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-200 flex items-center gap-2.5">
          <FileText className="w-5 h-5 text-blue-700" aria-hidden="true" />
          <div>
            <h2 className="text-base font-bold text-slate-900">
              Independent Demo Documentation & Reports ({documents.length} Deliverables)
            </h2>
            <p className="text-xs text-slate-500">
              Read directly from 04_Independent_Demo_Platform/05_Documentation_and_Reports/ &amp; 06_Phase_C_ETL_and_KPI/
            </p>
          </div>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-4">
          <div className="border-b lg:border-b-0 lg:border-r border-slate-200 bg-slate-50/50 p-3 space-y-1">
            {documents.map((doc) => {
              const active = doc.id === activeDoc?.id;
              return (
                <button
                  key={doc.id}
                  type="button"
                  onClick={() => setSelectedDocId(doc.id)}
                  className={`w-full text-left px-3 py-2 rounded-md text-xs transition-colors ${
                    active
                      ? 'bg-blue-50 text-blue-800 font-semibold border border-blue-200'
                      : 'text-slate-700 hover:bg-slate-100'
                  }`}
                >
                  <div className="truncate">{doc.title}</div>
                  <div className="font-mono text-[11px] text-slate-500 truncate mt-0.5">{doc.filename}</div>
                </button>
              );
            })}
          </div>
          <div className="lg:col-span-3 p-5 max-h-[520px] overflow-y-auto bg-white">
            {activeDoc && (
              <pre className="whitespace-pre-wrap font-mono text-xs text-slate-800 leading-relaxed">
                {activeDoc.content}
              </pre>
            )}
          </div>
        </div>
      </section>
    </div>
  );
}
