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
});

test('blocks parent directory traversal and sibling prefix bypass attempts', () => {
  assert.throws(() => resolveSafeRepoPath(FAKE_ROOT, '../AureoleBI_secret/secret.txt'), /escapes/);
  assert.throws(() => resolveSafeRepoPath(FAKE_ROOT, '../../etc/passwd'), /escapes/);
  assert.throws(() => resolveSafeRepoPath(FAKE_ROOT, path.resolve('/etc/passwd')), /Invalid/);
  assert.throws(() => resolveSafeRepoPath(FAKE_ROOT, '.git/config'), /outside permitted/);
  assert.throws(() => resolveSafeRepoPath(FAKE_ROOT, '.env'), /outside permitted/);
  assert.throws(() => resolveSafeRepoPath(FAKE_ROOT, 'scripts/qa/validate_pm_consistency.py'), /outside permitted/);
});
