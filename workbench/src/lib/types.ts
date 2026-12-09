export type TrackView =
  | 'governance'
  | 'readiness'
  | 'demo'
  | 'kpis'
  | 'gatekeeper'
  | 'dryrun'
  | 'sandbox';

export interface ManagementConfirmation {
  id: string;
  topic: string;
  scope: string;
  provisionalOwner: string;
  status: 'PENDING MANAGEMENT RESPONSE';
  businessReason: string;
  requiredEvidence: string;
}

export interface StageStatusItem {
  stage: string;
  name: string;
  status: 'COMPLETE' | 'COMPLETE (TECHNICAL PASS)' | 'BLOCKED' | 'NOT STARTED';
  prerequisitesMet: string;
  summary: string;
}

export interface Batch4SliceItem {
  slice: string;
  title: string;
  decision: string;
  status: string;
  verification: string;
}

export interface OverviewPayload {
  lastUpdated: string;
  pilotTarget: string;
  track1Summary: {
    mcConfirmed: number;
    mcTotal: number;
    approvedRequirements: number;
    totalRequirements: number;
    approvedKpis: number;
    totalKpis: number;
    realFilesReceived: number;
    stage3bStatus: string;
    stage5Status: string;
    baseTables: number;
    totalColumns: number;
    views: number;
    triggers: number;
    pgValidationGroups: string;
  };
  stages: StageStatusItem[];
  confirmations: ManagementConfirmation[];
  batch4Slices: Batch4SliceItem[];
  governanceRules: Array<{
    code: string;
    title: string;
    detail: string;
  }>;
}

export interface KpiSpecItem {
  kpi_id: string;
  name: string;
  priority: string;
  evidence_class: string;
  epistemic_status: string;
  business_purpose: string;
  entity_scope_and_grain: string;
  dependencies: Record<string, string[]>;
  traceability: {
    upstream_reqs: string[];
    fld_ids: string[];
    smap_ids: string[];
    source_ids: string[];
    vr_ids: string[];
    pg_tests: string[];
  };
  sql_contracts: string[];
  forbidden_logic_guards: string[];
  formula_coded_in_sql: boolean;
  calculation_methodology: string;
  blockers_and_unknowns: string[];
  validation_and_reconciliation: string;
  management_approval_requirements: string;
}

export interface KpiDiscrepancy {
  id: string;
  affected_kpis: string[];
  severity: 'HIGH' | 'MEDIUM' | 'LOW';
  summary: string;
  resolution: string;
}

export interface KpiRegistryPayload {
  metadata: {
    slice: string;
    authorization: string;
    track: string;
    spec_status: string;
    management_approved_kpis: number;
    total_kpis: number;
    retired_smap_ids_excluded: string[];
    excluded_track2_paths: string[];
    epistemic_status_tiers: string[];
  };
  discrepancies: KpiDiscrepancy[];
  kpis: KpiSpecItem[];
}

export interface DefectRecord {
  defect_id: string;
  pm_source: string;
  record_id: string;
  field: string;
  defect_category: string;
  expected_layer: string;
  expected_outcome: string;
  actual_outcome: string;
  result: string;
  file: string;
  ext: string;
}

export interface ErdColumn {
  type: string;
  name: string;
  keyType?: 'PK' | 'FK';
  note?: string;
}

export interface ErdTable {
  name: string;
  columns: ErdColumn[];
}

export interface ErdRelationship {
  from: string;
  to: string;
  label: string;
}

