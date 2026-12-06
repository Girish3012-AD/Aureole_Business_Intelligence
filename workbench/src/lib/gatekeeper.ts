import { parseCsvRows } from './parsers.ts';
import type { GatekeeperFinding, GatekeeperScanResult } from './types.ts';

export const APPROVED_TRACK1_DATASETS = new Set(['PM01', 'PM04', 'PM05', 'PM06']);
export const OPTIONAL_SCR_DATASETS = new Set(['PM11', 'PM12']);
export const SCR_AUTHORIZATION_ENABLED = false;

export const FORBIDDEN_HEADER_KEYS = new Set([
  'customer_name',
  'company_name',
  'client_name',
  'client',
  'cust_name',
  'engineer_name',
  'technician_name',
  'contact_name',
  'contact_person',
  'employee_name',
  'email',
  'e_mail',
  'email_id',
  'email_address',
  'phone',
  'phone_no',
  'phone_number',
  'mobile',
  'mobile_no',
  'mobile_number',
  'telephone',
  'contact_number',
  'address',
  'street',
  'street_address',
  'pincode',
  'pin_code',
  'postal_code',
  'zip',
  'gst',
  'gstin',
  'gst_no',
  'pan',
  'pan_no',
  'pan_number',
  'aadhaar',
  'bank_account',
  'bank_account_no',
  'account_number',
  'ifsc',
  'payroll_id',
  'employee_id',
  'emp_id',
]);

const CUSTOMER_KEY_COLUMNS = new Set(['customer_id']);
const ENGINEER_KEY_COLUMNS = new Set(['engineer_id', 'assigned_engineer', 'technician_id']);
const ENTITY_COLUMNS = new Set(['entity', 'entity_code', 'target_entity_code', 'company_code', 'target_entity']);
const GEO_OR_TEXT_COLUMNS = new Set([
  'region',
  'state_or_country',
  'home_base_region',
  'resolution_summary',
  'exclusions_summary',
  'notes',
  'remarks',
  'location',
  'site_location',
]);

const CUSTOMER_SURROGATE_RE = /^CUST_[A-Za-z0-9_-]+$/;
const ENGINEER_SURROGATE_RE = /^ENG_[A-Za-z0-9_-]+$/;

const PII_VALUE_DETECTORS: Array<[string, string, RegExp]> = [
  ['ANON-04', 'EMBEDDED_EMAIL', /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/i],
  ['ANON-04', 'EMBEDDED_INDIAN_MOBILE', /(?<![0-9])(?:(?:\+91|91)[\s-]?)?[6-9][0-9]{9}(?![0-9])/],
  ['ANON-04', 'EMBEDDED_GSTIN', /(?<![A-Z0-9])[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z](?![A-Z0-9])/],
  ['ANON-04', 'EMBEDDED_PAN', /(?<![A-Z0-9])[A-Z]{5}[0-9]{4}[A-Z](?![A-Z0-9])/],
  [
    'ANON-04',
    'EMBEDDED_AADHAAR',
    /(?<![0-9])[2-9][0-9]{3}[\s-][0-9]{4}[\s-][0-9]{4}(?![0-9])|(?<![0-9])[2-9][0-9]{11}(?![0-9])/,
  ],
  ['ANON-04', 'EMBEDDED_IFSC', /(?<![A-Z0-9])[A-Z]{4}0[A-Z0-9]{6}(?![A-Z0-9])/],
];

const PINCODE_PII_RE = /(?<![0-9])[1-9][0-9]{5}(?![0-9])/;
const NON_APE_ENTITY_ACRONYM_RE = /(?<![A-Za-z0-9])(?:APT|MAH)(?![A-Za-z0-9])/;
const NON_APE_ENTITY_NAME_RE =
  /\b(?:AURAAZION|ADYUKTA(?:\s+FOODS)?|MACKEA(?:\s+PROTECH)?|HORUS(?:\s+INTERNATIONAL)?)\b/i;
const NEGATED_ENTITY_CONTEXT_RE =
  /\b(?:exclud(?:e|ed|es|ing)|not\s+includ|outside|prohibit|only\s+APE|non-?APE)\b/i;

function normalizeHeader(header: string): string {
  return header.trim().toLowerCase().replace(/[\s-]+/g, '_');
}

/**
 * Pure TypeScript port of the Batch 4 Slice 3 Pre-Ingestion Receipt & PII Gatekeeper
 * (`scripts/ingestion/contracts.py` & `pii_scanner.py`). Never echoes raw PII values.
 */
