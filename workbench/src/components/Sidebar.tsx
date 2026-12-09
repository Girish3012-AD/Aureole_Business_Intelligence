import {
  BarChart3,
  CheckCircle2,
  Database,
  FileCheck2,
  FlaskConical,
  Layers,
  Menu,
  ShieldCheck,
  X,
} from 'lucide-react';
import type { TrackView } from '../lib/types';

interface SidebarProps {
  activeView: TrackView;
  onSelectView: (view: TrackView) => void;
  mobileOpen: boolean;
  onCloseMobile: () => void;
}

interface NavItem {
  id: TrackView;
  label: string;
  caption: string;
  icon: typeof ShieldCheck;
}

const TRACK1_ITEMS: NavItem[] = [
  {
    id: 'governance',
    label: 'Governance & Readiness',
    caption: 'Stages 1–9 · MC-01–06',
    icon: FileCheck2,
  },
  {
    id: 'readiness',
    label: '100% Completion & Ops',
    caption: '25 Tasks · 9 Test Suites',
    icon: CheckCircle2,
  },
  {
    id: 'kpis',
    label: 'KPI Specifications',
    caption: '9 Specs · 0 Approved',
    icon: BarChart3,
  },
  {
    id: 'gatekeeper',
    label: 'PII Gatekeeper',
    caption: 'ANON-01–05 · CP-01–04',
    icon: ShieldCheck,
  },
  {
    id: 'dryrun',
    label: 'Dry Run & Schema',
    caption: '41 Defects · 14 Tables',
    icon: Database,
  },
];

const DEMO_ITEMS: NavItem[] = [
  {
    id: 'demo',
    label: 'Demo Data Collection',
    caption: '6 Datasets · SYNTHETIC',
    icon: Layers,
  },
];

const TRACK2_ITEMS: NavItem[] = [
  {
    id: 'sandbox',
    label: 'Synthetic Sandbox BI',
    caption: 'aureole_synth · K01–K12',
    icon: FlaskConical,
  },
];

export function Sidebar({
  activeView,
  onSelectView,
  mobileOpen,
  onCloseMobile,
}: SidebarProps) {
  const handleSelect = (view: TrackView) => {
    onSelectView(view);
    onCloseMobile();
  };

  const navContent = (
    <div className="flex h-full flex-col bg-white border-r border-slate-200">
      <div className="flex items-center justify-between px-5 h-16 border-b border-slate-200 shrink-0">
        <span className="text-base font-bold tracking-tight text-slate-900 whitespace-nowrap">
          Aureole BI
        </span>
        <button
          type="button"
          onClick={onCloseMobile}
          aria-label="Close navigation menu"
          className="lg:hidden p-2 rounded-md text-slate-500 hover:text-slate-900 hover:bg-slate-100"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      <nav aria-label="Workspace navigation" className="flex-1 overflow-y-auto px-3 py-5 space-y-6">
        <div>
          <p className="px-3 mb-2 text-xs font-semibold text-slate-500">
            Track 1 · Authoritative APE
          </p>
          <div className="space-y-1">
            {TRACK1_ITEMS.map((item) => {
              const Icon = item.icon;
              const isActive = activeView === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => handleSelect(item.id)}
                  aria-current={isActive ? 'page' : undefined}
                  className={`w-full flex items-start gap-3 px-3 py-2.5 rounded-lg text-left transition-colors ${
                    isActive
                      ? 'bg-blue-50 text-blue-800'
                      : 'text-slate-700 hover:bg-slate-100 hover:text-slate-900'
                  }`}
                >
                  <Icon
                    className={`w-4 h-4 mt-0.5 shrink-0 ${
                      isActive ? 'text-blue-700' : 'text-slate-400'
                    }`}
                    aria-hidden="true"
                  />
                  <span className="min-w-0">
                    <span className="block text-sm font-medium leading-tight truncate">
                      {item.label}
                    </span>
                    <span className="block text-xs text-slate-500 mt-0.5 truncate">
                      {item.caption}
                    </span>
                  </span>
                </button>
              );
            })}
          </div>
        </div>

        <div className="pt-4 border-t border-slate-200">
          <p className="px-3 mb-2 text-xs font-semibold text-amber-700">
            Independent Demo · SYNTHETIC
          </p>
          <div className="space-y-1">
            {DEMO_ITEMS.map((item) => {
              const Icon = item.icon;
              const isActive = activeView === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => handleSelect(item.id)}
                  aria-current={isActive ? 'page' : undefined}
                  className={`w-full flex items-start gap-3 px-3 py-2.5 rounded-lg text-left transition-colors ${
                    isActive
                      ? 'bg-amber-50 text-amber-800'
                      : 'text-slate-700 hover:bg-slate-100 hover:text-slate-900'
                  }`}
                >
                  <Icon
                    className={`w-4 h-4 mt-0.5 shrink-0 ${
                      isActive ? 'text-amber-700' : 'text-slate-400'
                    }`}
                    aria-hidden="true"
                  />
                  <span className="min-w-0">
                    <span className="block text-sm font-medium leading-tight truncate">
                      {item.label}
                    </span>
                    <span className="block text-xs text-slate-500 mt-0.5 truncate">
                      {item.caption}
                    </span>
                  </span>
                </button>
              );
            })}
          </div>
        </div>

        <div className="pt-4 border-t border-slate-200">
          <p className="px-3 mb-2 text-xs font-semibold text-red-700">
            Track 2 · Isolated Sandbox
          </p>
          <div className="space-y-1">
            {TRACK2_ITEMS.map((item) => {
              const Icon = item.icon;
              const isActive = activeView === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => handleSelect(item.id)}
                  aria-current={isActive ? 'page' : undefined}
                  className={`w-full flex items-start gap-3 px-3 py-2.5 rounded-lg text-left transition-colors ${
                    isActive
                      ? 'bg-red-50 text-red-800'
                      : 'text-slate-700 hover:bg-slate-100 hover:text-slate-900'
                  }`}
                >
                  <Icon
                    className={`w-4 h-4 mt-0.5 shrink-0 ${
                      isActive ? 'text-red-700' : 'text-slate-400'
                    }`}
                    aria-hidden="true"
                  />
                  <span className="min-w-0">
                    <span className="block text-sm font-medium leading-tight truncate">
                      {item.label}
                    </span>
                    <span className="block text-xs text-slate-500 mt-0.5 truncate">
                      {item.caption}
                    </span>
                  </span>
                </button>
              );
            })}
          </div>
        </div>
      </nav>

      <div className="p-4 border-t border-slate-200 text-xs text-slate-500 space-y-1 shrink-0">
        <p className="font-medium text-slate-700">Dual-Track Isolation (DEC-016)</p>
        <p>Track 1 & Track 2 remain strictly separated. 0 internal APE files received.</p>
      </div>
    </div>
  );

  return (
    <>
      <aside className="hidden lg:block w-64 shrink-0 h-screen sticky top-0">
        {navContent}
      </aside>

      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div
            className="fixed inset-0 bg-slate-900/40"
            onClick={onCloseMobile}
            aria-hidden="true"
          />
          <aside className="relative w-72 max-w-[85vw] h-full z-10">{navContent}</aside>
        </div>
      )}
    </>
  );
}

export function MobileMenuButton({ onOpen }: { onOpen: () => void }) {
  return (
    <button
      type="button"
      onClick={onOpen}
      aria-label="Open navigation menu"
      className="lg:hidden p-2 -ml-2 rounded-md text-slate-600 hover:text-slate-900 hover:bg-slate-100"
    >
      <Menu className="w-5 h-5" />
    </button>
  );
}