export interface DryRunPayload {
  classification: string;
  generatedAt: string;
  governanceState: Record<string, string | number>;
  pgBaseline: {
    pg_version: string;
    database: string;
    ape_service_tables: number;
    staging_tables: number;
    roles_created: string[];
    stage3a_suite_notices: string[];
  };
  reconciliation: {
    rollback_dryrun_clean: boolean;
    table_counts: Record<string, number>;
    v_equipment_amc_status: {
      total_units: number;
      overlapping_active_units: number;
    };
    v_ticket_cost_summary: {
      csv_source_total_inr: string;
      view_header_total_inr: string;
      view_effective_total_inr: string;
      delta_inr: string;
    };
    quarantine_counts_by_severity: Record<string, number>;
  };
  defectsTotal: number;
  defectsPassed: number;
  workflowSteps: Array<{
    step: number;
    name: string;
    status: string;
    details: string;
  }>;
  assertions: {
    total: number;
    passed: number;
    failed: number;
    checks: Array<{
      test: string;
      status: string;
      detail: string;
    }>;
  };
  repoQaRegressions: Record<
    string,
    {
      exit_code: number;
      passed: boolean;
      elapsed_sec: number;
      summary: string;
    }
  >;
  defects: DefectRecord[];
  schema: {
    tables: ErdTable[];
    relationships: ErdRelationship[];
  };
}

export interface GatekeeperFixture {
  id: string;
  label: string;
  datasetId: string;
  expectedOutcome: 'PASS_ZERO_PII' | 'FAIL_PII_REJECTED' | 'REJECTED_CONTRACT_OR_RECEIPT';
  sourcePath: string;
  description: string;
  content: string;
}

export interface GatekeeperFinding {
  ruleId: string;
  code: string;
  severity: 'CONTRACT_REJECT' | 'PII_BLOCK';
  rowNumber: number | null;
  field: string;
  message: string;
}

export interface GatekeeperScanResult {
  datasetId: string;
  outcome: 'PASS_ZERO_PII' | 'FAIL_PII_REJECTED' | 'REJECTED_CONTRACT_OR_RECEIPT';
  exitCode: 0 | 2 | 3;
  rowCount: number;
  columnCount: number;
  headers: string[];
  sha256: string;
  findings: GatekeeperFinding[];
  scannedAt: string;
}

export interface SandboxKpiEntry {
  requirement: string;
  sql: string;
  result: Array<Record<string, string | number | null>>;
  label: string;
}

export interface SandboxPayload {
  banner: string;
  kpis: Record<string, SandboxKpiEntry>;
  mlResults: {
    label: string;
    target: string;
    train_rows: number;
    test_rows: number;
    split: string;
    baseline_global_mean: { MAE: number };
    baseline_priority_mean: { MAE: number; R2: number };
    gradient_boosting: { MAE: number; R2: number; config?: string };
    gradient_boosting_unregularized_full_features?: { MAE: number; R2: number; config?: string };
    cross_validation_5fold_timeseries?: {
      priority_mean_cv_mae: number;
      regularized_gb_cv_mae: number;
      regularized_gb_cv_std: number;
      regularized_gb_cv_95ci_halfwidth: number;
    };
    decision: string;
    limitations: string[];
  };
  validationSummary: {
    business_rules: Record<string, boolean>;
    defect_log_vs_raw: Record<
      string,
      {
        dup_logged: number;
        dup_actual: number;
        missing_logged: number;
        logged_value_matches: string;
      }
    >;
  };
}

export interface ProductionTaskItem {
  taskId: string;
  track: string;
  phase: string;
  priority: string;
  description: string;
  filesAffected: string;
  requiredTests: string;
  status: string;
  approvalRequirement: string;
}

export interface ProductionDeliverableDoc {
  id: string;
  title: string;
  filename: string;
  content: string;
}

export interface ProductionTestSuiteSummary {
  suiteId: string;
  name: string;
  track: string;
  command: string;
  passed: number;
  failed: number;
  status: 'PASS' | 'FAIL';
  summary: string;
}

export interface ProductionReadinessPayload {
  generatedAt: string;
  summary: {
    totalTasks: number;
    verifiedTasks: number;
    blockedExternalTasks: number;
    totalAutomatedChecks: number;
    passedAutomatedChecks: number;
    baselineHashesVerified: string;
  };
  tasks: ProductionTaskItem[];
  testSuites: ProductionTestSuiteSummary[];
  deliverables: ProductionDeliverableDoc[];
}

export interface DemoDatasetSummary {
  dataset_id: string;
  name: string;
  tier: string;
  status: string;
  synthetic_label: string;
  record_counts: Record<string, number | number[]>;
  formats: string[];
  schema_version: string;
  generated_at_utc: string;
}

