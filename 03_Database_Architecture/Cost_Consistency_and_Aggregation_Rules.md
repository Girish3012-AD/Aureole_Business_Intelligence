# Aureole Process Equipment (APE) — Cost Consistency & Aggregation Rules (`ISS-3A-04`)

**Issue Addressed:** `ISS-3A-04` (Duplicate Cost Storage and Aggregation Risk — `MEDIUM`)  
**Date:** 2026-12-02  
**Authoritative SQL View:** `ape_service.v_ticket_cost_summary` in [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql)  
**Status:** `PROPOSED` (Pending `MC-02` & `MC-03` confirmation of APE ERP/service costing granularity) — *Technical behaviour verified on PG 16.14 (`PG-T08`, `PG-S06`); business rules pending `MC-02`/`MC-03`.*

---

## 1. Overlapping Cost Fields Identified

| Cost Category | Parent Table Field (`service_tickets`) | Child Table Field(s) |
|---|---|---|
| **Travel Cost** | `service_tickets.travel_cost_inr` | `service_assignments.travel_cost_inr` |
| **Field Allowance (TA/DA)** | *(None on parent)* | `service_assignments.allowance_inr` |
| **Labour Cost** | `service_tickets.labour_cost_inr` | *(None on child in Stage 3A)* |
| **Spare Parts Cost** | `service_tickets.parts_cost_inr` | `spare_parts_usage.line_cost_inr` (`quantity * unit_cost_inr` `STORED NOT NULL`) |

---

## 2. Authoritative Cost Governance Rules (`PROPOSED`)

1. **Parent-Level Fields (`service_tickets`):**
   - `travel_cost_inr` and `parts_cost_inr` on `service_tickets` are **imported header summary / fallback values** (typically present when `PM06` is supplied as a flat Excel/Tally ticket log without separate `PM11` or `PM12` child detail exports). They are **not** overwritten by triggers so original source totals remain auditable.
   - `labour_cost_inr` on `service_tickets` is the sole Stage 3A labour cost field (manually entered or imported from `PM06`).
2. **Child-Level Records (`service_assignments`, `spare_parts_usage`):**
   - Child rows represent **granular transactional records** (per engineer site visit and per spare part SKU replaced).
   - `spare_parts_usage.line_cost_inr` is a PostgreSQL `GENERATED ALWAYS AS (quantity * unit_cost_inr) STORED NOT NULL` column ensuring line-item mathematical consistency.
3. **Authoritative Source Precedence (in `v_ticket_cost_summary`):**
   - **Travel Cost:** If `SUM(service_assignments.travel_cost_inr) > 0`, use the child sum (`travel_cost_source = 'CHILD_ASSIGNMENTS'`); otherwise fall back to `service_tickets.travel_cost_inr` (`'TICKET_HEADER'`).
   - **Field Allowance:** `COALESCE(SUM(service_assignments.allowance_inr), 0.00)`.
   - **Labour Cost:** `service_tickets.labour_cost_inr`.
   - **Parts Cost:** If `SUM(spare_parts_usage.line_cost_inr) > 0`, use the child sum (`parts_cost_source = 'CHILD_PARTS_USAGE'`); otherwise fall back to `service_tickets.parts_cost_inr` (`'TICKET_HEADER'`).
4. **Historical Imported Totals & Reconciliation:**
   - Imported historical header totals are preserved verbatim in `service_tickets`.
   - Whenever child transactions are loaded alongside historical header totals, `v_ticket_cost_summary` automatically avoids double-counting **and** exposes `travel_cost_variance_inr` and `parts_cost_variance_inr` (`header - child_sum`) for Stage 4/5 DQ audits.
5. **Migration Impact:** Zero existing fields were deleted or semantically altered (`ISS-3A-04` resolved additively via view layer). If `MC-02`/`MC-03` later confirms that child `0.00` rows represent genuine zero-cost visits even when a stale non-zero header exists, the `> 0` predicate can be refined to `assignment_count > 0` / `parts_line_count > 0` in Stage 3B.

---

## 3. Safe Aggregation SQL Queries (Preventing Double-Counting)

> [!CAUTION]
> **Never join `service_tickets` directly to both `service_assignments` and `spare_parts_usage` in a single `SUM()` query** — doing so causes a Cartesian fan-out (`assignments × parts`) AND double-counts parent header costs against child line items. Always aggregate through `ape_service.v_ticket_cost_summary`.

### 3.1 Safe Ticket-Level Cost Query
```sql
SELECT
    ticket_id,
    unit_id,
    is_warranty_claim,
    authoritative_travel_cost_inr,
    travel_cost_source,
    authoritative_allowance_inr,
    authoritative_labour_cost_inr,
    authoritative_parts_cost_inr,
    parts_cost_source,
    authoritative_total_cost_inr,
    travel_cost_variance_inr,
    parts_cost_variance_inr
FROM ape_service.v_ticket_cost_summary
ORDER BY reported_at DESC;
```

### 3.2 Safe Equipment-Level & Warranty Cost Aggregation
```sql
SELECT
    em.unit_id,
    em.model_type,
    em.product_family,
    COUNT(tcs.ticket_id) AS total_tickets,
    SUM(tcs.authoritative_total_cost_inr) AS total_service_cost_inr,
    SUM(CASE WHEN tcs.is_warranty_claim THEN tcs.authoritative_total_cost_inr ELSE 0.00 END) AS warranty_service_cost_inr,
    SUM(tcs.authoritative_parts_cost_inr) AS total_parts_cost_inr,
    SUM(tcs.authoritative_travel_cost_inr + tcs.authoritative_allowance_inr) AS total_travel_and_allowance_inr
FROM ape_service.equipment_master em
LEFT JOIN ape_service.v_ticket_cost_summary tcs
    ON tcs.unit_id = em.unit_id
GROUP BY em.unit_id, em.model_type, em.product_family
ORDER BY total_service_cost_inr DESC;
```

### 3.3 Cost Reconciliation Exception Query (DQ Check)
```sql
SELECT
    ticket_id,
    header_travel_cost_inr,
    child_travel_cost_inr,
    travel_cost_variance_inr,
    header_parts_cost_inr,
    child_parts_cost_inr,
    parts_cost_variance_inr
FROM ape_service.v_ticket_cost_summary
WHERE (travel_cost_source = 'CHILD_ASSIGNMENTS' AND travel_cost_variance_inr <> 0)
   OR (parts_cost_source = 'CHILD_PARTS_USAGE' AND parts_cost_variance_inr <> 0);
```
