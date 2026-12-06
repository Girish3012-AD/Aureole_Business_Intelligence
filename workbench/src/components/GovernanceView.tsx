import { useState } from 'react';
import { ChevronDown, ChevronRight } from 'lucide-react';
import type { OverviewPayload, TrackView } from '../lib/types';

interface GovernanceViewProps {
  data: OverviewPayload;
  onNavigate: (view: TrackView) => void;
}

function stageStatusClasses(status: string): string {
  if (status.startsWith('COMPLETE')) return 'text-emerald-700 font-semibold';
  if (status === 'BLOCKED') return 'text-red-700 font-semibold';
  return 'text-slate-500 font-medium';
}

export function GovernanceView({ data, onNavigate }: GovernanceViewProps) {
  const [expandedMc, setExpandedMc] = useState<string | null>('MC-04');
  const { track1Summary } = data;

  return (
    <div className="space-y-8">
      {/* Header summary */}
      <section className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <p className="text-xs font-medium text-slate-500">
            Track 1 · Authoritative Project Governance · Updated {data.lastUpdated}
          </p>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 mt-1 text-balance">
            Aureole Process Equipment Pilot Readiness
          </h1>
          <p className="text-sm text-slate-600 mt-1 max-w-3xl">
            {data.pilotTarget}. Workstream A technical preparation is complete on isolated PostgreSQL 16.14; Workstream B management approvals and real-data Stage 3B ingestion remain strictly blocked pending written sign-off.
          </p>
        </div>
        <div className="flex items-center gap-3 shrink-0">
          <button
            type="button"
            onClick={() => onNavigate('gatekeeper')}
            className="px-4 py-2 text-sm font-medium text-white bg-blue-700 rounded-lg hover:bg-blue-800 transition-colors whitespace-nowrap"
          >
            Test PII Gatekeeper
          </button>
          <button
            type="button"
            onClick={() => onNavigate('kpis')}
            className="px-4 py-2 text-sm font-medium text-slate-700 bg-white border border-slate-200 rounded-lg hover:bg-slate-50 transition-colors whitespace-nowrap"
          >
            Review 9 KPI Specs
          </button>
        </div>
      </section>

      {/* Primary KPI metric strip — single elevation, hairline borders */}
      <section aria-label="Readiness metrics" className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">Stage 3A PostgreSQL 16.14</p>
          <p className="text-2xl font-bold text-emerald-700 font-mono tabular-nums mt-1">
            {track1Summary.pgValidationGroups}
          </p>
          <p className="text-xs text-slate-500 mt-1">
            {track1Summary.baseTables} tables · {track1Summary.totalColumns} cols · {track1Summary.views} views · {track1Summary.triggers} triggers
          </p>
        </div>

        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">Management Confirmations</p>
          <p className="text-2xl font-bold text-amber-700 font-mono tabular-nums mt-1">
            {track1Summary.mcConfirmed} / {track1Summary.mcTotal}
          </p>
          <p className="text-xs text-slate-500 mt-1">
            All MC-01–MC-06 pending written response
          </p>
        </div>

        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">Approved Reqs & KPIs</p>
          <p className="text-2xl font-bold text-slate-900 font-mono tabular-nums mt-1">
            {track1Summary.approvedRequirements}/{track1Summary.totalRequirements} · {track1Summary.approvedKpis}/{track1Summary.totalKpis}
          </p>
          <p className="text-xs text-slate-500 mt-1">
            Pre-validation technical specs only (DEC-024)
          </p>
        </div>

        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">Real APE Pilot Files</p>
          <p className="text-2xl font-bold text-red-700 font-mono tabular-nums mt-1">
            {track1Summary.realFilesReceived} Received
          </p>
          <p className="text-xs text-slate-500 mt-1">
            Stage 3B {track1Summary.stage3bStatus} · Stage 5 {track1Summary.stage5Status}
          </p>
        </div>
      </section>

      {/* Management Confirmations Register (MC-01..MC-06) */}
      <section className="bg-white border border-slate-200 rounded-lg overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <h2 className="text-base font-semibold text-slate-900">
              Management Confirmation Register (MC-01–MC-06)
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Hard prerequisites blocking Stage 3B real-data profiling and Stage 4–5 implementation
            </p>
          </div>
          <span className="text-xs font-mono font-semibold text-amber-700 whitespace-nowrap">
            Status: 6/6 Pending Response
          </span>
        </div>

        <div className="divide-y divide-slate-200">
          {data.confirmations.map((item) => {
            const isOpen = expandedMc === item.id;
            return (
              <div key={item.id}>
                <button
                  type="button"
                  onClick={() => setExpandedMc(isOpen ? null : item.id)}
                  aria-expanded={isOpen}
                  className="w-full px-5 py-3.5 flex items-center justify-between gap-4 text-left hover:bg-slate-50 transition-colors"
                >
                  <div className="flex items-center gap-3 min-w-0">
                    {isOpen ? (
                      <ChevronDown className="w-4 h-4 text-slate-400 shrink-0" aria-hidden="true" />
                    ) : (
                      <ChevronRight className="w-4 h-4 text-slate-400 shrink-0" aria-hidden="true" />
                    )}
                    <span className="font-mono text-xs font-semibold text-blue-700 shrink-0 w-12">
                      {item.id}
                    </span>
                    <span className="text-sm font-medium text-slate-900 truncate">
                      {item.topic}
                    </span>
                  </div>
                  <div className="hidden md:flex items-center gap-4 text-xs shrink-0">
                    <span className="text-slate-500 truncate max-w-56">{item.provisionalOwner}</span>
                    <span className="text-amber-700 font-semibold whitespace-nowrap">Pending</span>
                  </div>
                </button>
                {isOpen && (
                  <div className="px-5 pb-4 pt-1 bg-slate-50/70 border-t border-slate-100 grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                    <div>
                      <p className="text-xs font-semibold text-slate-500 mb-1">Scope & Business Reason</p>
                      <p className="text-slate-700 leading-relaxed">{item.businessReason}</p>
                      <p className="text-xs text-slate-500 mt-2">
                        Target scope: <span className="text-slate-700">{item.scope}</span>
                      </p>
                    </div>
                    <div>
                      <p className="text-xs font-semibold text-slate-500 mb-1">Required Written Evidence</p>
                      <p className="text-slate-700 leading-relaxed">{item.requiredEvidence}</p>
                      <p className="text-xs text-slate-500 mt-2">
                        Provisional owner: <span className="text-slate-700">{item.provisionalOwner}</span>
                      </p>
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </section>

      {/* Two-column layout: Stage 1–9 Tracker + Batch 4 Slices & Governance Guardrails */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <section className="xl:col-span-2 bg-white border border-slate-200 rounded-lg overflow-hidden">
          <div className="px-5 py-4 border-b border-slate-200">
            <h2 className="text-base font-semibold text-slate-900">
              Track 1 Stage-by-Stage Roadmap (Stages 1–9)
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Authoritative status synchronized with Project_Status.md
            </p>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-sm">
              <thead>
                <tr className="border-b border-slate-200 bg-slate-50 text-xs font-semibold text-slate-600">
                  <th className="py-2.5 px-4 whitespace-nowrap">Stage</th>
                  <th className="py-2.5 px-4">Milestone</th>
                  <th className="py-2.5 px-4 whitespace-nowrap">Status</th>
                  <th className="py-2.5 px-4">Current Scope & Blockers</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {data.stages.map((s) => (
                  <tr key={s.stage} className="hover:bg-slate-50/70">
                    <td className="py-3 px-4 font-mono text-xs font-semibold text-slate-900 whitespace-nowrap align-top">
                      {s.stage}
                    </td>
                    <td className="py-3 px-4 font-medium text-slate-900 align-top whitespace-nowrap">
                      {s.name}
                    </td>
                    <td className={`py-3 px-4 text-xs whitespace-nowrap align-top ${stageStatusClasses(s.status)}`}>
                      {s.status}
                    </td>
                    <td className="py-3 px-4 text-xs text-slate-600 leading-relaxed align-top">
                      {s.summary}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="space-y-6">
          <div className="bg-white border border-slate-200 rounded-lg overflow-hidden">
            <div className="px-5 py-4 border-b border-slate-200">
              <h2 className="text-base font-semibold text-slate-900">
                Batch 4 Workstream A Slices
              </h2>
              <p className="text-xs text-slate-500 mt-0.5">
                All 4 technical preparation slices closed (DEC-021–024)
              </p>
            </div>
            <div className="divide-y divide-slate-200">
              {data.batch4Slices.map((slice) => (
                <div key={slice.slice} className="px-5 py-3.5 space-y-1">
                  <div className="flex items-center justify-between gap-2 text-xs">
                    <span className="font-mono font-semibold text-blue-700">{slice.slice}</span>
                    <span className="text-emerald-700 font-semibold">{slice.status}</span>
                  </div>
                  <p className="text-sm font-medium text-slate-900">{slice.title}</p>
                  <p className="text-xs text-slate-600 leading-relaxed">{slice.verification}</p>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white border border-slate-200 rounded-lg overflow-hidden">
            <div className="px-5 py-4 border-b border-slate-200">
              <h2 className="text-base font-semibold text-slate-900">
                Active Governance Controls
              </h2>
            </div>
            <div className="divide-y divide-slate-200">
              {data.governanceRules.map((rule) => (
                <div key={rule.code} className="px-5 py-3.5">
                  <p className="text-xs font-mono font-semibold text-slate-500">{rule.code}</p>
                  <p className="text-sm font-medium text-slate-900 mt-0.5">{rule.title}</p>
                  <p className="text-xs text-slate-600 mt-1 leading-relaxed">{rule.detail}</p>
                </div>
              ))}
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}
