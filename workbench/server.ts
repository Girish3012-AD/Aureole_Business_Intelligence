import express from 'express';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { parseCsvObjects, parseMermaidErd } from './src/lib/parsers.ts';
import { scanDatasetPayload } from './src/lib/gatekeeper.ts';
import { readRepoTextSafe } from './src/lib/repoPath.ts';
import type {
  DefectRecord,
  DryRunPayload,
  GatekeeperFixture,
  KpiRegistryPayload,
  OverviewPayload,
  SandboxPayload,
} from './src/lib/types.ts';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const WORKBENCH_DIR = __dirname;
const REPO_ROOT = path.resolve(WORKBENCH_DIR, '..');

async function readTextSafe(relPath: string): Promise<string> {
  return readRepoTextSafe(REPO_ROOT, relPath);
}

function buildOverviewData(): OverviewPayload {
  return {
    lastUpdated: '2026-12-05 (Batch 4 Slices 1–4 Closed — DEC-024 / DEC-025)',
    pilotTarget: 'Aureole Process Equipment Pvt. Ltd. (CR-01 / APE) — Service Operations, Warranty & AMC Analytics',
    track1Summary: {
      mcConfirmed: 0,
      mcTotal: 6,
      approvedRequirements: 0,
      totalRequirements: 52,
      approvedKpis: 0,
      totalKpis: 9,
      realFilesReceived: 0,
      stage3bStatus: 'BLOCKED',
      stage5Status: 'NOT STARTED',
      baseTables: 14,
      totalColumns: 130,
      views: 2,
      triggers: 4,
      pgValidationGroups: '17/17 PASS',
    },
    stages: [
      {
        stage: 'Stage 1',
        name: 'Research & Business Understanding',
        status: 'COMPLETE',
        prerequisitesMet: 'Yes',
        summary: 'Public/registry baseline + Batch 1 simulated personas (E4); verbatim 6/6 Research Pack recovered.',
      },
      {
        stage: 'Stage 2',
        name: 'Data Inventory & Readiness Assessment',
        status: 'COMPLETE',
        prerequisitesMet: 'Yes',
        summary: '30 sources catalogued (SRC-01–30), 174 field requirements, 91/91 Batch 3 QA PASS; 0 internal files received.',
      },
      {
        stage: 'Stage 3A',
        name: 'Minimum Viable Database Architecture (PROPOSED)',
        status: 'COMPLETE (TECHNICAL PASS)',
        prerequisitesMet: 'Yes (Workstream A)',
        summary: 'PostgreSQL 16.14 isolated validation PASS (14 tables, 130 cols, 16 FKs, 2 views, 4 triggers, 17/17 test groups).',
      },
      {
        stage: 'Stage 3B',
        name: 'Management Validation & Schema Finalisation',
        status: 'BLOCKED',
        prerequisitesMet: 'No (1/10 MET)',
        summary: 'Walkthrough & onboarding package ready; blocked on MC-01–MC-06 written confirmation and anonymised PM01/PM04/PM05/PM06 release.',
      },
      {
        stage: 'Stage 4',
        name: 'Data Engineering & ETL Pipeline',
        status: 'NOT STARTED',
        prerequisitesMet: 'No',
        summary: 'Blocked on Stage 3B sign-off and MC-03 source systems; Batch 4 Slices 2–3 prepared staging DDL & PII gatekeeper only.',
      },
      {
        stage: 'Stage 5',
        name: 'Business Intelligence & Dashboards',
        status: 'NOT STARTED',
        prerequisitesMet: 'No',
        summary: 'Blocked on curated Stage 4 data and MC-02/MC-04 KPI sign-off; Slice 4 delivered pre-validation KPI specs only (0/9 approved).',
      },
      {
        stage: 'Stage 6',
        name: 'Advanced Analytics & Data Science',
        status: 'NOT STARTED',
        prerequisitesMet: 'No',
        summary: 'Blocked on linked historical data; PM14 PLC telemetry explicitly deferred per DEC-006.',
      },
      {
        stage: 'Stage 7',
        name: 'Business Impact & Pilot Validation',
        status: 'NOT STARTED',
        prerequisitesMet: 'No',
        summary: 'Blocked on Stage 5/6 deployment and MC-05 Sponsor evaluation.',
      },
      {
        stage: 'Stage 8–9',
        name: 'Executive Presentation & Group Expansion',
        status: 'NOT STARTED',
        prerequisitesMet: 'No',
        summary: 'Blocked on APE pilot validation and MC-01 entity boundaries (APT, MAH, disputed entities excluded).',
      },
    ],
    confirmations: [
      {
        id: 'MC-01',
        topic: 'Group Legal-Entity Ownership & Isolation Boundaries',
        scope: 'APE vs APT, MAH, Adyukta Foods, Mackea Protech, Horus International',
        provisionalOwner: 'Group Managing Director / Company Secretary',
        status: 'PENDING MANAGEMENT RESPONSE',
        businessReason:
          'Public MCA/web research tied Adyukta Foods to an external proprietor while Mackea Protech and Horus International are absent from aureolegroup.com. Mixing non-APE entities violates CP-04.',
        requiredEvidence:
          'Written corporate entity schedule classifying included vs excluded entities and confirming APE-only Pilot #1 filtering (ANON-05).',
      },
      {
        id: 'MC-02',
        topic: 'APE AMC Programme & Service-Call Logging Rules',
        scope: 'APE Operations & Service',
        provisionalOwner: 'APE Operations Head / Service Head',
        status: 'PENDING MANAGEMENT RESPONSE',
        businessReason:
          'Zero internal evidence exists for APE ticketing workflow, repeat-visit window (BA-05), header vs line cost precedence (BA-07), warranty start trigger (BA-03), or AMC cancellation tokens.',
        requiredEvidence:
          'Written operational responses confirming or amending proposed ref_* lookup seeds, SLA calendar rules (OQ-15), and PM06 header cost recording.',
      },
      {
        id: 'MC-03',
        topic: 'Accounting, ERP & Operational Software Systems (T01–T07)',
        scope: 'Group Finance / IT / APE',
        provisionalOwner: 'Group Finance / Accounts Lead / IT Lead',
        status: 'PENDING MANAGEMENT RESPONSE',
        businessReason:
          'Staging parsers, timestamp normalization, and Stage 4 ETL connectors depend directly on real source software tools and export formats.',
        requiredEvidence:
          'Written source-system inventory for PM01, PM05, PM06, and documentary PM04 confirming CSV/XLSX/document export feasibility.',
      },
      {
        id: 'MC-04',
        topic: 'APE Pilot #1 Mandate & 4 Mandatory MTBF Criteria',
        scope: 'MD / APE Leadership',
        provisionalOwner: 'Group Managing Director / APE Leadership',
        status: 'PENDING MANAGEMENT RESPONSE',
        businessReason:
          'Formal executive charter is required before requesting operational extracts, and REQ-KPI-03 (MTBF) has a hard block until all 4 criteria (OQ-07..OQ-10) are defined.',
        requiredEvidence:
          'Signed executive charter designating APE Service Operations as Pilot #1 and written sign-off on all four MTBF definition criteria.',
      },
      {
        id: 'MC-05',
        topic: 'Named Internal Management Sponsor',
        scope: 'Group Executive',
        provisionalOwner: 'Group Managing Director',
        status: 'PENDING MANAGEMENT RESPONSE',
        businessReason:
          'Stage 3B readiness and Schema Change Requests (SCR) require an accountable executive sponsor to resolve cross-functional data blockers and sign off KPI definitions.',
        requiredEvidence:
          'Written confirmation naming the internal Management Sponsor, title, and escalation channel.',
      },
      {
        id: 'MC-06',
        topic: 'Authorised Data Owner & Anonymised Extract Release Authority',
        scope: 'Legal / Ops / Data Owner',
        provisionalOwner: 'Group Managing Director / Legal / APE Operations Head',
        status: 'PENDING MANAGEMENT RESPONSE',
        businessReason:
          'Controls CP-01 and CP-02 prohibit extracting or ingesting any internal file without written Data Owner release and offline PII scrubbing (CUST_*, ENG_*).',
        requiredEvidence:
          'Signed Data Governance & Anonymisation Checklist designating Data Owner(s), secure transfer channel, and written mc06_release_ref for initial 20–50 row samples.',
      },
    ],
    batch4Slices: [
      {
        slice: 'Slice 1',
        title: 'Project Management & Governance Synchronisation',
        decision: 'DEC-021 (Closed 2026-12-03)',
        status: 'ACCEPTED & CLOSED',
        verification: '139/139 PM QA PASS (later expanded to 178/178), 91/91 Batch 3 QA PASS, 208/208 baseline hashes intact.',
      },
      {
        slice: 'Slice 2',
        title: 'PostgreSQL Staging & RBAC SQL Extensions (EXT-01/02)',
        decision: 'DEC-022 (Closed 2026-12-05)',
        status: 'ACCEPTED & CLOSED',
        verification: 'Isolated PG 16.14 PASS: 14/14 matrix, 9/9 drift probes, 17/17 Stage 3A non-regression, 11/11 zero-count ACL invariants.',
      },
      {
        slice: 'Slice 3',
        title: 'Pre-Ingestion Export Receipt & PII Gatekeeper CLI',
        decision: 'DEC-023 (Closed 2026-12-05)',
        status: 'ACCEPTED & CLOSED',
        verification: 'AUD-01–07 & NEW-01–03 remediated, 62/62 pytest PASS, 17/17 CLI matrix PASS; PM11/PM12 rejected absent SCR.',
      },
      {
        slice: 'Slice 4',
        title: 'Pre-Validation KPI & Analytical Specification (REQ-KPI-01–09)',
        decision: 'DEC-024 / DEC-025 (Closed 2026-12-05)',
        status: 'ACCEPTED & CLOSED',
        verification: '148/148 Slice 4 QA PASS, 11/11 adversarial self-test PASS, 13/13 SQL contract blocks verified; 0/9 KPIs management-approved.',
      },
    ],
    governanceRules: [
      {
        code: 'MC-06 / CP-01',
        title: 'No Internal Data Without Authorisation',
        detail: 'Stage 3B remains BLOCKED until MC-01–MC-06 are confirmed and Data Owners release pre-anonymised PM01, PM04, PM05, and PM06 extracts.',
      },
      {
        code: 'DEC-023 / DEC-024',
        title: 'Pre-Validation KPI & BI Guard',
        detail: '0/9 KPIs are approved. REQ-KPI-03 (MTBF) has zero executable SQL, and REQ-KPI-09 (Spare Parts) stays disabled pending PM12 & SCR.',
      },
      {
        code: 'DEC-016',
        title: 'Strict Track 1 / Track 2 Isolation',
        detail: 'Never merge AureoleBI_Project_Handover (aureole_synth) synthetic data or illustrative ROI figures into Track 1 (ape_service).',
      },
      {
        code: 'CP-02 / CP-04',
        title: 'Mandatory Anonymisation & Entity Isolation',
        detail: 'Enforce APE-only records, surrogate keys (CUST_*, ENG_*), zero raw PII, and permanently retired SMAP-123 & SMAP-125.',
      },
    ],
  };
}

