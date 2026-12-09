import test from 'node:test';
import assert from 'node:assert/strict';
import {
  formatInrCompact,
  parseCsvObjects,
  parseMarkdownTaskRegister,
  parseMermaidErd,
} from './parsers';

test('parses CSV objects with quoted commas and escaped quotes', () => {
  const csv = [
    'defect_id,field,notes',
    'DEF-002,"customer_name,phone_number","Quoted ""value"" kept"',
  ].join('\n');

  const records = parseCsvObjects(csv);
  assert.equal(records.length, 1);
  assert.equal(records[0].defect_id, 'DEF-002');
  assert.equal(records[0].field, 'customer_name,phone_number');
  assert.equal(records[0].notes, 'Quoted "value" kept');
});

test('parses Mermaid ERD tables, keys, notes, and relationships', () => {
  const mmd = `erDiagram
    customer_reference ||--o{ equipment_master : "owns / operates"
    equipment_master {
        varchar unit_id PK
        varchar customer_id FK
        date install_date "Nullable per ISS-3A-02"
    }`;

  const { tables, relationships } = parseMermaidErd(mmd);
  assert.equal(tables.length, 1);
  assert.equal(tables[0].name, 'equipment_master');
  assert.equal(tables[0].columns.length, 3);
  assert.equal(tables[0].columns[0].keyType, 'PK');
  assert.equal(tables[0].columns[2].note, 'Nullable per ISS-3A-02');
  assert.equal(relationships.length, 1);
  assert.equal(relationships[0].from, 'customer_reference');
  assert.equal(relationships[0].to, 'equipment_master');
});

test('formats INR figures compactly', () => {
  assert.equal(formatInrCompact(1929407500), 'INR 1.93B');
  assert.equal(formatInrCompact(43208390), 'INR 43.2M');
  assert.equal(formatInrCompact(5400), 'INR 5.4K');
});

test('parses markdown task register table rows cleanly', () => {
  const md = [
    '| Task ID | Track | Phase | Priority | Description & Audit Ref | Files Affected | Required Tests & Evidence | Status | Approval Requirement |',
    '|---|---|---|---|---|---|---|---|---|',
    '| **`T1-001`** | Track 1 | Phase 1 | **CRITICAL** | **`CF-07` Remediation** | `scripts/ingestion/contracts.py` | `pytest` (`PASS`) | **`VERIFIED`** | Engineering QA Sign-Off |',
    '| **`T1-007`** | Track 1 | Phase 2 | **BLOCKER** | **MC-01..MC-06** | `02_Data_Readiness/Batch4_MC_Confirmation_Register.md` | External sign-off | **`BLOCKED`** | **APE Management** |',
  ].join('\n');

  const tasks = parseMarkdownTaskRegister(md);
  assert.equal(tasks.length, 2);
  assert.equal(tasks[0].taskId, 'T1-001');
  assert.equal(tasks[0].priority, 'CRITICAL');
  assert.equal(tasks[0].status, 'VERIFIED');
  assert.equal(tasks[1].taskId, 'T1-007');
  assert.equal(tasks[1].status, 'BLOCKED');
});
