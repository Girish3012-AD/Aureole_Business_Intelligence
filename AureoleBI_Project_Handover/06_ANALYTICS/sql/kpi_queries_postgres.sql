-- SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA.
-- Dialect: PostgreSQL 15+ (Remediates T2-CAV-02b using standard PostgreSQL date arithmetic and EXTRACT).
-- Target Schema: aureole_synth (Track 2 Isolated Synthetic Sandbox)

-- name: K01_revenue_by_year | Requirement: Sales performance
SELECT
    EXTRACT(YEAR FROM o.order_date::DATE)::TEXT AS year,
    COUNT(DISTINCT o.sales_order_id) AS orders,
    ROUND(SUM(l.quantity * l.unit_price)::NUMERIC, 2) AS order_value
FROM sales_orders o
JOIN sales_order_lines l USING (sales_order_id)
WHERE o.status <> 'Cancelled'
GROUP BY 1
ORDER BY 1;

-- name: K02_collection_on_time_pct | Requirement: Revenue / finance
SELECT
    ROUND((100.0 * SUM(CASE WHEN paid_on::DATE <= due_date::DATE THEN 1 ELSE 0 END) / NULLIF(COUNT(paid_on), 0))::NUMERIC, 1) AS paid_on_time_pct,
    COUNT(*) AS invoices,
    SUM(CASE WHEN paid_on IS NULL THEN 1 ELSE 0 END) AS unpaid_invoices,
    ROUND(SUM(CASE WHEN paid_on IS NULL THEN invoice_amount ELSE 0 END)::NUMERIC, 2) AS outstanding_amount
FROM ar_invoices;

-- name: K03_supplier_on_time_pct | Requirement: Procurement / supplier performance
SELECT
    ROUND((100.0 * SUM(CASE WHEN received_date::DATE <= promised_date::DATE THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0))::NUMERIC, 1) AS on_time_pct,
    ROUND((100.0 * SUM(rejected_qty) / NULLIF(SUM(quantity), 0))::NUMERIC, 2) AS reject_pct,
    COUNT(*) AS pos
FROM purchase_orders;

-- name: K04_qc_first_pass_yield | Requirement: Quality
SELECT
    ROUND((100.0 * SUM(CASE WHEN result = 'Pass' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0))::NUMERIC, 1) AS first_pass_yield_pct,
    COUNT(*) AS inspections
FROM qc_inspections;

-- name: K05_manufacturing_late_pct | Requirement: Manufacturing
SELECT
    ROUND((100.0 * SUM(CASE WHEN actual_end::DATE > planned_end::DATE THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0))::NUMERIC, 1) AS late_work_orders_pct,
    ROUND(AVG((actual_end::DATE - planned_end::DATE)::NUMERIC), 2) AS avg_delay_days,
    COUNT(*) AS work_orders
FROM work_orders;

-- name: K06_service_by_coverage | Requirement: Service operations / warranty / AMC
SELECT
    coverage_type,
    COUNT(*) AS tickets,
    ROUND(AVG(resolution_hours)::NUMERIC, 1) AS avg_resolution_hours,
    ROUND(AVG(response_hours)::NUMERIC, 1) AS avg_response_hours
FROM service_tickets
GROUP BY 1
ORDER BY 1;

-- name: K07_warranty_spare_cost | Requirement: Warranty
SELECT
    ROUND(SUM(c.cost)::NUMERIC, 2) AS warranty_covered_spare_cost,
    COUNT(*) AS consumption_lines
FROM spare_part_consumption c
JOIN service_tickets t USING (ticket_id)
WHERE t.coverage_type = 'Warranty';

-- name: K08_amc_attach_and_revenue | Requirement: AMC
SELECT
    COUNT(*) AS amc_contracts,
    ROUND((100.0 * COUNT(*) / NULLIF((SELECT COUNT(*) FROM equipment_master), 0))::NUMERIC, 1) AS amc_attach_pct,
    ROUND(SUM(annual_fee * term_months / 12.0)::NUMERIC, 2) AS contract_value
FROM amc_register;

-- name: K09_inventory_below_reorder | Requirement: Inventory
SELECT
    COUNT(*) AS item_wh_below_reorder
FROM inventory_balance b
JOIN items i USING (item_id)
WHERE b.qty_on_hand < i.reorder_level;

-- name: K10_lead_conversion_by_channel | Requirement: Marketing
SELECT
    c.channel,
    COUNT(*) AS leads,
    SUM(CASE WHEN l.converted_customer_id IS NOT NULL THEN 1 ELSE 0 END) AS converted,
    ROUND((100.0 * SUM(CASE WHEN l.converted_customer_id IS NOT NULL THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0))::NUMERIC, 1) AS conversion_pct
FROM marketing_leads l
JOIN marketing_campaigns c USING (campaign_id)
GROUP BY 1
ORDER BY 1;

-- name: K11_tickets_per_service_engineer | Requirement: Workforce
SELECT
    COUNT(DISTINCT e.employee_id) AS service_engineers,
    COUNT(t.ticket_id) AS tickets,
    ROUND((1.0 * COUNT(t.ticket_id) / NULLIF(COUNT(DISTINCT e.employee_id), 0))::NUMERIC, 1) AS tickets_per_engineer
FROM employees e
LEFT JOIN service_tickets t ON t.engineer_id = e.employee_id
WHERE e.role = 'Service Engineer';

-- name: K12_cost_by_category | Requirement: Expenses
SELECT
    category,
    ROUND(SUM(amount)::NUMERIC, 2) AS total_cost
FROM finance_cost_ledger
GROUP BY 1
ORDER BY 2 DESC;
