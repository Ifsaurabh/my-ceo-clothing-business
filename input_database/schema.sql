-- Master data 

-- Customers
CREATE TABLE IF NOT EXISTS customers (
    customer_id SERIAL PRIMARY KEY,
    customer_name VARCHAR(255) NOT NULL,
    contact_person VARCHAR(100),
    phone_number VARCHAR(20) NOT NULL,
    alternate_phone_number VARCHAR(20),
    email VARCHAR(255),
    gst_number VARCHAR(20),
    pan_number VARCHAR(20),
    customer_category VARCHAR(50),
    billing_address TEXT,
    billing_city VARCHAR(50),
    billing_state VARCHAR(50),
    billing_pincode VARCHAR(10) ,
    billing_country VARCHAR(50),
    shipping_address TEXT,
    shipping_city VARCHAR(50),
    shipping_state VARCHAR(50),
    shipping_pincode VARCHAR(10),
    shipping_country VARCHAR(50),
    delivery_contact_person VARCHAR(100),
    delivery_phone_number VARCHAR(20),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);


-- Suppliers
CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id SERIAL PRIMARY KEY,
    supplier_name VARCHAR(255) NOT NULL,
    contact_person VARCHAR(100),
    phone_number VARCHAR(20) NOT NULL,
    alternate_phone_number VARCHAR(20),
    email VARCHAR(255),
    supplier_address TEXT,
    supplier_city VARCHAR(50),
    supplier_state VARCHAR(50),
    supplier_pincode VARCHAR(10),
    supplier_country VARCHAR(50),
    gst_number VARCHAR(20),
    pan_number VARCHAR(20),
    supplier_category VARCHAR(50),
    material_type VARCHAR(100),
    quality_rating NUMERIC(3, 2),
    avg_delivery_days INT,
    past_issues TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);


-- Employees
CREATE TABLE IF NOT EXISTS employees (
    employee_id SERIAL PRIMARY KEY,
    employee_name VARCHAR(100) NOT NULL,
    job_role VARCHAR(50),
    phone_number VARCHAR(20),
    joining_date DATE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Products
CREATE TABLE IF NOT EXISTS products (
    product_id SERIAL PRIMARY KEY,
    product_name VARCHAR(150) NOT NULL,
    product_category VARCHAR(100),
    product_sku VARCHAR(50) UNIQUE,
    style_number VARCHAR(50),
    style_name VARCHAR(100),
    collection VARCHAR(100),
    season VARCHAR(20),
    gender VARCHAR(20),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Orders
CREATE TABLE IF NOT EXISTS orders (
    order_id SERIAL PRIMARY KEY,
    order_date DATE DEFAULT CURRENT_DATE,
    order_type VARCHAR(20),
    order_source VARCHAR(30),
    priority VARCHAR(20),
    customer_id INT REFERENCES customers(customer_id),
    product_id INT REFERENCES products(product_id),
    total_quantity INT,
    order_status VARCHAR(30) DEFAULT 'New',
    payment_status VARCHAR(30) DEFAULT 'Pending',
    production_status VARCHAR(30) DEFAULT 'Not Started',
    qc_status VARCHAR(30) DEFAULT 'Pending',
    dispatch_status VARCHAR(30) DEFAULT 'Not Dispatched',
    delivery_status VARCHAR(30) DEFAULT 'Not Delivered',
    completion_date DATE,
    closed_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);


-- ORDER SIZES
CREATE TABLE IF NOT EXISTS order_sizes (
    size_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id),
    size_chart_used VARCHAR(50),
    xs_qty INT DEFAULT 0,
    s_qty INT DEFAULT 0,
    m_qty INT DEFAULT 0,
    l_qty INT DEFAULT 0,
    xl_qty INT DEFAULT 0,
    x2l_qty INT DEFAULT 0,
    x3l_qty INT DEFAULT 0,
    x4l_qty INT DEFAULT 0,
    x5l_qty INT DEFAULT 0,
    custom_sizes JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);


-- GARMENT SPECIFICATION
CREATE TABLE IF NOT EXISTS garment_spec (
    spec_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id),
    fabric_type VARCHAR(100),
    fabric_composition VARCHAR(100),
    fabric_supplier_id INT REFERENCES suppliers(supplier_id),
    fabric_lot_number VARCHAR(50),
    gsm INT,
    fabric_color_code VARCHAR(20),
    pantone_code VARCHAR(20),
    wash_type VARCHAR(50),
    finish_type VARCHAR(50),
    pattern VARCHAR(50),
    fit VARCHAR(30),
    sleeve_type VARCHAR(30),
    neck_type VARCHAR(30),
    closure_type VARCHAR(30),
    pocket_type VARCHAR(30),
    lining VARCHAR(50),
    rib_type VARCHAR(30),
    created_at TIMESTAMP DEFAULT NOW()
);


