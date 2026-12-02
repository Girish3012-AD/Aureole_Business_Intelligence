-- SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA
-- PostgreSQL 15/16 schema (NOT executed in build environment: no PostgreSQL available)
CREATE SCHEMA IF NOT EXISTS aureole_synth;
SET search_path=aureole_synth;
CREATE TABLE customers (
  customer_id TEXT NOT NULL,
  customer_name TEXT NOT NULL,
  segment TEXT NOT NULL,
  city TEXT NOT NULL,
  state TEXT NOT NULL,
  credit_days INTEGER NOT NULL,
  onboarded_on DATE NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (customer_id)
);
CREATE TABLE entities (
  entity_id TEXT NOT NULL,
  entity_name TEXT NOT NULL,
  entity_type TEXT NOT NULL,
  is_approved_for_expansion BOOLEAN NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (entity_id)
);
CREATE TABLE departments (
  department_id TEXT NOT NULL,
  department_name TEXT NOT NULL,
  entity_id TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (department_id),
  FOREIGN KEY (entity_id) REFERENCES entities(entity_id)
);
CREATE INDEX idx_departments_entity_id ON departments(entity_id);
CREATE TABLE employees (
  employee_id TEXT NOT NULL,
  employee_name TEXT NOT NULL,
  role TEXT NOT NULL,
  department_id TEXT NOT NULL,
  entity_id TEXT NOT NULL,
  hire_date DATE NOT NULL,
  base_city TEXT NOT NULL,
  is_active BOOLEAN NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (employee_id),
  FOREIGN KEY (department_id) REFERENCES departments(department_id),
  FOREIGN KEY (entity_id) REFERENCES entities(entity_id)
);
CREATE INDEX idx_employees_department_id ON employees(department_id);
CREATE INDEX idx_employees_entity_id ON employees(entity_id);
CREATE TABLE finance_cost_ledger (
  ledger_id TEXT NOT NULL,
  period TEXT NOT NULL,
  entity_id TEXT NOT NULL,
  category TEXT NOT NULL,
  amount NUMERIC(14,2) NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (ledger_id),
  FOREIGN KEY (entity_id) REFERENCES entities(entity_id)
);
CREATE INDEX idx_finance_cost_ledger_entity_id ON finance_cost_ledger(entity_id);
CREATE TABLE it_assets (
  asset_id TEXT NOT NULL,
  asset_type TEXT NOT NULL,
  assigned_to TEXT NOT NULL,
  purchase_date DATE NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (asset_id),
  FOREIGN KEY (assigned_to) REFERENCES employees(employee_id)
);
CREATE INDEX idx_it_assets_assigned_to ON it_assets(assigned_to);
CREATE TABLE it_incidents (
  incident_id TEXT NOT NULL,
  asset_id TEXT NOT NULL,
  opened_on DATE NOT NULL,
  severity TEXT NOT NULL,
  resolution_hours NUMERIC(14,2) NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (incident_id),
  FOREIGN KEY (asset_id) REFERENCES it_assets(asset_id)
);
CREATE INDEX idx_it_incidents_asset_id ON it_incidents(asset_id);
CREATE TABLE marketing_campaigns (
  campaign_id TEXT NOT NULL,
  campaign_name TEXT NOT NULL,
  channel TEXT NOT NULL,
  start_date DATE NOT NULL,
  budget INTEGER NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (campaign_id)
);
CREATE TABLE marketing_leads (
  lead_id TEXT NOT NULL,
  campaign_id TEXT NOT NULL,
  lead_date DATE NOT NULL,
  segment TEXT NOT NULL,
  converted_customer_id TEXT,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (lead_id),
  FOREIGN KEY (campaign_id) REFERENCES marketing_campaigns(campaign_id),
  FOREIGN KEY (converted_customer_id) REFERENCES customers(customer_id)
);
CREATE INDEX idx_marketing_leads_campaign_id ON marketing_leads(campaign_id);
CREATE INDEX idx_marketing_leads_converted_customer_id ON marketing_leads(converted_customer_id);
CREATE TABLE products (
  product_id TEXT NOT NULL,
  product_name TEXT NOT NULL,
  list_price INTEGER NOT NULL,
  default_warranty_months INTEGER NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (product_id)
);
CREATE TABLE engineering_changes (
  ecn_id TEXT NOT NULL,
  product_id TEXT NOT NULL,
  raised_by TEXT NOT NULL,
  raised_on DATE NOT NULL,
  reason TEXT NOT NULL,
  status TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (ecn_id),
  FOREIGN KEY (product_id) REFERENCES products(product_id),
  FOREIGN KEY (raised_by) REFERENCES employees(employee_id)
);
CREATE INDEX idx_engineering_changes_product_id ON engineering_changes(product_id);
CREATE INDEX idx_engineering_changes_raised_by ON engineering_changes(raised_by);
CREATE TABLE rnd_projects (
  project_id TEXT NOT NULL,
  title TEXT NOT NULL,
  lead_id TEXT NOT NULL,
  start_date DATE NOT NULL,
  budget INTEGER NOT NULL,
  stage TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (project_id),
  FOREIGN KEY (lead_id) REFERENCES employees(employee_id)
);
CREATE INDEX idx_rnd_projects_lead_id ON rnd_projects(lead_id);
CREATE TABLE sales_orders (
  sales_order_id TEXT NOT NULL,
  order_date DATE NOT NULL,
  customer_id TEXT NOT NULL,
  sales_rep_id TEXT NOT NULL,
  entity_id TEXT NOT NULL,
  status TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (sales_order_id),
  FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
  FOREIGN KEY (sales_rep_id) REFERENCES employees(employee_id),
  FOREIGN KEY (entity_id) REFERENCES entities(entity_id)
);
CREATE INDEX idx_sales_orders_customer_id ON sales_orders(customer_id);
CREATE INDEX idx_sales_orders_sales_rep_id ON sales_orders(sales_rep_id);
CREATE INDEX idx_sales_orders_entity_id ON sales_orders(entity_id);
CREATE TABLE ar_invoices (
  invoice_id TEXT NOT NULL,
  sales_order_id TEXT NOT NULL,
  customer_id TEXT NOT NULL,
  invoice_date DATE NOT NULL,
  due_date DATE NOT NULL,
  invoice_amount NUMERIC(14,2) NOT NULL,
  paid_on DATE,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (invoice_id),
  FOREIGN KEY (sales_order_id) REFERENCES sales_orders(sales_order_id),
  FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);
