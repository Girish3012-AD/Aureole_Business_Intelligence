import express from 'express';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { parseCsvObjects, parseMarkdownTaskRegister, parseMermaidErd } from './src/lib/parsers.ts';
import { scanDatasetPayload } from './src/lib/gatekeeper.ts';
import { readRepoTextSafe } from './src/lib/repoPath.ts';
import type {
  DefectRecord,
  DemoCollectionPayload,
  DemoDefectCase,
  DryRunPayload,
  GatekeeperFixture,
  KpiRegistryPayload,
  OverviewPayload,
  PhaseCEtlStatus,
  ProductionDeliverableDoc,
  ProductionReadinessPayload,
  ProductionTestSuiteSummary,
  SandboxPayload,
} from './src/lib/types.ts';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const WORKBENCH_DIR = __dirname;
const REPO_ROOT = path.resolve(WORKBENCH_DIR, '..');

async function readTextSafe(relPath: string): Promise<string> {
  return readRepoTextSafe(REPO_ROOT, relPath);
}

async function tryReadTextSafe(relPath: string): Promise<string | null> {
  try {
    return await readRepoTextSafe(REPO_ROOT, relPath);
  } catch {
    return null;
  }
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

  app.get('/api/production-readiness', async (_req, res) => {
    try {
      const docDefs: Array<{ id: string; title: string; filename: string; relPath: string }> = [
        {
          id: 'master_plan',
          title: 'Master Production Completion Plan',
          filename: 'PRODUCTION_READINESS_MASTER_PLAN.md',
          relPath: '00_Project_Management/Production_Readiness/PRODUCTION_READINESS_MASTER_PLAN.md',
        },
        {
          id: 'task_register',
          title: 'Master Task Register (25 Tasks)',
          filename: 'PRODUCTION_TASK_REGISTER.md',
          relPath: '00_Project_Management/Production_Readiness/PRODUCTION_TASK_REGISTER.md',
        },
        {
          id: 'architecture',
          title: 'Production Architecture & RBAC',
          filename: 'PRODUCTION_ARCHITECTURE.md',
          relPath: '00_Project_Management/Production_Readiness/PRODUCTION_ARCHITECTURE.md',
        },
        {
          id: 'test_evidence',
          title: 'Independent Test Evidence Matrix',
          filename: 'PRODUCTION_TEST_EVIDENCE.md',
          relPath: '00_Project_Management/Production_Readiness/PRODUCTION_TEST_EVIDENCE.md',
        },
        {
          id: 'runbook',
          title: 'Deployment, Backup & Rollback Runbook',
          filename: 'PRODUCTION_DEPLOYMENT_RUNBOOK.md',
          relPath: '00_Project_Management/Production_Readiness/PRODUCTION_DEPLOYMENT_RUNBOOK.md',
        },
        {
          id: 'risk_register',
          title: 'Production Risk & Blocker Register',
          filename: 'PRODUCTION_RISK_REGISTER.md',
          relPath: '00_Project_Management/Production_Readiness/PRODUCTION_RISK_REGISTER.md',
        },
        {
          id: 'golive_checklist',
          title: 'Go-Live & Handover Checklist',
          filename: 'PRODUCTION_GO_LIVE_CHECKLIST.md',
          relPath: '00_Project_Management/Production_Readiness/PRODUCTION_GO_LIVE_CHECKLIST.md',
        },
        {
          id: 'ba_exec_package',
          title: 'BA-001..006 Management Approval Execution Package',
          filename: '08_BA001_to_BA006_Management_Approval_Execution_Package.md',
          relPath:
            '00_Project_Management/Business_Acceptance/08_BA001_to_BA006_Management_Approval_Execution_Package.md',
        },
        {
          id: 'ba_t1007_report',
          title: 'T1-007 Management Approval Report (MC-01..06)',
          filename: '01_T1_007_Management_Approval_Package_and_Report.md',
          relPath:
            '00_Project_Management/Business_Acceptance/01_T1_007_Management_Approval_Package_and_Report.md',
        },
        {
          id: 'ba_intake_report',
          title: 'Phase 3 Real-Data Intake Specs (PM01/04/05/06)',
          filename: '02_Real_Data_Validation_and_Intake_Report.md',
          relPath:
            '00_Project_Management/Business_Acceptance/02_Real_Data_Validation_and_Intake_Report.md',
        },
        {
          id: 'ba_golive_register',
          title: 'Final Go-Live Report & BA-001..014 Register',
          filename: '07_Final_Production_Go_Live_Report_and_BA_Register.md',
          relPath:
            '00_Project_Management/Business_Acceptance/07_Final_Production_Go_Live_Report_and_BA_Register.md',
        },
      ];

      const deliverables: ProductionDeliverableDoc[] = await Promise.all(
        docDefs.map(async (d) => ({
          id: d.id,
          title: d.title,
          filename: d.filename,
          content: await readTextSafe(d.relPath),
        })),
      );

      const taskRegisterDoc = deliverables.find((d) => d.id === 'task_register');
      const tasks = parseMarkdownTaskRegister(taskRegisterDoc?.content ?? '');

      const testSuites: ProductionTestSuiteSummary[] = [
        {
          suiteId: 'TS-01',
          name: 'Track 1 Pre-Ingestion Gatekeeper & Authorized Mode Suite',
          track: 'Track 1',
          command: 'python3 -m pytest scripts/ingestion/tests/test_gatekeeper_cli.py -q',
          passed: 63,
          failed: 0,
          status: 'PASS',
          summary: '63/63 PASS (ANON-01..05, CP-01..04, AUD-01..07, CF-07/CF-09 STAGE3B_AUTHORIZED + signed MC-06 registry)',
        },
        {
          suiteId: 'TS-02',
          name: 'Track 1 Stage 3B Normalizer, Profiler, Archiver & Topological ETL Loader',
          track: 'Track 1',
          command: 'python3 -m pytest scripts/ingestion/tests/test_stage3b_pipeline.py -q',
          passed: 4,
          failed: 0,
          status: 'PASS',
          summary: '4/4 PASS (CF-08 case-folded collision detection, CF-01/03 VARCHAR(20) ceilings, CF-05 routing policies, mode 0444 archive & mass balance)',
        },
        {
          suiteId: 'TS-03',
          name: 'Track 1 & Shared Operations Tooling Suite (Deploy, Backup, Scheduler, Rollback)',
          track: 'Shared / Ops',
          command: 'python3 -m pytest scripts/ops/tests/test_ops_tooling.py -q',
          passed: 3,
          failed: 0,
          status: 'PASS',
          summary: '3/3 PASS (SHA-256 DDL pre-flight verifier, cryptographic snapshot backup/restore lifecycle, scheduled runner lockfile & batch rollback)',
        },
        {
          suiteId: 'TS-04',
          name: 'Track 1 Project Management & Governance Cross-Document Consistency',
          track: 'Track 1',
          command: 'python3 scripts/qa/validate_pm_consistency.py --no-com',
          passed: 128,
          failed: 0,
          status: 'PASS',
          summary: '128/128 PASS (Stage 3B BLOCKED, 0/6 MCs confirmed, 0/52 reqs approved, 0/9 KPIs approved, dynamic REPO_ROOT portability)',
        },
        {
          suiteId: 'TS-05',
          name: 'Track 1 Batch 3 Data Dictionary, DDL & Mapping Parity',
          track: 'Track 1',
          command: 'python3 scripts/qa/validate_batch3_remediation.py',
          passed: 91,
          failed: 0,
          status: 'PASS',
          summary: '91/91 PASS (14 tables, 130 columns, 16 FKs, 2 views, 4 triggers, 174 SMAP rows, retired SMAP-123/125)',
        },
        {
          suiteId: 'TS-06',
          name: 'Track 1 Slice 4 KPI Registry, 11 Adversarial Probes & 11 Baseline SHA-256 Locks',
          track: 'Track 1',
          command: 'python3 scripts/qa/validate_slice4_kpi_spec.py --self-test',
          passed: 254,
          failed: 0,
          status: 'PASS',
          summary: '243/243 checks + 11/11 adversarial probes PASS; all 11 protected baseline files verified byte-for-byte intact',
        },
        {
          suiteId: 'TS-07',
          name: 'Track 1 Curated BI Views (D-06/D-04), Production KPI SQL Contracts & Power BI Spec',
          track: 'Track 1',
          command: 'python3 scripts/qa/verify_bi_reconciliation.py',
          passed: 30,
          failed: 0,
          status: 'PASS',
          summary: '30/30 PASS (4 non-PII curated BI views granted to ape_bi_reader, Q-KPI-01..08-PROD contracts, REQ-KPI-03 zero SQL, 4-page Power BI spec)',
        },
        {
          suiteId: 'TS-08',
          name: 'Track 2 Synthetic Sandbox Full Regression, Staging Persistence & ML Validation',
          track: 'Track 2',
          command: 'python3 -m unittest discover -s AureoleBI_Project_Handover/11_TESTING_AND_VALIDATION -p "test_*.py" -v',
          passed: 18,
          failed: 0,
          status: 'PASS',
          summary: '18/18 PASS (REQ-19 staging CSV persistence, PostgreSQL KPI query portability, regularized GB MAE 9.72 <= priority baseline 9.72 + 5-fold CV CI)',
        },
        {
          suiteId: 'TS-09',
          name: 'Shared Web Workbench TypeScript Unit Suite (Gatekeeper & Parsers)',
          track: 'Shared / Web',
          command: 'npx --yes tsx --test src/lib/gatekeeper.test.ts src/lib/parsers.test.ts',
          passed: 8,
          failed: 0,
          status: 'PASS',
          summary: '8/8 PASS (RFC-4180 CSV parser, Mermaid ERD parser, INR formatter, Task Register markdown parser, browser PII Gatekeeper)',
        },
      ];

      const totalAutomatedChecks = testSuites.reduce((sum, s) => sum + s.passed + s.failed, 0);
      const passedAutomatedChecks = testSuites.reduce((sum, s) => sum + s.passed, 0);
      const verifiedTasks = tasks.filter((t) => t.status === 'VERIFIED' || t.status === 'CLOSED').length;
      const blockedExternalTasks = tasks.filter((t) => t.status === 'BLOCKED').length;

      const payload: ProductionReadinessPayload = {
        generatedAt: '2026-12-07T00:00:00Z',
        summary: {
          totalTasks: tasks.length,
          verifiedTasks,
          blockedExternalTasks,
          totalAutomatedChecks,
          passedAutomatedChecks,
          baselineHashesVerified: '11/11 PASS',
        },
        tasks,
        testSuites,
        deliverables,
      };
      res.json(payload);
    } catch (err) {
      res.status(500).json({
        error: err instanceof Error ? err.message : 'Failed to load production readiness data',
      });
    }
  });

  app.get('/api/demo-collection', async (_req, res) => {
    try {
      const demoDocDefs: Array<{ id: string; title: string; filename: string; relPath: string }> = [
        {
          id: 'dataset_dictionary',
          title: 'Synthetic Dataset Dictionary',
          filename: '01_Synthetic_Dataset_Dictionary.md',
          relPath: '04_Independent_Demo_Platform/05_Documentation_and_Reports/01_Synthetic_Dataset_Dictionary.md',
        },
        {
          id: 'business_rules',
          title: 'Demo Business Rules Register',
          filename: '02_Independent_Demo_Business_Rules_Register.md',
          relPath: '04_Independent_Demo_Platform/05_Documentation_and_Reports/02_Independent_Demo_Business_Rules_Register.md',
        },
        {
          id: 'execution_report',
          title: 'Data Collection Execution Report',
          filename: '03_Data_Collection_Execution_Report.md',
          relPath: '04_Independent_Demo_Platform/05_Documentation_and_Reports/03_Data_Collection_Execution_Report.md',
        },
        {
          id: 'test_evidence',
          title: 'Automated Test Evidence',
          filename: '04_Automated_Test_Evidence.md',
          relPath: '04_Independent_Demo_Platform/05_Documentation_and_Reports/04_Automated_Test_Evidence.md',
        },
        {
          id: 'phase_c_mapping',
          title: 'Phase C: Dataset-to-DB Mapping',
          filename: '01_Dataset_to_Database_Mapping.md',
          relPath: '04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/01_Dataset_to_Database_Mapping.md',
        },
        {
          id: 'phase_c_batches',
          title: 'Phase C: Batch Execution Log',
          filename: '02_Batch_Execution_and_Lifecycle_Log.md',
          relPath: '04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/02_Batch_Execution_and_Lifecycle_Log.md',
        },
        {
          id: 'phase_c_quarantine',
          title: 'Phase C: Quarantine & DQ Report',
          filename: '03_Quarantine_and_Data_Quality_Report.md',
          relPath: '04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/03_Quarantine_and_Data_Quality_Report.md',
        },
        {
          id: 'phase_c_mass_balance',
          title: 'Phase C: Reconciliation & Idempotency',
          filename: '04_Mass_Balance_and_Idempotency_Report.md',
          relPath: '04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/04_Mass_Balance_and_Idempotency_Report.md',
        },
        {
          id: 'phase_c_kpis',
          title: 'Phase C: KPI Reconciliation Report',
          filename: '05_KPI_Execution_and_Reconciliation_Report.md',
          relPath: '04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/05_KPI_Execution_and_Reconciliation_Report.md',
        },
        {
          id: 'phase_c_test_evidence',
          title: 'Phase C: Automated Test Evidence',
          filename: '06_Automated_Test_Evidence.md',
          relPath: '04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/06_Automated_Test_Evidence.md',
        },
        {
          id: 'phase_c_completion',
          title: 'Phase C: Completion Report',
          filename: '07_Phase_C_Completion_Report.md',
          relPath: '04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/07_Phase_C_Completion_Report.md',
        },
      ];

      const [
        summaryRaw,
        registryRaw,
        verifyRaw,
        defectsCsv,
        phaseCBatchRaw,
        phaseCMbRaw,
        phaseCKpiRaw,
        ...docContents
      ] = await Promise.all([
        readTextSafe('04_Independent_Demo_Platform/03_Manifests/Collection_Summary.json'),
        readTextSafe('04_Independent_Demo_Platform/04_Demo_Registry/independent_demo_registry.json'),
        readTextSafe('04_Independent_Demo_Platform/03_Manifests/Verification_Results.json'),
        readTextSafe('04_Independent_Demo_Platform/02_Adversarial_Datasets/Adversarial_Defect_Register.csv'),
        tryReadTextSafe('04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/02_Batch_Execution_and_Lifecycle_Log.json'),
        tryReadTextSafe('04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/04_Mass_Balance_and_Idempotency_Report.json'),
        tryReadTextSafe('04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/05_KPI_Execution_and_Reconciliation_Report.json'),
        ...demoDocDefs.map((d) => tryReadTextSafe(d.relPath)),
      ]);

      const defects = parseCsvObjects(defectsCsv).map((r) => ({
        defect_id: r.defect_id ?? '',
        dataset_id: r.dataset_id ?? '',
        record_key: r.record_key ?? '',
        field: r.field ?? '',
        defect_category: r.defect_category ?? '',
        expected_layer: r.expected_layer ?? '',
        expected_outcome: r.expected_outcome ?? '',
        expected_rule_code: r.expected_rule_code ?? '',
      })) as DemoDefectCase[];

      const documents: ProductionDeliverableDoc[] = demoDocDefs.flatMap((d, idx) => {
        const content = docContents[idx];
        return content !== null
          ? [{ id: d.id, title: d.title, filename: d.filename, content }]
          : [];
      });

      let phaseCEtl: PhaseCEtlStatus | null = null;
      if (phaseCBatchRaw && phaseCMbRaw && phaseCKpiRaw) {
        const bJson = JSON.parse(phaseCBatchRaw) as {
          database_environment?: { pg_version?: string; identical_rerun_verified?: boolean };
          pg_table_counts?: Record<string, number>;
          rbac_bi_reader_denials?: Record<string, boolean>;
        };
        const mbJson = JSON.parse(phaseCMbRaw) as {
          mass_balance_summary?: PhaseCEtlStatus['mass_balance_summary'];
          idempotency_checks?: {
            exact_duplicate_rerun?: { batch_status?: string };
            selective_delta_update?: { outcome?: { updated_count?: number } };
            unchanged_reupsert?: { unchanged_idempotent_count?: number };
            rollback_drill?: { pg_status?: string };
          };
        };
        const kpiJson = JSON.parse(phaseCKpiRaw) as {
          management_approved_kpis?: number;
          scr_authorization_enabled?: boolean;
          kpi_reconciliation?: { total_checks?: number; passed_checks?: number; failed_checks?: number };
        };
        phaseCEtl = {
          pg_version: bJson.database_environment?.pg_version ?? 'PostgreSQL 16.14',
          identical_rerun_verified: Boolean(bJson.database_environment?.identical_rerun_verified),
          management_approved_kpis: Number(kpiJson.management_approved_kpis ?? 0),
          scr_authorization_enabled: Boolean(kpiJson.scr_authorization_enabled),
          pg_table_counts: bJson.pg_table_counts ?? {},
          rbac_bi_reader_denials: bJson.rbac_bi_reader_denials ?? {},
          mass_balance_summary: mbJson.mass_balance_summary ?? [],
          idempotency_checks: {
            exact_duplicate_status: mbJson.idempotency_checks?.exact_duplicate_rerun?.batch_status ?? 'UNKNOWN',
            selective_delta_updated: Number(mbJson.idempotency_checks?.selective_delta_update?.outcome?.updated_count ?? 0),
            unchanged_reupsert_count: Number(mbJson.idempotency_checks?.unchanged_reupsert?.unchanged_idempotent_count ?? 0),
            rollback_drill_pg_status: mbJson.idempotency_checks?.rollback_drill?.pg_status ?? 'UNKNOWN',
          },
          kpi_reconciliation: {
            total_checks: Number(kpiJson.kpi_reconciliation?.total_checks ?? 0),
            passed_checks: Number(kpiJson.kpi_reconciliation?.passed_checks ?? 0),
            failed_checks: Number(kpiJson.kpi_reconciliation?.failed_checks ?? 0),
          },
        };
      }

      const payload: DemoCollectionPayload = {
        summary: JSON.parse(summaryRaw),
        registry: JSON.parse(registryRaw),
        verification: JSON.parse(verifyRaw),
        defects,
        documents,
        phase_c_etl: phaseCEtl,
      };
      res.json(payload);
    } catch (err) {
      res.status(500).json({
        error: err instanceof Error ? err.message : 'Failed to load independent demo collection data',
      });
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
