-- SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA
-- TRACK 2 ISOLATED SANDBOX (aureole_synth schema — NOT authoritative APE ape_service schema)
-- STATUS: WRITTEN AND REMEDIATED (v2), NOT EXECUTED ON POSTGRESQL (no PostgreSQL 15+ server available).
SET search_path = aureole_synth;

-- -----------------------------------------------------------------------------
-- View 1: v_equipment_coverage (Remediated)
-- Grain: Exactly 1 row per equipment_master.equipment_id.
-- Fixes applied:
--   1. LEFT JOIN warranty_terms so units without warranty records never vanish.
--   2. Respects warranty start_date (CURRENT_DATE BETWEEN w.start_date AND w.end_date).
--   3. Window-ranks amc_register (Active > Upcoming > Expired) so multiple AMC
--      contracts never duplicate equipment_master rows.
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_equipment_coverage AS
WITH ranked_warranty AS (
    SELECT
        w.warranty_id,
        w.equipment_id,
        w.start_date,
        w.end_date,
        w.coverage,
        ROW_NUMBER() OVER (
            PARTITION BY w.equipment_id
            ORDER BY
                CASE WHEN CURRENT_DATE BETWEEN w.start_date AND w.end_date THEN 1 ELSE 2 END ASC,
                w.end_date DESC,
                w.start_date DESC,
                w.warranty_id DESC
        ) AS rn
    FROM warranty_terms w
),
amc_ranked AS (
    SELECT
        a.amc_id,
        a.equipment_id,
        a.start_date,
        a.end_date,
        a.amc_type,
        ROW_NUMBER() OVER (
            PARTITION BY a.equipment_id
            ORDER BY
                CASE
                    WHEN CURRENT_DATE BETWEEN a.start_date AND a.end_date THEN 1
                    WHEN a.start_date > CURRENT_DATE THEN 2
                    ELSE 3
                END ASC,
                CASE WHEN a.start_date > CURRENT_DATE THEN a.start_date END ASC NULLS LAST,
                a.end_date DESC,
                a.start_date DESC,
                a.amc_id DESC
        ) AS rn
    FROM amc_register a
),
amc_counts AS (
    SELECT
        equipment_id,
        COUNT(*) AS total_amc_count,
        SUM(CASE WHEN CURRENT_DATE BETWEEN start_date AND end_date THEN 1 ELSE 0 END) AS active_amc_count
    FROM amc_register
    GROUP BY equipment_id
)
SELECT
    e.equipment_id,
    e.customer_id,
    rw.warranty_id,
    rw.start_date AS warranty_start,
    rw.end_date   AS warranty_end,
    ar.amc_id,
    ar.start_date AS amc_start,
    ar.end_date   AS amc_end,
    COALESCE(ac.total_amc_count, 0)  AS total_amc_count,
    COALESCE(ac.active_amc_count, 0) AS active_amc_count,
    (COALESCE(ac.active_amc_count, 0) > 1) AS has_overlapping_amc,
    CASE
        WHEN rw.warranty_id IS NOT NULL
         AND CURRENT_DATE BETWEEN rw.start_date AND rw.end_date THEN 'Warranty'
        WHEN ar.amc_id IS NOT NULL
         AND CURRENT_DATE BETWEEN ar.start_date AND ar.end_date THEN 'AMC'
        WHEN ar.amc_id IS NOT NULL
         AND ar.start_date > CURRENT_DATE THEN 'Upcoming AMC'
        ELSE 'Out of cover'
    END AS coverage_today
FROM equipment_master e
LEFT JOIN ranked_warranty rw
    ON rw.equipment_id = e.equipment_id AND rw.rn = 1
LEFT JOIN amc_ranked ar
    ON ar.equipment_id = e.equipment_id AND ar.rn = 1
LEFT JOIN amc_counts ac
    ON ac.equipment_id = e.equipment_id;

-- -----------------------------------------------------------------------------
-- View 2 & View 3
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_ticket_enriched AS
SELECT t.*, e.product_id, e.site_city, (t.opened_on - e.commissioning_date) AS equipment_age_days
FROM service_tickets t
JOIN equipment_master e USING(equipment_id);

CREATE OR REPLACE VIEW v_supplier_otd AS
SELECT supplier_id, COUNT(*) AS pos, ROUND(100.0 * AVG((received_date <= promised_date)::int), 1) AS on_time_pct
FROM purchase_orders
GROUP BY supplier_id;

-- -----------------------------------------------------------------------------
-- Audit Log + Trigger Function (Remediated fn_audit)
-- Logs ONLY the primary key value (via TG_ARGV[0], default 'ticket_id'),
-- NOT the entire row tuple. Supports INSERT, UPDATE, and DELETE.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS audit_log (
    audit_id   BIGSERIAL PRIMARY KEY,
    table_name TEXT NOT NULL,
    op         TEXT NOT NULL,
    pk         TEXT NOT NULL,
    changed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    changed_by TEXT NOT NULL DEFAULT current_user
);

CREATE OR REPLACE FUNCTION fn_audit() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    v_pk_col TEXT := COALESCE(TG_ARGV[0], 'ticket_id');
    v_row    JSONB := to_jsonb(COALESCE(NEW, OLD));
    v_pk_val TEXT;
BEGIN
    v_pk_val := v_row ->> v_pk_col;
    INSERT INTO audit_log(table_name, op, pk)
    VALUES (TG_TABLE_NAME, TG_OP, COALESCE(v_pk_val, '<UNKNOWN_PK>'));
    RETURN COALESCE(NEW, OLD);
END;
$$;

DROP TRIGGER IF EXISTS trg_audit_tickets ON service_tickets;
CREATE TRIGGER trg_audit_tickets
    AFTER INSERT OR UPDATE OR DELETE ON service_tickets
    FOR EACH ROW EXECUTE FUNCTION fn_audit('ticket_id');

-- Business-rule trigger: ticket cannot pre-date commissioning
CREATE OR REPLACE FUNCTION fn_ticket_date_check() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.opened_on < (SELECT commissioning_date FROM equipment_master WHERE equipment_id = NEW.equipment_id) THEN
        RAISE EXCEPTION 'ticket % opened before commissioning', NEW.ticket_id;
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_ticket_date ON service_tickets;
CREATE TRIGGER trg_ticket_date
    BEFORE INSERT OR UPDATE ON service_tickets
    FOR EACH ROW EXECUTE FUNCTION fn_ticket_date_check();

-- Role design (plan only — not applied in SQLite)
-- CREATE ROLE bi_reader NOLOGIN; GRANT USAGE ON SCHEMA aureole_synth TO bi_reader; GRANT SELECT ON ALL TABLES IN SCHEMA aureole_synth TO bi_reader;
