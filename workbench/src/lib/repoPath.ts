import fs from 'node:fs/promises';
import path from 'node:path';

export const ALLOWED_READ_PREFIXES = [
  '00_Project_Management/Production_Readiness/',
  '00_Project_Management/Business_Acceptance/',
  '03_Database_Architecture/',
  '04_Independent_Demo_Platform/',
  'AureoleBI_Synthetic_Stage3B_DryRun/',
  'scripts/ingestion/fixtures/',
  'AureoleBI_Project_Handover/',
] as const;

function normalizePosix(relPath: string): string {
  return relPath.replace(/\\/g, '/').replace(/^\.\//, '');
}

/**
 * Validates that a relative path remains strictly inside `repoRoot` and targets
 * an explicitly permitted read-only artifact subtree (prevents prefix/traversal escapes).
 */
export function resolveSafeRepoPath(repoRoot: string, relPath: string): string {
  if (!relPath || relPath.includes('\0') || path.isAbsolute(relPath)) {
    throw new Error(`Invalid repository path: ${relPath}`);
  }

  const rootResolved = path.resolve(repoRoot);
  const fullPath = path.resolve(rootResolved, relPath);
  const relative = path.relative(rootResolved, fullPath);

  if (!relative || relative.startsWith('..') || path.isAbsolute(relative)) {
    throw new Error(`Path escapes workspace root: ${relPath}`);
  }

  const posixRel = normalizePosix(relative);
  const isAllowed = ALLOWED_READ_PREFIXES.some((prefix) => posixRel.startsWith(prefix));
  if (!isAllowed) {
    throw new Error(`Path is outside permitted read-only subtrees: ${posixRel}`);
  }

  return fullPath;
}

/**
 * Reads UTF-8 text from an explicitly allowlisted repository file after verifying realpath containment.
 */
export async function readRepoTextSafe(repoRoot: string, relPath: string): Promise<string> {
  const candidate = resolveSafeRepoPath(repoRoot, relPath);
  const [realRoot, realTarget] = await Promise.all([
    fs.realpath(repoRoot),
    fs.realpath(candidate),
  ]);
  const realRel = path.relative(realRoot, realTarget);
  if (!realRel || realRel.startsWith('..') || path.isAbsolute(realRel)) {
    throw new Error(`Symlink or junction target escapes workspace root: ${relPath}`);
  }
  return fs.readFile(realTarget, 'utf-8');
}
