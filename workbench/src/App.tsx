import { useCallback, useEffect, useState } from 'react';
import { RefreshCw } from 'lucide-react';
import { Sidebar, MobileMenuButton } from './components/Sidebar';
import { GovernanceView } from './components/GovernanceView';
import { ProductionReadinessView } from './components/ProductionReadinessView';
import { DemoCollectionView } from './components/DemoCollectionView';
import { KpiSpecsView } from './components/KpiSpecsView';
import { GatekeeperView } from './components/GatekeeperView';
import { DryRunSchemaView } from './components/DryRunSchemaView';
import { SandboxDashboardView } from './components/SandboxDashboardView';
import type {
  DemoCollectionPayload,
  DryRunPayload,
  GatekeeperFixture,
  KpiRegistryPayload,
  OverviewPayload,
  ProductionReadinessPayload,
  SandboxPayload,
  TrackView,
} from './lib/types';

const VIEW_BREADCRUMBS: Record<TrackView, { track: string; title: string }> = {
  governance: { track: 'Track 1 · Authoritative APE', title: 'Governance & Readiness' },
  readiness: { track: 'Track 1 · Authoritative APE', title: '100% Completion & Production Ops' },
  demo: { track: 'Independent Demo · SYNTHETIC', title: 'Synthetic Data Collection Status' },
  kpis: { track: 'Track 1 · Authoritative APE', title: 'Pre-Validation KPI Specs' },
  gatekeeper: { track: 'Track 1 · Authoritative APE', title: 'PII & Receipt Gatekeeper' },
  dryrun: { track: 'Track 1 · Authoritative APE', title: 'Stage 3B Dry Run & Schema' },
  sandbox: { track: 'Track 2 · Isolated Sandbox', title: 'Synthetic BI Dashboard' },
};