-- CUSTOMIZATION & BRANDING
CREATE TABLE IF NOT EXISTS customization (
    customization_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id),
    printing_required BOOLEAN DEFAULT FALSE,
    print_method VARCHAR(30),
    print_location VARCHAR(50),
    print_size VARCHAR(30),
    print_colors VARCHAR(50),
    embroidery_required BOOLEAN DEFAULT FALSE,
    embroidery_location VARCHAR(50),
    embroidery_size VARCHAR(30),
    embroidery_colors VARCHAR(50),
    applique BOOLEAN DEFAULT FALSE,
    heat_transfer BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);


-- BRANDING & LABELS
CREATE TABLE IF NOT EXISTS branding (
    branding_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id),
    brand_label BOOLEAN DEFAULT FALSE,
    neck_label BOOLEAN DEFAULT FALSE,
    woven_label BOOLEAN DEFAULT FALSE,
    size_label BOOLEAN DEFAULT FALSE,
    care_label BOOLEAN DEFAULT FALSE,
    hang_tag BOOLEAN DEFAULT FALSE,
    barcode VARCHAR(50),
    qr_code VARCHAR(50),
    sticker BOOLEAN DEFAULT FALSE,
    custom_packaging BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);


-- ACCESSORIES & INVENTORY
CREATE TABLE IF NOT EXISTS order_accessories (
    acc_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id),
    accessory_type VARCHAR(50),
    quantity_required INT
);


-- INVENTORY
CREATE TABLE IF NOT EXISTS inventory (
    inventory_id SERIAL PRIMARY KEY,
    item_type VARCHAR(30),
    item_name VARCHAR(100),
    unit VARCHAR(20),
    quantity_available NUMERIC(10,2),
    reorder_threshold NUMERIC(10,2),
    last_updated TIMESTAMP DEFAULT NOW()
);


-- ORDER INVENTORY CHECK
CREATE TABLE IF NOT EXISTS order_inventory_check (
    check_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id),
    fabric_available NUMERIC(10,2),
    fabric_issued NUMERIC(10,2),
    fabric_balance NUMERIC(10,2),
    accessories_issued JSONB,
    accessories_balance JSONB,
    stock_status VARCHAR(20),
    checked_at TIMESTAMP DEFAULT NOW()
);


-- PURCHASE ORDERS
CREATE TABLE IF NOT EXISTS purchase_orders (
    po_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id),
    supplier_id INT REFERENCES suppliers(supplier_id),
    material_type VARCHAR(50),
    quantity NUMERIC(10,2),
    unit_price NUMERIC(10,2),
    total_cost NUMERIC(10,2),
    po_status VARCHAR(30) DEFAULT 'Draft',
    owner_approved BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);


-- PRODUCTION & QC
CREATE TABLE IF NOT EXISTS production_tracking (
    prod_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id),
    production_order_number VARCHAR(50),
    factory_name VARCHAR(100),
    production_unit VARCHAR(50),
    cutting_start_date DATE,
    cutting_complete_date DATE,
    stitching_start_date DATE,
    stitching_complete_date DATE,
    printing_start_date DATE,
    printing_complete_date DATE,
    embroidery_start_date DATE,
    embroidery_complete_date DATE,
    washing_date DATE,
    ironing_date DATE,
    finishing_date DATE,
    packing_date DATE
);


-- DAILY ATTENDANCE
CREATE TABLE IF NOT EXISTS daily_attendance (
    employee_id INT REFERENCES employees(employee_id),
    report_date DATE DEFAULT CURRENT_DATE,
    log_in_time TIME,
    log_out_time TIME,
    working_hours NUMERIC(4,2) GENERATED ALWAYS AS (
        ROUND(EXTRACT(EPOCH FROM (log_out_time - log_in_time)) / 3600.0, 2)
    ) STORED,
    pieces_completed INT,
    order_id INT REFERENCES orders(order_id),
    supervisor_name VARCHAR(100),
    created_at TIMESTAMP DEFAULT NOW(),
    PRIMARY KEY (employee_id, report_date)
);


-- DAILY UTILITY
CREATE TABLE IF NOT EXISTS daily_utility (
    report_date DATE PRIMARY KEY DEFAULT CURRENT_DATE,
    electricity_units NUMERIC(10,2),
    water_units NUMERIC(10,2),
    meals_count INT,
    misc_units NUMERIC(10,2),
    electricity_rate NUMERIC(10,2),
    water_rate NUMERIC(10,2),
    meals_rate NUMERIC(10,2),
    misc_rate NUMERIC(10,2),
    electricity_cost NUMERIC(10,2) GENERATED ALWAYS AS (electricity_units * electricity_rate) STORED,
    water_cost NUMERIC(10,2) GENERATED ALWAYS AS (water_units * water_rate) STORED,
    meals_cost NUMERIC(10,2) GENERATED ALWAYS AS (meals_count * meals_rate) STORED,
    misc_cost NUMERIC(10,2) GENERATED ALWAYS AS (misc_units * misc_rate) STORED,
    total_cost NUMERIC(10,2) GENERATED ALWAYS AS (
        COALESCE(electricity_units * electricity_rate, 0) +
        COALESCE(water_units * water_rate, 0) +
        COALESCE(meals_count * meals_rate, 0) +
        COALESCE(misc_units * misc_rate, 0)
    ) STORED,
    recorded_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT NOW()
);