CREATE INDEX idx_ar_invoices_sales_order_id ON ar_invoices(sales_order_id);
CREATE INDEX idx_ar_invoices_customer_id ON ar_invoices(customer_id);
CREATE TABLE equipment_master (
  equipment_id TEXT NOT NULL,
  serial_no TEXT NOT NULL,
  product_id TEXT NOT NULL,
  customer_id TEXT NOT NULL,
  sales_order_id TEXT NOT NULL,
  commissioning_date DATE NOT NULL,
  site_city TEXT NOT NULL,
  status TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (equipment_id),
  FOREIGN KEY (product_id) REFERENCES products(product_id),
  FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
  FOREIGN KEY (sales_order_id) REFERENCES sales_orders(sales_order_id)
);
CREATE INDEX idx_equipment_master_product_id ON equipment_master(product_id);
CREATE INDEX idx_equipment_master_customer_id ON equipment_master(customer_id);
CREATE INDEX idx_equipment_master_sales_order_id ON equipment_master(sales_order_id);
CREATE TABLE amc_register (
  amc_id TEXT NOT NULL,
  equipment_id TEXT NOT NULL,
  start_date DATE NOT NULL,
  term_months INTEGER NOT NULL,
  end_date DATE NOT NULL,
  annual_fee NUMERIC(14,2) NOT NULL,
  amc_type TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (amc_id),
  FOREIGN KEY (equipment_id) REFERENCES equipment_master(equipment_id)
);
CREATE INDEX idx_amc_register_equipment_id ON amc_register(equipment_id);
CREATE TABLE installations (
  installation_id TEXT NOT NULL,
  equipment_id TEXT NOT NULL,
  engineer_id TEXT NOT NULL,
  installation_date DATE NOT NULL,
  commissioning_date DATE NOT NULL,
  install_hours NUMERIC(14,2) NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (installation_id),
  FOREIGN KEY (equipment_id) REFERENCES equipment_master(equipment_id),
  FOREIGN KEY (engineer_id) REFERENCES employees(employee_id)
);
CREATE INDEX idx_installations_equipment_id ON installations(equipment_id);
CREATE INDEX idx_installations_engineer_id ON installations(engineer_id);
CREATE TABLE sales_order_lines (
  line_id TEXT NOT NULL,
  sales_order_id TEXT NOT NULL,
  product_id TEXT NOT NULL,
  quantity INTEGER NOT NULL,
  unit_price NUMERIC(14,2) NOT NULL,
  discount_pct NUMERIC(14,2) NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (line_id),
  FOREIGN KEY (sales_order_id) REFERENCES sales_orders(sales_order_id),
  FOREIGN KEY (product_id) REFERENCES products(product_id)
);
CREATE INDEX idx_sales_order_lines_sales_order_id ON sales_order_lines(sales_order_id);
CREATE INDEX idx_sales_order_lines_product_id ON sales_order_lines(product_id);
CREATE TABLE service_tickets (
  ticket_id TEXT NOT NULL,
  equipment_id TEXT NOT NULL,
  opened_on DATE NOT NULL,
  engineer_id TEXT NOT NULL,
  priority TEXT NOT NULL,
  fault_category TEXT NOT NULL,
  coverage_type TEXT NOT NULL,
  response_hours NUMERIC(14,2) NOT NULL,
  resolution_hours NUMERIC(14,2),
  closed_on DATE,
  status TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (ticket_id),
  FOREIGN KEY (equipment_id) REFERENCES equipment_master(equipment_id),
  FOREIGN KEY (engineer_id) REFERENCES employees(employee_id)
);
CREATE INDEX idx_service_tickets_equipment_id ON service_tickets(equipment_id);
CREATE INDEX idx_service_tickets_engineer_id ON service_tickets(engineer_id);
CREATE TABLE shipments (
  shipment_id TEXT NOT NULL,
  sales_order_id TEXT NOT NULL,
  equipment_id TEXT NOT NULL,
  dispatch_date DATE NOT NULL,
  coordinator_id TEXT NOT NULL,
  freight_cost INTEGER NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (shipment_id),
  FOREIGN KEY (sales_order_id) REFERENCES sales_orders(sales_order_id),
  FOREIGN KEY (equipment_id) REFERENCES equipment_master(equipment_id),
  FOREIGN KEY (coordinator_id) REFERENCES employees(employee_id)
);
CREATE INDEX idx_shipments_sales_order_id ON shipments(sales_order_id);
CREATE INDEX idx_shipments_equipment_id ON shipments(equipment_id);
CREATE INDEX idx_shipments_coordinator_id ON shipments(coordinator_id);
CREATE TABLE suppliers (
  supplier_id TEXT NOT NULL,
  supplier_name TEXT NOT NULL,
  category TEXT NOT NULL,
  city TEXT NOT NULL,
  reliability_bias NUMERIC(14,2) NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (supplier_id)
);
CREATE TABLE items (
  item_id TEXT NOT NULL,
  item_name TEXT NOT NULL,
  supplier_id TEXT NOT NULL,
  unit_cost NUMERIC(14,2) NOT NULL,
  is_spare_part BOOLEAN NOT NULL,
  reorder_level INTEGER NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (item_id),
  FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
);
CREATE INDEX idx_items_supplier_id ON items(supplier_id);
CREATE TABLE inventory_balance (
  balance_id TEXT NOT NULL,
  item_id TEXT NOT NULL,
  warehouse TEXT NOT NULL,
  qty_on_hand INTEGER NOT NULL,
  as_of_date DATE NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (balance_id),
  FOREIGN KEY (item_id) REFERENCES items(item_id)
);
CREATE INDEX idx_inventory_balance_item_id ON inventory_balance(item_id);
CREATE TABLE purchase_orders (
  po_id TEXT NOT NULL,
  supplier_id TEXT NOT NULL,
  item_id TEXT NOT NULL,
  buyer_id TEXT NOT NULL,
  po_date DATE NOT NULL,
  promised_date DATE NOT NULL,
  received_date DATE NOT NULL,
  quantity INTEGER NOT NULL,
  rejected_qty INTEGER NOT NULL,
  unit_price NUMERIC(14,2) NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (po_id),
  FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id),
  FOREIGN KEY (item_id) REFERENCES items(item_id),
  FOREIGN KEY (buyer_id) REFERENCES employees(employee_id)
);
CREATE INDEX idx_purchase_orders_supplier_id ON purchase_orders(supplier_id);
CREATE INDEX idx_purchase_orders_item_id ON purchase_orders(item_id);
CREATE INDEX idx_purchase_orders_buyer_id ON purchase_orders(buyer_id);
CREATE TABLE spare_part_consumption (
  consumption_id TEXT NOT NULL,
  ticket_id TEXT NOT NULL,
  item_id TEXT NOT NULL,
  quantity INTEGER NOT NULL,
  cost NUMERIC(14,2) NOT NULL,
  is_covered_cost BOOLEAN NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (consumption_id),
  FOREIGN KEY (ticket_id) REFERENCES service_tickets(ticket_id),
  FOREIGN KEY (item_id) REFERENCES items(item_id)
);
CREATE INDEX idx_spare_part_consumption_ticket_id ON spare_part_consumption(ticket_id);
CREATE INDEX idx_spare_part_consumption_item_id ON spare_part_consumption(item_id);
CREATE TABLE supplier_performance (
  scorecard_id TEXT NOT NULL,
  supplier_id TEXT NOT NULL,
  quarter TEXT NOT NULL,
  po_count INTEGER NOT NULL,
  on_time_pct NUMERIC(14,2) NOT NULL,
  received_qty INTEGER NOT NULL,
  rejected_qty INTEGER NOT NULL,
  reject_pct NUMERIC(14,2) NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (scorecard_id),
  FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
);
CREATE INDEX idx_supplier_performance_supplier_id ON supplier_performance(supplier_id);
CREATE TABLE warranty_terms (
  warranty_id TEXT NOT NULL,
  equipment_id TEXT NOT NULL,
  start_date DATE NOT NULL,
  end_date DATE NOT NULL,
  warranty_months INTEGER NOT NULL,
  coverage TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (warranty_id),
  FOREIGN KEY (equipment_id) REFERENCES equipment_master(equipment_id)
);
CREATE INDEX idx_warranty_terms_equipment_id ON warranty_terms(equipment_id);
CREATE TABLE work_orders (
  work_order_id TEXT NOT NULL,
  product_id TEXT NOT NULL,
  sales_order_id TEXT NOT NULL,
  planned_start DATE NOT NULL,
  planned_end DATE NOT NULL,
  actual_end DATE NOT NULL,
  supervisor_id TEXT NOT NULL,
  status TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (work_order_id),
  FOREIGN KEY (product_id) REFERENCES products(product_id),
  FOREIGN KEY (sales_order_id) REFERENCES sales_orders(sales_order_id),
  FOREIGN KEY (supervisor_id) REFERENCES employees(employee_id)
);
CREATE INDEX idx_work_orders_product_id ON work_orders(product_id);
CREATE INDEX idx_work_orders_sales_order_id ON work_orders(sales_order_id);
CREATE INDEX idx_work_orders_supervisor_id ON work_orders(supervisor_id);
CREATE TABLE qc_inspections (
  inspection_id TEXT NOT NULL,
  work_order_id TEXT NOT NULL,
  inspector_id TEXT NOT NULL,
  inspection_date DATE NOT NULL,
  result TEXT NOT NULL,
  defect_count INTEGER NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (inspection_id),
  FOREIGN KEY (work_order_id) REFERENCES work_orders(work_order_id),
  FOREIGN KEY (inspector_id) REFERENCES employees(employee_id)
);
CREATE INDEX idx_qc_inspections_work_order_id ON qc_inspections(work_order_id);
CREATE INDEX idx_qc_inspections_inspector_id ON qc_inspections(inspector_id);

-- Constraints
ALTER TABLE service_tickets ADD CONSTRAINT chk_priority CHECK (priority IN ('Low','Medium','High','Critical'));
ALTER TABLE warranty_terms ADD CONSTRAINT chk_warranty_dates CHECK (end_date>start_date);
ALTER TABLE amc_register ADD CONSTRAINT chk_amc_dates CHECK (end_date>start_date);
ALTER TABLE qc_inspections ADD CONSTRAINT chk_qc_result CHECK (result IN ('Pass','Fail'));