export default function App() {
  const [activeView, setActiveView] = useState<TrackView>('governance');
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const [overview, setOverview] = useState<OverviewPayload | null>(null);
  const [prodReadiness, setProdReadiness] = useState<ProductionReadinessPayload | null>(null);
  const [demoCollection, setDemoCollection] = useState<DemoCollectionPayload | null>(null);
  const [kpiRegistry, setKpiRegistry] = useState<KpiRegistryPayload | null>(null);
  const [dryRun, setDryRun] = useState<DryRunPayload | null>(null);
  const [fixtures, setFixtures] = useState<GatekeeperFixture[]>([]);
  const [sandbox, setSandbox] = useState<SandboxPayload | null>(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadWorkspaceData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [ovRes, prRes, demoRes, kpiRes, dryRes, fixRes, sbRes] = await Promise.all([
        fetch('/api/overview'),
        fetch('/api/production-readiness'),
        fetch('/api/demo-collection'),
        fetch('/api/track1/kpis'),
        fetch('/api/track1/dryrun'),
        fetch('/api/track1/gatekeeper/fixtures'),
        fetch('/api/track2/sandbox'),
      ]);

      if (!ovRes.ok || !prRes.ok || !demoRes.ok || !kpiRes.ok || !dryRes.ok || !fixRes.ok || !sbRes.ok) {
        throw new Error('One or more repository data endpoints failed to respond.');
      }

      const [ovData, prData, demoData, kpiData, dryData, fixData, sbData] = await Promise.all([
        ovRes.json() as Promise<OverviewPayload>,
        prRes.json() as Promise<ProductionReadinessPayload>,
        demoRes.json() as Promise<DemoCollectionPayload>,
        kpiRes.json() as Promise<KpiRegistryPayload>,
        dryRes.json() as Promise<DryRunPayload>,
        fixRes.json() as Promise<{ fixtures: GatekeeperFixture[] }>,
        sbRes.json() as Promise<SandboxPayload>,
      ]);

      setOverview(ovData);
      setProdReadiness(prData);
      setDemoCollection(demoData);
      setKpiRegistry(kpiData);
      setDryRun(dryData);
      setFixtures(fixData.fixtures ?? []);
      setSandbox(sbData);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load Aureole BI workspace data.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadWorkspaceData();
  }, [loadWorkspaceData]);

  const crumb = VIEW_BREADCRUMBS[activeView];

  return (
    <div className="min-h-screen flex bg-slate-50 text-slate-900">
      <Sidebar
        activeView={activeView}
        onSelectView={setActiveView}
        mobileOpen={mobileMenuOpen}
        onCloseMobile={() => setMobileMenuOpen(false)}
      />

      <div className="flex-1 min-w-0 flex flex-col">
        {/* Top Bar Contract: Breadcrumb trail left + 1 action right */}
        <header className="sticky top-0 z-30 h-16 bg-white border-b border-slate-200 px-4 sm:px-6 lg:px-8 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3 min-w-0">
            <MobileMenuButton onOpen={() => setMobileMenuOpen(true)} />
            <nav aria-label="Breadcrumb" className="flex items-center gap-2 text-sm min-w-0">
              <span
                className={`hidden sm:inline whitespace-nowrap ${
                  activeView === 'sandbox'
                    ? 'text-red-700 font-medium'
                    : activeView === 'demo'
                      ? 'text-amber-700 font-medium'
                      : 'text-slate-500'
                }`}
              >
                {crumb.track}
              </span>
              <span className="hidden sm:inline text-slate-300" aria-hidden="true">
                /
              </span>
              <span className="font-semibold text-slate-900 truncate">{crumb.title}</span>
            </nav>
          </div>

          <button
            type="button"
            onClick={() => void loadWorkspaceData()}
            className="inline-flex items-center gap-2 px-3.5 py-2 text-xs font-medium text-slate-700 bg-white border border-slate-200 rounded-lg hover:bg-slate-50 transition-colors whitespace-nowrap shrink-0"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} aria-hidden="true" />
            <span>Reload Artifacts</span>
          </button>
        </header>

        <main className="flex-1 w-full max-w-[1360px] mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8">
          {loading ? (
            <div className="space-y-6" aria-busy="true" aria-label="Loading workspace artifacts">
              <div className="h-8 w-72 bg-slate-200 rounded animate-pulse" />
              <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
                {[0, 1, 2, 3].map((n) => (
                  <div key={n} className="h-28 bg-white border border-slate-200 rounded-lg p-5">
                    <div className="h-3 w-28 bg-slate-200 rounded animate-pulse" />
                    <div className="h-7 w-24 bg-slate-200 rounded animate-pulse mt-3" />
                    <div className="h-3 w-40 bg-slate-100 rounded animate-pulse mt-3" />
                  </div>
                ))}
              </div>
              <div className="h-80 bg-white border border-slate-200 rounded-lg animate-pulse" />
            </div>
          ) : error ? (
            <div className="bg-white border border-red-200 rounded-lg p-8 text-center space-y-3">
              <p className="text-base font-semibold text-red-800">Unable to load repository data</p>
              <p className="text-sm text-slate-600">{error}</p>
              <button
                type="button"
                onClick={() => void loadWorkspaceData()}
                className="px-4 py-2 text-xs font-medium text-white bg-blue-700 rounded-lg hover:bg-blue-800"
              >
                Retry Loading
              </button>
            </div>
          ) : (
            <>
              {activeView === 'governance' && overview && (
                <GovernanceView data={overview} onNavigate={setActiveView} />
              )}
              {activeView === 'readiness' && prodReadiness && (
                <ProductionReadinessView data={prodReadiness} />
              )}
              {activeView === 'demo' && demoCollection && (
                <DemoCollectionView data={demoCollection} />
              )}
              {activeView === 'kpis' && kpiRegistry && <KpiSpecsView data={kpiRegistry} />}
              {activeView === 'gatekeeper' && <GatekeeperView fixtures={fixtures} />}
              {activeView === 'dryrun' && dryRun && <DryRunSchemaView data={dryRun} />}
              {activeView === 'sandbox' && sandbox && <SandboxDashboardView data={sandbox} />}
            </>
          )}
        </main>
      </div>
    </div>
  );
}

