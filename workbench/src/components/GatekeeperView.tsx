import { useEffect, useState } from 'react';
import { CheckCircle2, Play, ShieldAlert, XCircle } from 'lucide-react';
import type { GatekeeperFixture, GatekeeperScanResult } from '../lib/types';

interface GatekeeperViewProps {
  fixtures: GatekeeperFixture[];
}

const DATASET_OPTIONS = [
  { id: 'PM01', label: 'PM01 · Equipment Master (Approved)' },
  { id: 'PM04', label: 'PM04 · Warranty Terms (Approved)' },
  { id: 'PM05', label: 'PM05 · AMC Register (Approved)' },
  { id: 'PM06', label: 'PM06 · Service Tickets (Approved)' },
  { id: 'PM11', label: 'PM11 · Service Assignments (Excluded — Requires SCR)' },
  { id: 'PM12', label: 'PM12 · Spare Parts Usage (Excluded — Requires SCR)' },
];

export function GatekeeperView({ fixtures }: GatekeeperViewProps) {
  const [selectedFixtureId, setSelectedFixtureId] = useState<string>(fixtures[0]?.id ?? '');
  const [datasetId, setDatasetId] = useState<string>(fixtures[0]?.datasetId ?? 'PM01');
  const [csvText, setCsvText] = useState<string>(fixtures[0]?.content ?? '');
  const [result, setResult] = useState<GatekeeperScanResult | null>(null);
  const [scanning, setScanning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (fixtures.length > 0 && !csvText) {
      setSelectedFixtureId(fixtures[0].id);
      setDatasetId(fixtures[0].datasetId);
      setCsvText(fixtures[0].content);
    }
  }, [fixtures, csvText]);

  const handleSelectFixture = (fixture: GatekeeperFixture) => {
    setSelectedFixtureId(fixture.id);
    setDatasetId(fixture.datasetId);
    setCsvText(fixture.content);
    setResult(null);
    setError(null);
  };

  const handleScan = async () => {
    setScanning(true);
    setError(null);
    try {
      const response = await fetch('/api/track1/gatekeeper/scan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ datasetId, csvText }),
      });
      const body = await response.json();
      if (!response.ok) {
        throw new Error(body.error || 'Gatekeeper scan failed');
      }
      setResult(body as GatekeeperScanResult);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to execute scan');
    } finally {
      setScanning(false);
    }
  };

  return (
    <div className="space-y-6">
      <section>
        <p className="text-xs font-medium text-slate-500">
          Batch 4 Slice 3 · Pre-Ingestion Receipt & PII Gatekeeper · SCR_AUTHORIZATION_ENABLED = False
        </p>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900 mt-1 text-balance">
          Zero-PII & Scope Gatekeeper Scanner
        </h1>
        <p className="text-sm text-slate-600 mt-1 max-w-3xl">
          Interactive TypeScript implementation of scripts/ingestion/contracts.py. Load any synthetic repository fixture or edit the CSV payload below to test ANON-01–05 anonymisation, CP-01 dataset scope, and CP-04 APE entity isolation. Raw PII values are never echoed (AUD-07).
        </p>
      </section>

      {/* Fixture Quick-Loader */}
      <section className="bg-white border border-slate-200 rounded-lg p-5 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-sm font-semibold text-slate-900">
            Load Repository Synthetic Fixture ({fixtures.length} available)
          </h2>
          <span className="text-xs text-slate-500">
            Synthetic fixtures only — zero real company extracts
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-2.5">
          {fixtures.map((fixture) => {
            const isSelected = selectedFixtureId === fixture.id;
            const verdictColor =
              fixture.expectedOutcome === 'PASS_ZERO_PII'
                ? 'text-emerald-700'
                : fixture.expectedOutcome === 'REJECTED_CONTRACT_OR_RECEIPT'
                  ? 'text-amber-700'
                  : 'text-red-700';

            return (
              <button
                key={fixture.id}
                type="button"
                onClick={() => handleSelectFixture(fixture)}
                className={`p-3 rounded-lg border text-left transition-colors ${
                  isSelected
                    ? 'border-blue-600 bg-blue-50/60'
                    : 'border-slate-200 hover:bg-slate-50'
                }`}
              >
                <div className="flex items-center justify-between gap-2 text-xs">
                  <span className="font-mono font-semibold text-slate-900">
                    {fixture.datasetId}
                  </span>
                  <span className={`font-mono font-semibold ${verdictColor}`}>
                    {fixture.expectedOutcome === 'PASS_ZERO_PII'
                      ? 'Expected: PASS (0)'
                      : fixture.expectedOutcome === 'REJECTED_CONTRACT_OR_RECEIPT'
                        ? 'Expected: SCOPE (3)'
                        : 'Expected: BLOCK (2)'}
                  </span>
                </div>
                <p className="text-xs font-semibold text-slate-900 mt-1">{fixture.label}</p>
                <p className="text-xs text-slate-500 mt-0.5 line-clamp-2">{fixture.description}</p>
              </button>
            );
          })}
        </div>
      </section>

      {/* Editor + Verdict Split */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-start">
        <section className="xl:col-span-7 bg-white border border-slate-200 rounded-lg p-5 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
            <div className="flex-1">
              <label
                htmlFor="gatekeeper-dataset"
                className="block text-xs font-semibold text-slate-700 mb-1.5"
              >
                Target Track 1 Dataset Scope
              </label>
              <select
                id="gatekeeper-dataset"
                value={datasetId}
                onChange={(e) => {
                  setDatasetId(e.target.value);
                  setSelectedFixtureId('');
                }}
                className="w-full px-3 py-2 text-sm bg-white border border-slate-200 rounded-lg text-slate-900"
              >
                {DATASET_OPTIONS.map((opt) => (
                  <option key={opt.id} value={opt.id}>
                    {opt.label}
                  </option>
                ))}
              </select>
            </div>
            <button
              type="button"
              onClick={handleScan}
              disabled={scanning}
              className="inline-flex items-center justify-center gap-2 px-4 py-2 text-sm font-medium text-white bg-blue-700 rounded-lg hover:bg-blue-800 disabled:opacity-50 transition-colors whitespace-nowrap shrink-0"
            >
              <Play className="w-4 h-4" aria-hidden="true" />
              <span>{scanning ? 'Scanning...' : 'Run Gatekeeper Scan'}</span>
            </button>
          </div>

          <div>
            <div className="flex items-center justify-between mb-1.5">
              <label
                htmlFor="gatekeeper-payload"
                className="text-xs font-semibold text-slate-700"
              >
                CSV Payload (editable for live rule testing)
              </label>
              <span className="text-xs font-mono text-slate-500 tabular-nums">
                {csvText.split(/\r?\n/).filter((l) => l.trim()).length} lines
              </span>
            </div>
            <textarea
              id="gatekeeper-payload"
              value={csvText}
              onChange={(e) => {
                setCsvText(e.target.value);
                setSelectedFixtureId('');
              }}
              rows={13}
              spellCheck={false}
              className="w-full p-3 text-xs font-mono bg-slate-50 border border-slate-200 rounded-lg text-slate-900 leading-relaxed"
            />
          </div>
        </section>

        <section
          aria-live="polite"
          className="xl:col-span-5 bg-white border border-slate-200 rounded-lg p-5 space-y-4"
        >
          <h2 className="text-sm font-semibold text-slate-900">Gatekeeper Verdict</h2>

          {error && (
            <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-xs text-red-800">
              {error}
            </div>
          )}

          {!result ? (
            <div className="py-10 px-4 text-center border border-dashed border-slate-200 rounded-lg space-y-2">
              <p className="text-sm font-medium text-slate-700">Ready to verify payload</p>
              <p className="text-xs text-slate-500">
                Select a repository fixture or modify the CSV text, then run the gatekeeper scan to compute SHA-256 and evaluate ANON-01–05 & CP-01–04 controls.
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              <div
                className={`p-4 rounded-lg border ${
                  result.outcome === 'PASS_ZERO_PII'
                    ? 'bg-emerald-50/80 border-emerald-200'
                    : result.outcome === 'REJECTED_CONTRACT_OR_RECEIPT'
                      ? 'bg-amber-50/80 border-amber-200'
                      : 'bg-red-50/80 border-red-200'
                }`}
              >
                <div className="flex items-start gap-3">
                  {result.outcome === 'PASS_ZERO_PII' ? (
                    <CheckCircle2 className="w-5 h-5 text-emerald-700 shrink-0 mt-0.5" aria-hidden="true" />
                  ) : result.outcome === 'REJECTED_CONTRACT_OR_RECEIPT' ? (
                    <ShieldAlert className="w-5 h-5 text-amber-700 shrink-0 mt-0.5" aria-hidden="true" />
                  ) : (
                    <XCircle className="w-5 h-5 text-red-700 shrink-0 mt-0.5" aria-hidden="true" />
                  )}
                  <div className="min-w-0">
                    <p
                      className={`font-mono text-sm font-bold ${
                        result.outcome === 'PASS_ZERO_PII'
                          ? 'text-emerald-900'
                          : result.outcome === 'REJECTED_CONTRACT_OR_RECEIPT'
                            ? 'text-amber-900'
                            : 'text-red-900'
                      }`}
                    >
                      {result.outcome}
                    </p>
                    <p className="text-xs text-slate-700 font-mono tabular-nums mt-0.5">
                      CLI Exit Code: {result.exitCode} · Dataset: {result.datasetId} · {result.rowCount} rows · {result.columnCount} cols
                    </p>
                  </div>
                </div>
              </div>

              <div className="text-xs space-y-1.5 border-b border-slate-200 pb-3">
                <p className="text-slate-500 font-medium">SHA-256 Payload Digest</p>
                <p className="font-mono text-slate-800 break-all bg-slate-50 border border-slate-200 rounded px-2.5 py-1.5">
                  {result.sha256}
                </p>
              </div>

              <div>
                <p className="text-xs font-semibold text-slate-700 mb-2">
                  Findings ({result.findings.length})
                </p>
                {result.findings.length === 0 ? (
                  <p className="text-xs text-emerald-800 bg-emerald-50/60 border border-emerald-200 rounded-md p-3">
                    Zero PII violations, valid surrogate identifiers, and strict APE scope confirmed. Eligible for synthetic dry-run staging only (real Stage 3B remains blocked pending MC-06).
                  </p>
                ) : (
                  <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
                    {result.findings.map((finding, idx) => (
                      <div
                        key={`${finding.ruleId}-${finding.code}-${finding.rowNumber ?? 'h'}-${idx}`}
                        className="p-3 bg-slate-50 border border-slate-200 rounded-md text-xs space-y-1"
                      >
                        <div className="flex items-center justify-between gap-2 font-mono">
                          <span className="font-semibold text-red-700">
                            {finding.ruleId} · {finding.code}
                          </span>
                          <span className="text-slate-500">
                            {finding.rowNumber ? `Row ${finding.rowNumber}` : 'Contract'} · {finding.field}
                          </span>
                        </div>
                        <p className="text-slate-700 leading-relaxed">{finding.message}</p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
