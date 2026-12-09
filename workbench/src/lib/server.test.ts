import test from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import type { AddressInfo } from 'node:net';
import { createApp } from '../../server.ts';

test('workbench Express endpoints serve repository artifacts and enforce guardrails', async () => {
  const prevEnv = process.env.NODE_ENV;
  process.env.NODE_ENV = 'production';
  const app = await createApp();
  const server = http.createServer(app);
  await new Promise<void>((resolve) => server.listen(0, '127.0.0.1', resolve));

  try {
    const { port } = server.address() as AddressInfo;
    const base = `http://127.0.0.1:${port}`;

    const health = await fetch(`${base}/api/health`);
    assert.equal(health.status, 200);
    const healthJson = (await health.json()) as { status: string; host: string };
    assert.equal(healthJson.status, 'ok');
    assert.equal(healthJson.host, '127.0.0.1');

    const overview = await fetch(`${base}/api/overview`);
    assert.equal(overview.status, 200);
    const overviewJson = (await overview.json()) as {
      track1Summary: { approvedKpis: number; mcConfirmed: number; stage3bStatus: string };
    };
    assert.equal(overviewJson.track1Summary.approvedKpis, 0);
    assert.equal(overviewJson.track1Summary.mcConfirmed, 0);
    assert.equal(overviewJson.track1Summary.stage3bStatus, 'BLOCKED');

    const kpis = await fetch(`${base}/api/track1/kpis`);
    assert.equal(kpis.status, 200);
    const kpisJson = (await kpis.json()) as {
      metadata: { management_approved_kpis: number };
      kpis: Array<{ kpi_id: string; formula_coded_in_sql: boolean }>;
    };
    assert.equal(kpisJson.metadata.management_approved_kpis, 0);
    assert.equal(kpisJson.kpis.length, 9);
    const mtbf = kpisJson.kpis.find((k) => k.kpi_id === 'REQ-KPI-03');
    assert.equal(mtbf?.formula_coded_in_sql, false);

    const dryrun = await fetch(`${base}/api/track1/dryrun`);
    assert.equal(dryrun.status, 200);
    const dryrunJson = (await dryrun.json()) as {
      defectsPassed: number;
      defects: unknown[];
      schema: { tables: unknown[] };
    };
    assert.equal(dryrunJson.defectsPassed, 41);
    assert.equal(dryrunJson.defects.length, 41);
    assert.equal(dryrunJson.schema.tables.length, 14);

    const fixtures = await fetch(`${base}/api/track1/gatekeeper/fixtures`);
    assert.equal(fixtures.status, 200);
    const fixturesJson = (await fixtures.json()) as {
      fixtures: Array<{ id: string; datasetId: string; expectedOutcome: string; content: string }>;
    };
    assert.equal(fixturesJson.fixtures.length, 6);

    for (const fx of fixturesJson.fixtures) {
      const scanRes = await fetch(`${base}/api/track1/gatekeeper/scan`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ datasetId: fx.datasetId, csvText: fx.content }),
      });
      assert.equal(scanRes.status, 200);
      const scanJson = (await scanRes.json()) as { outcome: string };
      assert.equal(scanJson.outcome, fx.expectedOutcome);
    }

    const sandbox = await fetch(`${base}/api/track2/sandbox`);
    assert.equal(sandbox.status, 200);
    const sandboxJson = (await sandbox.json()) as { banner: string; kpis: Record<string, unknown> };
    assert.match(sandboxJson.banner, /SYNTHETIC DEVELOPMENT DATA/);
    assert.equal(Object.keys(sandboxJson.kpis).length, 12);

    const legacy = await fetch(`${base}/sandbox/legacy-dashboard`);
    assert.equal(legacy.status, 200);

    const readiness = await fetch(`${base}/api/production-readiness`);
    assert.equal(readiness.status, 200);
    const readinessJson = (await readiness.json()) as {
      summary: {
        totalTasks: number;
        verifiedTasks: number;
        blockedExternalTasks: number;
        passedAutomatedChecks: number;
      };
      tasks: unknown[];
      testSuites: unknown[];
      deliverables: unknown[];
    };
    assert.equal(readinessJson.summary.totalTasks, 25);
    assert.equal(readinessJson.summary.verifiedTasks, 24);
    assert.equal(readinessJson.summary.blockedExternalTasks, 1);
    assert.equal(readinessJson.summary.passedAutomatedChecks, 599);
    assert.equal(readinessJson.tasks.length, 25);
    assert.equal(readinessJson.testSuites.length, 9);
    assert.equal(readinessJson.deliverables.length, 11);
  } finally {
    await new Promise<void>((resolve, reject) => server.close((err) => (err ? reject(err) : resolve())));
    if (prevEnv === undefined) {
      delete process.env.NODE_ENV;
    } else {
      process.env.NODE_ENV = prevEnv;
    }
  }
});