export interface DemoBundleEntry {
  dataset_id: string;
  batch_id: string;
  file_format: string;
  row_count: number;
  column_count: number;
  schema_version: string;
  generated_at_utc: string;
  synthetic_label: string;
  friendly_relpath: string;
  canonical_relpath: string;
  manifest_relpath: string;
  sha256_checksum: string;
  file_size_bytes: number;
  notes: string;
}

export interface DemoDefectCase {
  defect_id: string;
  dataset_id: string;
  record_key: string;
  field: string;
  defect_category: string;
  expected_layer: string;
  expected_outcome: string;
  expected_rule_code: string;
  actual_outcome?: string;
  passed?: boolean;
}

export interface DemoCollectionPayload {
  summary: {
    classification: string;
    synthetic_label: string;
    governance_mode: string;
    real_company_data_used: boolean;
    real_mc01_to_mc06_status: string;
    real_scr_status: string;
    schema_version: string;
    random_seed: number;
    generated_at_utc: string;
    demo_auth_ref: string;
    datasets: DemoDatasetSummary[];
    dataset_bundles: DemoBundleEntry[];
    adversarial_defect_count: number;
    manifest_file_count: number;
  };
  registry: {
    registry_mode: string;
    registry_version: string;
    real_company_data_permitted: boolean;
    real_mc01_to_mc06_status: string;
    real_scr_authorization_enabled: boolean;
    governance_note: string;
    demo_authorizations: Array<{
      demo_auth_ref: string;
      status: string;
      synthetic_only: boolean;
      real_company_data_permitted: boolean;
      target_entity_code: string;
      allowed_datasets: string[];
      demo_optional_datasets_enabled: boolean;
      isolated_from_real_scr: boolean;
      allowed_batches: string[];
      issued_at_utc: string;
    }>;
  };
  verification: {
    verified_at_utc: string;
    checksum_total: number;
    checksum_failures: string[];
    clean_bundles_total: number;
    clean_bundles_passed: number;
    isolation_checks_total: number;
    isolation_checks_passed: number;
    integrity_checks_total: number;
    integrity_checks_passed: number;
    adversarial_total: number;
    adversarial_passed: number;
    clean_gate_results: Array<{
      dataset_id: string;
      batch_id: string;
      file_format: string;
      exit_code: number;
      outcome: string;
      governance_mode: string;
      passed: boolean;
    }>;
    isolation_checks: Array<{ check: string; passed: boolean }>;
    integrity_checks: Array<{ check: string; passed: boolean }>;
    adversarial_results: Array<{
      defect_id: string;
      dataset_id: string;
      expected_layer: string;
      expected_outcome: string;
      actual_outcome: string;
      passed: boolean;
    }>;
    all_passed: boolean;
  };
  defects: DemoDefectCase[];
  documents: ProductionDeliverableDoc[];
  phase_c_etl?: PhaseCEtlStatus | null;
}

export interface PhaseCMassBalanceEntry {
  batch_id: string;
  dataset_id: string;
  batch_status: string;
  staging_batch_status: string;
  source_rows: number;
  loaded_inserted: number;
  loaded_updated: number;
  unchanged_idempotent: number;
  quarantined_rows: number;
  mass_balance_delta: number;
  skipped_idempotent: boolean;
}

export interface PhaseCEtlStatus {
  pg_version: string;
  identical_rerun_verified: boolean;
  management_approved_kpis: number;
  scr_authorization_enabled: boolean;
  pg_table_counts: Record<string, number>;
  rbac_bi_reader_denials: Record<string, boolean>;
  mass_balance_summary: PhaseCMassBalanceEntry[];
  idempotency_checks: {
    exact_duplicate_status: string;
    selective_delta_updated: number;
    unchanged_reupsert_count: number;
    rollback_drill_pg_status: string;
  };
  kpi_reconciliation: {
    total_checks: number;
    passed_checks: number;
    failed_checks: number;
  };
}
