import test from 'node:test';
import assert from 'node:assert/strict';
import { scanDatasetPayload } from './gatekeeper';

const DUMMY_HASH = '0'.repeat(64);

test('accepts clean anonymised PM01 payload with PASS_ZERO_PII (exit 0)', () => {
  const csv = [
    'unit_id,model_type,product_family,customer_id,region,state_or_country,install_date',
    'EQ_SYN_0001,AUTOCLAVE_H500,Sterilization,CUST_0001,West,Maharashtra,2024-03-15',
    'EQ_SYN_0002,PSG_250,Pure Steam,CUST_0002,South,Karnataka,',
  ].join('\n');

  const result = scanDatasetPayload({
    datasetId: 'PM01',
    csvText: csv,
    sha256: DUMMY_HASH,
  });

  assert.equal(result.outcome, 'PASS_ZERO_PII');
  assert.equal(result.exitCode, 0);
  assert.equal(result.rowCount, 2);
  assert.equal(result.findings.length, 0);
});

test('rejects unapproved PM11 and PM12 scope with REJECTED_CONTRACT_OR_RECEIPT (exit 3)', () => {
  for (const ds of ['PM11', 'PM12']) {
    const result = scanDatasetPayload({
      datasetId: ds,
      csvText: 'ticket_id,engineer_id\nTKT_001,ENG_001',
      sha256: DUMMY_HASH,
    });
    assert.equal(result.outcome, 'REJECTED_CONTRACT_OR_RECEIPT');
    assert.equal(result.exitCode, 3);
    assert.equal(result.findings[0]?.ruleId, 'CP-01');
  }
});

test('blocks forbidden PII headers and embedded email/mobile/PAN/GSTIN/Aadhaar/IFSC (exit 2)', () => {
  const csv = [
    'ticket_id,customer_name,engineer_id,resolution_summary',
    'TKT_001,Acme Labs,Rajesh Sharma,"Contact test@example.com or +91 9876543210 PAN ABCDE1234F GSTIN 27ABCDE1234F1Z5 IFSC HDFC0001234"',
  ].join('\n');

  const result = scanDatasetPayload({
    datasetId: 'PM06',
    csvText: csv,
    sha256: DUMMY_HASH,
  });

  assert.equal(result.outcome, 'FAIL_PII_REJECTED');
  assert.equal(result.exitCode, 2);

  const codes = new Set(result.findings.map((f) => f.code));
  assert.ok(codes.has('FORBIDDEN_PII_COLUMN'));
  assert.ok(codes.has('INVALID_ENGINEER_SURROGATE'));
  assert.ok(codes.has('EMBEDDED_EMAIL'));
  assert.ok(codes.has('EMBEDDED_INDIAN_MOBILE'));
  assert.ok(codes.has('EMBEDDED_PAN'));
  assert.ok(codes.has('EMBEDDED_GSTIN'));
  assert.ok(codes.has('EMBEDDED_IFSC'));

  // AUD-07 check: raw PII strings must never appear in finding messages
  const allMessages = result.findings.map((f) => f.message).join(' ');
  assert.ok(!allMessages.includes('test@example.com'));
  assert.ok(!allMessages.includes('ABCDE1234F'));
});

test('blocks non-APE entity contamination and missing PM01 customer_id surrogate', () => {
  const csv = [
    'unit_id,target_entity,region',
    'EQ_009,APT,Adyukta Foods plant',
  ].join('\n');

  const result = scanDatasetPayload({
    datasetId: 'PM01',
    csvText: csv,
    sha256: DUMMY_HASH,
  });

  assert.equal(result.outcome, 'FAIL_PII_REJECTED');
  const codes = new Set(result.findings.map((f) => f.code));
  assert.ok(codes.has('MISSING_REQUIRED_SURROGATE_COLUMN'));
  assert.ok(codes.has('NON_APE_ENTITY_CODE'));
  assert.ok(codes.has('NON_APE_ENTITY_REFERENCE'));
});