export function scanDatasetPayload(params: {
  datasetId: string;
  csvText: string;
  sha256: string;
}): GatekeeperScanResult {
  const datasetId = params.datasetId.trim().toUpperCase();
  const findings: GatekeeperFinding[] = [];
  const scannedAt = new Date().toISOString();

  // 1. Scope & Governance Gate (CP-01 / DEC-022)
  if (!APPROVED_TRACK1_DATASETS.has(datasetId)) {
    const isOptional = OPTIONAL_SCR_DATASETS.has(datasetId);
    findings.push({
      ruleId: 'CP-01',
      code: isOptional ? 'UNAPPROVED_DATASET_NO_GOVERNED_SCR' : 'UNAPPROVED_DATASET_SCOPE',
      severity: 'CONTRACT_REJECT',
      rowNumber: null,
      field: 'dataset_id',
      message: isOptional
        ? `'${datasetId}' is excluded under Track 1 Gate 3 (SCR_AUTHORIZATION_ENABLED=${String(SCR_AUTHORIZATION_ENABLED)}); formal Sponsor SCR is required.`
        : `'${datasetId}' is outside approved Track 1 pilot scope (PM01, PM04, PM05, PM06 only).`,
    });
    return {
      datasetId,
      outcome: 'REJECTED_CONTRACT_OR_RECEIPT',
      exitCode: 3,
      rowCount: 0,
      columnCount: 0,
      headers: [],
      sha256: params.sha256,
      findings,
      scannedAt,
    };
  }

  // 2. Structural NUL byte check (CP-02)
  if (params.csvText.includes('\u0000')) {
    findings.push({
      ruleId: 'CP-02',
      code: 'MALFORMED_CSV_NUL_BYTE',
      severity: 'PII_BLOCK',
      rowNumber: null,
      field: 'raw_bytes',
      message: 'Input contains NUL (0x00) byte; rejected under fail-closed file hygiene control.',
    });
    return {
      datasetId,
      outcome: 'FAIL_PII_REJECTED',
      exitCode: 2,
      rowCount: 0,
      columnCount: 0,
      headers: [],
      sha256: params.sha256,
      findings,
      scannedAt,
    };
  }

  const rows = parseCsvRows(params.csvText);
  if (rows.length === 0) {
    findings.push({
      ruleId: 'CP-02',
      code: 'EMPTY_PAYLOAD',
      severity: 'CONTRACT_REJECT',
      rowNumber: null,
      field: 'file',
      message: 'Payload is empty; provide a header row and at least one data row.',
    });
    return {
      datasetId,
      outcome: 'REJECTED_CONTRACT_OR_RECEIPT',
      exitCode: 3,
      rowCount: 0,
      columnCount: 0,
      headers: [],
      sha256: params.sha256,
      findings,
      scannedAt,
    };
  }

  const rawHeaders = rows[0];
  const normalizedHeaders = rawHeaders.map(normalizeHeader);
  const seenHeaders = new Set<string>();

  // 3. Header hygiene & ANON-02 forbidden PII header checks
  normalizedHeaders.forEach((norm, idx) => {
    if (!norm) {
      findings.push({
        ruleId: 'CP-02',
        code: 'BLANK_COLUMN_HEADER',
        severity: 'PII_BLOCK',
        rowNumber: 1,
        field: `col_${idx + 1}`,
        message: `Column ${idx + 1} has a blank header name.`,
      });
      return;
    }
    if (seenHeaders.has(norm)) {
      findings.push({
        ruleId: 'CP-02',
        code: 'DUPLICATE_COLUMN_HEADER',
        severity: 'PII_BLOCK',
        rowNumber: 1,
        field: norm,
        message: `Duplicate column header '${norm}' detected.`,
      });
    }
    seenHeaders.add(norm);

    if (FORBIDDEN_HEADER_KEYS.has(norm)) {
      findings.push({
        ruleId: 'ANON-02',
        code: 'FORBIDDEN_PII_COLUMN',
        severity: 'PII_BLOCK',
        rowNumber: 1,
        field: norm,
        message: `Direct-PII column '${norm}' is forbidden under offline anonymisation rule ANON-02.`,
      });
    }
  });

  // 4. Required surrogate column check (ANON-01) for PM01 and PM05
  if ((datasetId === 'PM01' || datasetId === 'PM05') && !seenHeaders.has('customer_id')) {
    findings.push({
      ruleId: 'ANON-01',
      code: 'MISSING_REQUIRED_SURROGATE_COLUMN',
      severity: 'PII_BLOCK',
      rowNumber: 1,
      field: 'customer_id',
      message: `Dataset ${datasetId} requires surrogate column 'customer_id' (^CUST_...).`,
    });
  }

  // 5. Row-by-row inspection
  const dataRows = rows.slice(1);
  dataRows.forEach((cells, rowIdx) => {
    const rowNumber = rowIdx + 2;

    if (cells.length > normalizedHeaders.length) {
      findings.push({
        ruleId: 'CP-02',
        code: 'UNMAPPED_EXTRA_CELLS',
        severity: 'PII_BLOCK',
        rowNumber,
        field: 'extra_cells',
        message: `Row ${rowNumber} has ${cells.length} cells but header defines ${normalizedHeaders.length} columns.`,
      });
    }

    cells.forEach((rawCell, colIdx) => {
      const value = rawCell.trim();
      if (!value) return;
      const field = normalizedHeaders[colIdx] || `col_${colIdx + 1}`;

      // Surrogate key format validation (ANON-01 / ANON-03)
      if (CUSTOMER_KEY_COLUMNS.has(field) && !CUSTOMER_SURROGATE_RE.test(value)) {
        findings.push({
          ruleId: 'ANON-01',
          code: 'INVALID_CUSTOMER_SURROGATE',
          severity: 'PII_BLOCK',
          rowNumber,
          field,
          message: `Row ${rowNumber} contains unmasked or malformed customer surrogate in '${field}' (expected ^CUST_...).`,
        });
      }

      if (ENGINEER_KEY_COLUMNS.has(field) && !ENGINEER_SURROGATE_RE.test(value)) {
        findings.push({
          ruleId: 'ANON-03',
          code: 'INVALID_ENGINEER_SURROGATE',
          severity: 'PII_BLOCK',
          rowNumber,
          field,
          message: `Row ${rowNumber} contains unmasked or malformed engineer surrogate in '${field}' (expected ^ENG_...).`,
        });
      }

      // Entity isolation check (ANON-05 / CP-04)
      if (ENTITY_COLUMNS.has(field) && value.toUpperCase() !== 'APE') {
        findings.push({
          ruleId: 'ANON-05',
          code: 'NON_APE_ENTITY_CODE',
          severity: 'PII_BLOCK',
          rowNumber,
          field,
          message: `Row ${rowNumber} specifies non-APE entity code in '${field}' (CP-04 enforces strict APE isolation).`,
        });
      } else if (
        (NON_APE_ENTITY_ACRONYM_RE.test(value) || NON_APE_ENTITY_NAME_RE.test(value)) &&
        !NEGATED_ENTITY_CONTEXT_RE.test(value)
      ) {
        findings.push({
          ruleId: 'ANON-05',
          code: 'NON_APE_ENTITY_REFERENCE',
          severity: 'PII_BLOCK',
          rowNumber,
          field,
          message: `Row ${rowNumber} references excluded sister or disputed group entity in '${field}' (CP-04).`,
        });
      }

      // Embedded PII detectors (ANON-04) — never echo matched value
      for (const [ruleId, code, pattern] of PII_VALUE_DETECTORS) {
        if (pattern.test(value)) {
          findings.push({
            ruleId,
            code,
            severity: 'PII_BLOCK',
            rowNumber,
            field,
            message: `Row ${rowNumber} matched ${code} pattern in '${field}' (value redacted per AUD-07).`,
          });
        }
      }

      // Embedded Indian PIN code in geo/text fields (ANON-02)
      if (GEO_OR_TEXT_COLUMNS.has(field) && PINCODE_PII_RE.test(value)) {
        findings.push({
          ruleId: 'ANON-02',
          code: 'EMBEDDED_PINCODE',
          severity: 'PII_BLOCK',
          rowNumber,
          field,
          message: `Row ${rowNumber} matched 6-digit PIN code in geo/text field '${field}' (redacted per AUD-07).`,
        });
      }
    });
  });

  const hasFindings = findings.length > 0;
  return {
    datasetId,
    outcome: hasFindings ? 'FAIL_PII_REJECTED' : 'PASS_ZERO_PII',
    exitCode: hasFindings ? 2 : 0,
    rowCount: dataRows.length,
    columnCount: normalizedHeaders.length,
    headers: normalizedHeaders,
    sha256: params.sha256,
    findings,
    scannedAt,
  };
}
