-- SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA
-- STATUS: WRITTEN BUT NOT EXECUTED (no PostgreSQL in build environment). Must be run & verified on PG 15/16.
SET search_path=aureole_synth;
CREATE OR REPLACE VIEW v_equipment_coverage AS
SELECT e.equipment_id, e.customer_id, w.start_date AS warranty_start, w.end_date AS warranty_end, a.start_date AS amc_start, a.end_date AS amc_end,
 CASE WHEN CURRENT_DATE<=w.end_date THEN 'Warranty' WHEN a.amc_id IS NOT NULL AND CURRENT_DATE BETWEEN a.start_date AND a.end_date THEN 'AMC' ELSE 'Out of cover' END AS coverage_today
FROM equipment_master e JOIN warranty_terms w USING(equipment_id) LEFT JOIN amc_register a USING(equipment_id);
CREATE OR REPLACE VIEW v_ticket_enriched AS
SELECT t.*, e.product_id, e.site_city, (t.opened_on-e.commissioning_date) AS equipment_age_days FROM service_tickets t JOIN equipment_master e USING(equipment_id);
CREATE OR REPLACE VIEW v_supplier_otd AS
SELECT supplier_id, COUNT(*) AS pos, ROUND(100.0*AVG((received_date<=promised_date)::int),1) AS on_time_pct FROM purchase_orders GROUP BY supplier_id;
-- Audit log + trigger
CREATE TABLE IF NOT EXISTS audit_log(audit_id BIGSERIAL PRIMARY KEY, table_name TEXT, op TEXT, pk TEXT, changed_at TIMESTAMPTZ DEFAULT now(), changed_by TEXT DEFAULT current_user);
CREATE OR REPLACE FUNCTION fn_audit() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN INSERT INTO audit_log(table_name,op,pk) VALUES (TG_TABLE_NAME,TG_OP,COALESCE(NEW,OLD)::text); RETURN COALESCE(NEW,OLD); END $$;
CREATE TRIGGER trg_audit_tickets AFTER INSERT OR UPDATE OR DELETE ON service_tickets FOR EACH ROW EXECUTE FUNCTION fn_audit();
-- Business-rule trigger: ticket cannot pre-date commissioning
CREATE OR REPLACE FUNCTION fn_ticket_date_check() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN
 IF NEW.opened_on < (SELECT commissioning_date FROM equipment_master WHERE equipment_id=NEW.equipment_id) THEN RAISE EXCEPTION 'ticket % opened before commissioning',NEW.ticket_id; END IF; RETURN NEW; END $$;
CREATE TRIGGER trg_ticket_date BEFORE INSERT OR UPDATE ON service_tickets FOR EACH ROW EXECUTE FUNCTION fn_ticket_date_check();
-- Role design
-- CREATE ROLE bi_reader NOLOGIN; GRANT USAGE ON SCHEMA aureole_synth TO bi_reader; GRANT SELECT ON ALL TABLES IN SCHEMA aureole_synth TO bi_reader;
