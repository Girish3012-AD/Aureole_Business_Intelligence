import type { ErdColumn, ErdRelationship, ErdTable, ProductionTaskItem } from './types.ts';

/**
 * RFC-4180 compliant CSV parser handling quoted fields, escaped quotes, and embedded commas/newlines.
 */
export function parseCsvRows(raw: string): string[][] {
  const rows: string[][] = [];
  let row: string[] = [];
  let field = '';
  let inQuotes = false;

  const text = raw.replace(/^\uFEFF/, '');

  for (let i = 0; i < text.length; i += 1) {
    const ch = text[i];
    const next = text[i + 1];

    if (inQuotes) {
      if (ch === '"' && next === '"') {
        field += '"';
        i += 1;
      } else if (ch === '"') {
        inQuotes = false;
      } else {
        field += ch;
      }
    } else if (ch === '"') {
      inQuotes = true;
    } else if (ch === ',') {
      row.push(field);
      field = '';
    } else if (ch === '\r' && next === '\n') {
      row.push(field);
      rows.push(row);
      row = [];
      field = '';
      i += 1;
    } else if (ch === '\n' || ch === '\r') {
      row.push(field);
      rows.push(row);
      row = [];
      field = '';
    } else {
      field += ch;
    }
  }

  if (field.length > 0 || row.length > 0) {
    row.push(field);
    rows.push(row);
  }

  return rows.filter((r) => !(r.length === 1 && r[0].trim() === ''));
}

export function parseCsvObjects(raw: string): Array<Record<string, string>> {
  const rows = parseCsvRows(raw);
  if (rows.length < 2) return [];
  const headers = rows[0].map((h) => h.trim());
  return rows.slice(1).map((cells) => {
    const record: Record<string, string> = {};
    headers.forEach((header, idx) => {
      record[header] = (cells[idx] ?? '').trim();
    });
    return record;
  });
}

/**
 * Parses Mermaid erDiagram definition (Database_ERD.mmd) into structured tables and relationships.
 */
export function parseMermaidErd(mmd: string): {
  tables: ErdTable[];
  relationships: ErdRelationship[];
} {
  const tables: ErdTable[] = [];
  const relationships: ErdRelationship[] = [];
  const lines = mmd.split(/\r?\n/);

  let currentTable: ErdTable | null = null;
  const relRegex = /^\s*([a-zA-Z0-9_]+)\s+[\|\}o\-]+--[\|\}o\{]+\s+([a-zA-Z0-9_]+)\s*:\s*"([^"]+)"/;
  const tableStartRegex = /^\s*([a-zA-Z0-9_]+)\s*\{\s*$/;
  const colRegex = /^\s*([a-zA-Z0-9_]+)\s+([a-zA-Z0-9_]+)(?:\s+(PK|FK))?(?:\s+"([^"]+)")?\s*$/;

  for (const line of lines) {
    const trimmed = line.trim();
    if (!trimmed || trimmed === 'erDiagram') continue;

    if (currentTable) {
      if (trimmed === '}') {
        tables.push(currentTable);
        currentTable = null;
        continue;
      }
      const colMatch = colRegex.exec(line);
      if (colMatch) {
        const col: ErdColumn = {
          type: colMatch[1],
          name: colMatch[2],
          keyType: colMatch[3] as 'PK' | 'FK' | undefined,
          note: colMatch[4],
        };
        currentTable.columns.push(col);
      }
      continue;
    }

    const startMatch = tableStartRegex.exec(line);
    if (startMatch) {
      currentTable = { name: startMatch[1], columns: [] };
      continue;
    }

    const relMatch = relRegex.exec(line);
    if (relMatch) {
      relationships.push({
        from: relMatch[1],
        to: relMatch[2],
        label: relMatch[3],
      });
    }
  }

  return { tables, relationships };
}

export function formatInrCompact(amount: number): string {
  if (!Number.isFinite(amount)) return '—';
  const abs = Math.abs(amount);
  if (abs >= 1_000_000_000) {
    return `INR ${(amount / 1_000_000_000).toFixed(2)}B`;
  }
  if (abs >= 1_000_000) {
    return `INR ${(amount / 1_000_000).toFixed(1)}M`;
  }
  if (abs >= 1_000) {
    return `INR ${(amount / 1_000).toFixed(1)}K`;
  }
  return `INR ${amount.toFixed(0)}`;
}

function stripMarkdownFormatting(cell: string): string {
  return cell
    .replace(/\*\*/g, '')
    .replace(/`/g, '')
    .trim();
}

/**
 * Parses markdown tables in PRODUCTION_TASK_REGISTER.md into structured ProductionTaskItem rows.
 */
export function parseMarkdownTaskRegister(md: string): ProductionTaskItem[] {
  const items: ProductionTaskItem[] = [];
  const lines = md.split(/\r?\n/);

  for (const line of lines) {
    const trimmed = line.trim();
    if (!trimmed.startsWith('|') || !trimmed.endsWith('|')) continue;

    const rawCells = trimmed
      .slice(1, -1)
      .split('|')
      .map((c) => c.trim());

    if (rawCells.length < 9) continue;

    const taskId = stripMarkdownFormatting(rawCells[0]);
    if (!/^(T1|T2|SH)-\d{3}$/.test(taskId)) continue;

    items.push({
      taskId,
      track: stripMarkdownFormatting(rawCells[1]),
      phase: stripMarkdownFormatting(rawCells[2]),
      priority: stripMarkdownFormatting(rawCells[3]),
      description: stripMarkdownFormatting(rawCells[4]),
      filesAffected: stripMarkdownFormatting(rawCells[5]),
      requiredTests: stripMarkdownFormatting(rawCells[6]),
      status: stripMarkdownFormatting(rawCells[7]),
      approvalRequirement: stripMarkdownFormatting(rawCells[8]),
    });
  }

  return items;
}
