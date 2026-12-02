CREATE TABLE customers (
  customer_id TEXT NOT NULL,
  customer_name TEXT NOT NULL,
  segment TEXT NOT NULL,
  city TEXT NOT NULL,
  state TEXT NOT NULL,
  credit_days INTEGER NOT NULL,
  onboarded_on TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (customer_id)
);
CREATE TABLE entities (
  entity_id TEXT NOT NULL,
  entity_name TEXT NOT NULL,
  entity_type TEXT NOT NULL,
  is_approved_for_expansion INTEGER NOT NULL,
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
CREATE TABLE employees (
  employee_id TEXT NOT NULL,
  employee_name TEXT NOT NULL,
  role TEXT NOT NULL,
  department_id TEXT NOT NULL,
  entity_id TEXT NOT NULL,
  hire_date TEXT NOT NULL,
  base_city TEXT NOT NULL,
  is_active INTEGER NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (employee_id),
  FOREIGN KEY (department_id) REFERENCES departments(department_id),
  FOREIGN KEY (entity_id) REFERENCES entities(entity_id)
);
CREATE TABLE finance_cost_ledger (
  ledger_id TEXT NOT NULL,
  period TEXT NOT NULL,
  entity_id TEXT NOT NULL,
  category TEXT NOT NULL,
  amount REAL NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (ledger_id),
  FOREIGN KEY (entity_id) REFERENCES entities(entity_id)
);
CREATE TABLE it_assets (
  asset_id TEXT NOT NULL,
  asset_type TEXT NOT NULL,
  assigned_to TEXT NOT NULL,
  purchase_date TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (asset_id),
  FOREIGN KEY (assigned_to) REFERENCES employees(employee_id)
);
CREATE TABLE it_incidents (
  incident_id TEXT NOT NULL,
  asset_id TEXT NOT NULL,
  opened_on TEXT NOT NULL,
  severity TEXT NOT NULL,
  resolution_hours REAL NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (incident_id),
  FOREIGN KEY (asset_id) REFERENCES it_assets(asset_id)
);
CREATE TABLE marketing_campaigns (
  campaign_id TEXT NOT NULL,
  campaign_name TEXT NOT NULL,
  channel TEXT NOT NULL,
  start_date TEXT NOT NULL,
  budget INTEGER NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (campaign_id)
);
CREATE TABLE marketing_leads (
  lead_id TEXT NOT NULL,
  campaign_id TEXT NOT NULL,
  lead_date TEXT NOT NULL,
  segment TEXT NOT NULL,
  converted_customer_id TEXT,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (lead_id),
  FOREIGN KEY (campaign_id) REFERENCES marketing_campaigns(campaign_id),
  FOREIGN KEY (converted_customer_id) REFERENCES customers(customer_id)
);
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
  raised_on TEXT NOT NULL,
  reason TEXT NOT NULL,
  status TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (ecn_id),
  FOREIGN KEY (product_id) REFERENCES products(product_id),
  FOREIGN KEY (raised_by) REFERENCES employees(employee_id)
);
CREATE TABLE rnd_projects (
  project_id TEXT NOT NULL,
  title TEXT NOT NULL,
  lead_id TEXT NOT NULL,
  start_date TEXT NOT NULL,
  budget INTEGER NOT NULL,
  stage TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (project_id),
  FOREIGN KEY (lead_id) REFERENCES employees(employee_id)
);
CREATE TABLE sales_orders (
  sales_order_id TEXT NOT NULL,
  order_date TEXT NOT NULL,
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
CREATE TABLE ar_invoices (
  invoice_id TEXT NOT NULL,
  sales_order_id TEXT NOT NULL,
  customer_id TEXT NOT NULL,
  invoice_date TEXT NOT NULL,
  due_date TEXT NOT NULL,
  invoice_amount REAL NOT NULL,
  paid_on TEXT,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (invoice_id),
  FOREIGN KEY (sales_order_id) REFERENCES sales_orders(sales_order_id),
  FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);
CREATE TABLE equipment_master (
  equipment_id TEXT NOT NULL,
  serial_no TEXT NOT NULL,
  product_id TEXT NOT NULL,
  customer_id TEXT NOT NULL,
  sales_order_id TEXT NOT NULL,
  commissioning_date TEXT NOT NULL,
  site_city TEXT NOT NULL,
  status TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (equipment_id),
  FOREIGN KEY (product_id) REFERENCES products(product_id),
  FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
  FOREIGN KEY (sales_order_id) REFERENCES sales_orders(sales_order_id)
);
CREATE TABLE amc_register (
  amc_id TEXT NOT NULL,
  equipment_id TEXT NOT NULL,
  start_date TEXT NOT NULL,
  term_months INTEGER NOT NULL,
  end_date TEXT NOT NULL,
  annual_fee REAL NOT NULL,
  amc_type TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (amc_id),
  FOREIGN KEY (equipment_id) REFERENCES equipment_master(equipment_id)
);
CREATE TABLE installations (
  installation_id TEXT NOT NULL,
  equipment_id TEXT NOT NULL,
  engineer_id TEXT NOT NULL,
  installation_date TEXT NOT NULL,
  commissioning_date TEXT NOT NULL,
  install_hours REAL NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (installation_id),
  FOREIGN KEY (equipment_id) REFERENCES equipment_master(equipment_id),
  FOREIGN KEY (engineer_id) REFERENCES employees(employee_id)
);
CREATE TABLE sales_order_lines (
  line_id TEXT NOT NULL,
  sales_order_id TEXT NOT NULL,
  product_id TEXT NOT NULL,
  quantity INTEGER NOT NULL,
  unit_price REAL NOT NULL,
  discount_pct REAL NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (line_id),
  FOREIGN KEY (sales_order_id) REFERENCES sales_orders(sales_order_id),
  FOREIGN KEY (product_id) REFERENCES products(product_id)
);
CREATE TABLE service_tickets (
  ticket_id TEXT NOT NULL,
  equipment_id TEXT NOT NULL,
  opened_on TEXT NOT NULL,
  engineer_id TEXT NOT NULL,
  priority TEXT NOT NULL,
  fault_category TEXT NOT NULL,
  coverage_type TEXT NOT NULL,
  response_hours REAL NOT NULL,
  resolution_hours REAL,
  closed_on TEXT,
  status TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (ticket_id),
  FOREIGN KEY (equipment_id) REFERENCES equipment_master(equipment_id),
  FOREIGN KEY (engineer_id) REFERENCES employees(employee_id)
);
CREATE TABLE shipments (
  shipment_id TEXT NOT NULL,
  sales_order_id TEXT NOT NULL,
  equipment_id TEXT NOT NULL,
  dispatch_date TEXT NOT NULL,
  coordinator_id TEXT NOT NULL,
  freight_cost INTEGER NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (shipment_id),
  FOREIGN KEY (sales_order_id) REFERENCES sales_orders(sales_order_id),
  FOREIGN KEY (equipment_id) REFERENCES equipment_master(equipment_id),
  FOREIGN KEY (coordinator_id) REFERENCES employees(employee_id)
);
CREATE TABLE suppliers (
  supplier_id TEXT NOT NULL,
  supplier_name TEXT NOT NULL,
  category TEXT NOT NULL,
  city TEXT NOT NULL,
  reliability_bias REAL NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (supplier_id)
);
CREATE TABLE items (
  item_id TEXT NOT NULL,
  item_name TEXT NOT NULL,
  supplier_id TEXT NOT NULL,
  unit_cost REAL NOT NULL,
  is_spare_part INTEGER NOT NULL,
  reorder_level INTEGER NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (item_id),
  FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
);
CREATE TABLE inventory_balance (
  balance_id TEXT NOT NULL,
  item_id TEXT NOT NULL,
  warehouse TEXT NOT NULL,
  qty_on_hand INTEGER NOT NULL,
  as_of_date TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (balance_id),
  FOREIGN KEY (item_id) REFERENCES items(item_id)
);
CREATE TABLE purchase_orders (
  po_id TEXT NOT NULL,
  supplier_id TEXT NOT NULL,
  item_id TEXT NOT NULL,
  buyer_id TEXT NOT NULL,
  po_date TEXT NOT NULL,
  promised_date TEXT NOT NULL,
  received_date TEXT NOT NULL,
  quantity INTEGER NOT NULL,
  rejected_qty INTEGER NOT NULL,
  unit_price REAL NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (po_id),
  FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id),
  FOREIGN KEY (item_id) REFERENCES items(item_id),
  FOREIGN KEY (buyer_id) REFERENCES employees(employee_id)
);
CREATE TABLE spare_part_consumption (
  consumption_id TEXT NOT NULL,
  ticket_id TEXT NOT NULL,
  item_id TEXT NOT NULL,
  quantity INTEGER NOT NULL,
  cost REAL NOT NULL,
  is_covered_cost INTEGER NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (consumption_id),
  FOREIGN KEY (ticket_id) REFERENCES service_tickets(ticket_id),
  FOREIGN KEY (item_id) REFERENCES items(item_id)
);
CREATE TABLE supplier_performance (
  scorecard_id TEXT NOT NULL,
  supplier_id TEXT NOT NULL,
  quarter TEXT NOT NULL,
  po_count INTEGER NOT NULL,
  on_time_pct REAL NOT NULL,
  received_qty INTEGER NOT NULL,
  rejected_qty INTEGER NOT NULL,
  reject_pct REAL NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (scorecard_id),
  FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
);
CREATE TABLE warranty_terms (
  warranty_id TEXT NOT NULL,
  equipment_id TEXT NOT NULL,
  start_date TEXT NOT NULL,
  end_date TEXT NOT NULL,
  warranty_months INTEGER NOT NULL,
  coverage TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (warranty_id),
  FOREIGN KEY (equipment_id) REFERENCES equipment_master(equipment_id)
);
CREATE TABLE work_orders (
  work_order_id TEXT NOT NULL,
  product_id TEXT NOT NULL,
  sales_order_id TEXT NOT NULL,
  planned_start TEXT NOT NULL,
  planned_end TEXT NOT NULL,
  actual_end TEXT NOT NULL,
  supervisor_id TEXT NOT NULL,
  status TEXT NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (work_order_id),
  FOREIGN KEY (product_id) REFERENCES products(product_id),
  FOREIGN KEY (sales_order_id) REFERENCES sales_orders(sales_order_id),
  FOREIGN KEY (supervisor_id) REFERENCES employees(employee_id)
);
CREATE TABLE qc_inspections (
  inspection_id TEXT NOT NULL,
  work_order_id TEXT NOT NULL,
  inspector_id TEXT NOT NULL,
  inspection_date TEXT NOT NULL,
  result TEXT NOT NULL,
  defect_count INTEGER NOT NULL,
  _data_label TEXT NOT NULL,
  PRIMARY KEY (inspection_id),
  FOREIGN KEY (work_order_id) REFERENCES work_orders(work_order_id),
  FOREIGN KEY (inspector_id) REFERENCES employees(employee_id)
);