-- utility rates
CREATE TABLE IF NOT EXISTS rates (
    rate_id SERIAL PRIMARY KEY,
    item_type VARCHAR(30) NOT NULL,       -- electricity, water, meals, misc
    rate_value NUMERIC(10,2) NOT NULL,
    effective_from DATE NOT NULL DEFAULT CURRENT_DATE,
    effective_to DATE,                     -- NULL means "still active"
    created_at TIMESTAMP DEFAULT NOW()
);


-- QUALITY CONTROL
CREATE TABLE IF NOT EXISTS quality_control (
    qc_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id),
    qc_date DATE,
    qc_inspector VARCHAR(100),
    defect_count INT DEFAULT 0,
    rework_required BOOLEAN DEFAULT FALSE,
    final_approval BOOLEAN DEFAULT FALSE
);


-- PACKAGING & DELIVERY
CREATE TABLE IF NOT EXISTS packaging (
    packaging_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id),
    packing_type VARCHAR(30),
    polybag_required BOOLEAN DEFAULT FALSE,
    box_required BOOLEAN DEFAULT FALSE,
    carton_size VARCHAR(30),
    carton_count INT,
    pieces_per_carton INT,
    packing_instructions TEXT
);


-- DELIVERY
CREATE TABLE IF NOT EXISTS delivery (
    delivery_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id),
    expected_delivery_date DATE,
    dispatch_date DATE,
    delivery_date DATE,
    courier_name VARCHAR(50),
    transport_name VARCHAR(50),
    vehicle_number VARCHAR(20),
    tracking_number VARCHAR(50),
    delivery_proof TEXT
);


-- PRICING & PAYMENT
CREATE TABLE IF NOT EXISTS pricing (
    pricing_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id),
    unit_price NUMERIC(10,2),
    fabric_cost NUMERIC(10,2),
    printing_cost NUMERIC(10,2),
    embroidery_cost NUMERIC(10,2),
    stitching_cost NUMERIC(10,2),
    packing_cost NUMERIC(10,2),
    shipping_charges NUMERIC(10,2),
    discount NUMERIC(10,2),
    gst_percent NUMERIC(5,2),
    tax_amount NUMERIC(10,2),
    total_amount NUMERIC(10,2),
    currency VARCHAR(10) DEFAULT 'INR'
);


-- PAYMENTS
CREATE TABLE IF NOT EXISTS payments (
    payment_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id),
    advance_amount NUMERIC(10,2),
    advance_date DATE,
    payment_method VARCHAR(30),
    payment_status VARCHAR(30) DEFAULT 'Pending',
    balance_amount NUMERIC(10,2),
    due_date DATE,
    invoice_number VARCHAR(50),
    invoice_date DATE
);


-- RETURNS, DOCUMENTS, INTERNAL TRACKING
CREATE TABLE IF NOT EXISTS returns_issues (
    return_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id),
    return_requested BOOLEAN DEFAULT FALSE,
    return_reason TEXT,
    replacement_required BOOLEAN DEFAULT FALSE,
    complaint_details TEXT
);


-- DOCUMENTS
CREATE TABLE IF NOT EXISTS documents (
    doc_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id),
    doc_type VARCHAR(30),
    doc_number VARCHAR(50),
    doc_url TEXT
);


-- INTERNAL TRACKING
CREATE TABLE IF NOT EXISTS internal_tracking (
    tracking_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id),
    assigned_supervisor VARCHAR(100),
    assigned_tailor VARCHAR(100),
    assigned_printer VARCHAR(100),
    assigned_qc VARCHAR(100),
    internal_notes TEXT,
    customer_notes TEXT,
    special_instructions TEXT
);


-- Festival Calendar
CREATE TABLE IF NOT EXISTS festival_calendar (
    calendar_id SERIAL PRIMARY KEY,
    festival_name VARCHAR(100),
    start_date DATE,
    end_date DATE,
    demand_impact VARCHAR(20)
);


-- Error Log
CREATE TABLE IF NOT EXISTS error_log (
    error_id SERIAL PRIMARY KEY,
    agent_name VARCHAR(100),
    error_type VARCHAR(30),
    error_message TEXT,
    order_id INT REFERENCES orders(order_id),
    logged_at TIMESTAMP DEFAULT NOW()
);


-- Chatbot Interactions
CREATE TABLE IF NOT EXISTS chatbot_interactions (
    interaction_id SERIAL PRIMARY KEY,
    interaction_mode VARCHAR(20),
    owner_message TEXT,
    system_response TEXT,
    logged_at TIMESTAMP DEFAULT NOW()
);