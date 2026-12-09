import test from 'node:test';
import assert from 'node:assert/strict';
import path from 'node:path';
import { resolveSafeRepoPath } from './repoPath';

const FAKE_ROOT = path.resolve('/tmp/AureoleBI');

test('allows paths strictly within permitted read-only subtrees', () => {
  const resolved = resolveSafeRepoPath(
    FAKE_ROOT,
    '03_Database_Architecture/Documentation/Batch4_Slice4_KPI_Spec_Registry.json',
  );
  assert.equal(
    resolved,
    path.resolve(FAKE_ROOT, '03_Database_Architecture', 'Documentation', 'Batch4_Slice4_KPI_Spec_Registry.json'),
  );

  const prodTaskPath = resolveSafeRepoPath(
    FAKE_ROOT,
    '00_Project_Management/Production_Readiness/PRODUCTION_TASK_REGISTER.md',
  );
  assert.equal(
    prodTaskPath,
    path.resolve(FAKE_ROOT, '00_Project_Management', 'Production_Readiness', 'PRODUCTION_TASK_REGISTER.md'),
  );

  const baDocPath = resolveSafeRepoPath(
    FAKE_ROOT,
    '00_Project_Management/Business_Acceptance/08_BA001_to_BA006_Management_Approval_Execution_Package.md',
  );
  assert.equal(
    baDocPath,
    path.resolve(
      FAKE_ROOT,
      '00_Project_Management',
      'Business_Acceptance',
      '08_BA001_to_BA006_Management_Approval_Execution_Package.md',
    ),
  );

  const demoSummaryPath = resolveSafeRepoPath(
    FAKE_ROOT,
    '04_Independent_Demo_Platform/03_Manifests/Collection_Summary.json',
  );
  assert.equal(
    demoSummaryPath,
    path.resolve(FAKE_ROOT, '04_Independent_Demo_Platform', '03_Manifests', 'Collection_Summary.json'),
  );
});

test('blocks parent directory traversal and sibling prefix bypass attempts', () => {
  assert.throws(() => resolveSafeRepoPath(FAKE_ROOT, '../AureoleBI_secret/secret.txt'), /escapes/);
  assert.throws(() => resolveSafeRepoPath(FAKE_ROOT, '../../etc/passwd'), /escapes/);
  assert.throws(() => resolveSafeRepoPath(FAKE_ROOT, path.resolve('/etc/passwd')), /Invalid/);
  assert.throws(() => resolveSafeRepoPath(FAKE_ROOT, '.git/config'), /outside permitted/);
  assert.throws(() => resolveSafeRepoPath(FAKE_ROOT, '.env'), /outside permitted/);
  assert.throws(() => resolveSafeRepoPath(FAKE_ROOT, '00_Project_Management/Project_Status.md'), /outside permitted/);
  assert.throws(() => resolveSafeRepoPath(FAKE_ROOT, 'scripts/qa/validate_pm_consistency.py'), /outside permitted/);
});