async function loadFixtures(): Promise<GatekeeperFixture[]> {
  const definitions: Array<Omit<GatekeeperFixture, 'content'>> = [
    {
      id: 'pm01_clean',
      label: 'PM01 Equipment Master — Clean Anonymised',
      datasetId: 'PM01',
      expectedOutcome: 'PASS_ZERO_PII',
      sourcePath: 'scripts/ingestion/fixtures/clean/PM01_BATCH_20261205_001_33554822.csv',
      description: 'Valid surrogate customer_id (CUST_*), allowed columns only, zero embedded PII, APE entity scope.',
    },
    {
      id: 'pm06_clean',
      label: 'PM06 Service Tickets — Clean Anonymised',
      datasetId: 'PM06',
      expectedOutcome: 'PASS_ZERO_PII',
      sourcePath: 'scripts/ingestion/fixtures/clean/PM06_BATCH_20261205_001_fcf49bd0.csv',
      description: 'Clean anonymised service ticket batch passing all ANON-01 through ANON-05 checks.',
    },
    {
      id: 'pm06_pii_email_mobile',
      label: 'DEF-025: PM06 Embedded Email & Mobile PII',
      datasetId: 'PM06',
      expectedOutcome: 'FAIL_PII_REJECTED',
      sourcePath: 'AureoleBI_Synthetic_Stage3B_DryRun/03_Adversarial_Datasets/PM06_SYNTHETIC_DEF025_email_mobile_pii.csv',
      description: 'Adversarial fixture injecting synthetic email and Indian mobile number inside resolution_summary.',
    },
    {
      id: 'pm06_pii_ids',
      label: 'DEF-026: PM06 Embedded PAN, GSTIN, Aadhaar & IFSC',
      datasetId: 'PM06',
      expectedOutcome: 'FAIL_PII_REJECTED',
      sourcePath: 'AureoleBI_Synthetic_Stage3B_DryRun/03_Adversarial_Datasets/PM06_SYNTHETIC_DEF026_ids_pii.csv',
      description: 'Adversarial fixture testing ANON-04 tax and financial identifier detection with AUD-07 redaction.',
    },
    {
      id: 'pm01_non_ape',
      label: 'DEF-029: PM01 Non-APE Entity Contamination',
      datasetId: 'PM01',
      expectedOutcome: 'FAIL_PII_REJECTED',
      sourcePath: 'AureoleBI_Synthetic_Stage3B_DryRun/03_Adversarial_Datasets/PM01_SYNTHETIC_DEF029_non_ape_entity.csv',
      description: 'Contains excluded sister/disputed entity references blocked by CP-04 / ANON-05.',
    },
    {
      id: 'pm11_unapproved',
      label: 'DEF-034: PM11 Unapproved Scope (No Active SCR)',
      datasetId: 'PM11',
      expectedOutcome: 'REJECTED_CONTRACT_OR_RECEIPT',
      sourcePath: 'AureoleBI_Synthetic_Stage3B_DryRun/03_Adversarial_Datasets/PM11_SYNTHETIC_DEF034_unapproved_pm11.csv',
      description: 'Optional Tier 2 dataset rejected with EXIT=3 because SCR_AUTHORIZATION_ENABLED=False.',
    },
  ];

  const loaded: GatekeeperFixture[] = [];
  for (const def of definitions) {
    try {
      const content = await readTextSafe(def.sourcePath);
      loaded.push({ ...def, content });
    } catch {
      // Skip if a fixture file is absent
    }
  }
  return loaded;
}

export async function createApp() {
  const app = express();
  app.use(express.json({ limit: '2mb' }));

  app.get('/api/health', (_req, res) => {
    res.json({
      status: 'ok',
      runtime: 'node',
      host: process.env.HOST || '127.0.0.1',
      port: Number(process.env.PORT) || 3000,
    });
  });

  app.get('/api/overview', (_req, res) => {
    res.json(buildOverviewData());
  });

  app.get('/api/track1/kpis', async (_req, res) => {
    try {
      const raw = await readTextSafe(
        '03_Database_Architecture/Documentation/Batch4_Slice4_KPI_Spec_Registry.json',
      );
      const data = JSON.parse(raw) as KpiRegistryPayload;
      res.json(data);
    } catch (err) {
      res.status(500).json({ error: err instanceof Error ? err.message : 'Failed to load KPI registry' });
    }
  });

  app.get('/api/track1/dryrun', async (_req, res) => {
    try {
      const [summaryRaw, defectCsv, erdMmd] = await Promise.all([
        readTextSafe(
          'AureoleBI_Synthetic_Stage3B_DryRun/07_Reports/AureoleBI_Synthetic_Stage3B_DryRun_Execution_Summary.json',
        ),
        readTextSafe('AureoleBI_Synthetic_Stage3B_DryRun/04_Defect_Register/Defect_Register.csv'),
        readTextSafe('03_Database_Architecture/ERD/Database_ERD.mmd'),
      ]);

      const summary = JSON.parse(summaryRaw);
      const defects = parseCsvObjects(defectCsv).map((r) => ({
        defect_id: r.defect_id ?? '',
        pm_source: r.pm_source ?? '',
        record_id: r.record_id ?? '',
        field: r.field ?? '',
        defect_category: r.defect_category ?? '',
        expected_layer: r.expected_layer ?? '',
        expected_outcome: r.expected_outcome ?? '',
        actual_outcome: r.actual_outcome ?? '',
        result: r.result ?? '',
        file: r.file ?? '',
        ext: r.ext ?? '',
      })) as DefectRecord[];

      const schema = parseMermaidErd(erdMmd);

      const payload: DryRunPayload = {
        classification: summary.classification,
        generatedAt: summary.generated_at,
        governanceState: summary.governance_state_preserved,
        pgBaseline: summary.pipeline_summary.pg_baseline,
        reconciliation: summary.pipeline_summary.reconciliation,
        defectsTotal: summary.pipeline_summary.defects_total,
        defectsPassed: summary.pipeline_summary.defects_passed,
        workflowSteps: summary.pipeline_summary.workflow_14_steps,
        assertions: summary.dryrun_assertions,
        repoQaRegressions: summary.repo_qa_regressions,
        defects,
        schema,
      };
      res.json(payload);
    } catch (err) {
      res.status(500).json({ error: err instanceof Error ? err.message : 'Failed to load dry run data' });
    }
  });

  app.get('/api/track1/gatekeeper/fixtures', async (_req, res) => {
    try {
      const fixtures = await loadFixtures();
      res.json({ fixtures });
    } catch (err) {
      res.status(500).json({ error: err instanceof Error ? err.message : 'Failed to load fixtures' });
    }
  });

  app.post('/api/track1/gatekeeper/scan', (req, res) => {
    const datasetId = typeof req.body?.datasetId === 'string' ? req.body.datasetId : '';
    const csvText = typeof req.body?.csvText === 'string' ? req.body.csvText : '';

    if (!datasetId.trim()) {
      res.status(400).json({ error: 'datasetId is required' });
      return;
    }

    const sha256 = crypto.createHash('sha256').update(csvText, 'utf-8').digest('hex');
    const result = scanDatasetPayload({ datasetId, csvText, sha256 });
    res.json(result);
  });

  app.get('/api/track2/sandbox', async (_req, res) => {
    try {
      const [kpiRaw, mlRaw, valRaw] = await Promise.all([
        readTextSafe('AureoleBI_Project_Handover/06_ANALYTICS/kpi/kpi_results.json'),
        readTextSafe('AureoleBI_Project_Handover/08_MACHINE_LEARNING/ml_resolution_time_results.json'),
        readTextSafe('AureoleBI_Project_Handover/05_DATA_ENGINEERING/validation/validation_summary.json'),
      ]);

      const payload: SandboxPayload = {
        banner: 'SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA',
        kpis: JSON.parse(kpiRaw),
        mlResults: JSON.parse(mlRaw),
        validationSummary: JSON.parse(valRaw),
      };
      res.json(payload);
    } catch (err) {
      res.status(500).json({ error: err instanceof Error ? err.message : 'Failed to load Track 2 sandbox data' });
    }
  });

  app.get('/sandbox/legacy-dashboard', async (_req, res) => {
    try {
      const html = await readTextSafe(
        'AureoleBI_Project_Handover/07_BI_AND_DASHBOARDS/management_dashboard.html',
      );
      res.type('html').send(html);
    } catch (err) {
      res.status(404).send(err instanceof Error ? err.message : 'Legacy dashboard not found');
    }
  });

  const isProd = process.env.NODE_ENV === 'production';
  if (isProd) {
    const distDir = path.resolve(WORKBENCH_DIR, 'dist');
    app.use(express.static(distDir));
    app.get('*', (_req, res) => {
      res.sendFile(path.join(distDir, 'index.html'));
    });
  } else {
    const { createServer: createViteServer } = await import('vite');
    const vite = await createViteServer({
      root: WORKBENCH_DIR,
      server: {
        middlewareMode: true,
        hmr: false,
      },
      appType: 'spa',
    });
    app.use(vite.middlewares);
  }

  return app;
}

async function startServer() {
  const app = await createApp();
  const host = process.env.HOST || '127.0.0.1';
  const port = Number(process.env.PORT) || 3000;
  app.listen(port, host, () => {
    console.log(`Aureole BI Workbench listening on http://${host}:${port}`);
  });
}

const isDirectEntry =
  process.argv[1] && path.resolve(process.argv[1]) === path.resolve(__filename);
if (isDirectEntry) {
  startServer().catch((err) => {
    console.error('Failed to start Aureole BI Workbench:', err);
    process.exit(1);
  });
}
