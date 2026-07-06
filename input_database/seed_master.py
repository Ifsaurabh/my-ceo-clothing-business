import psycopg2
from dotenv import load_dotenv
import os
import random
from datetime import date, timedelta
from seed_config import PRODUCT_LIST, JOB_ROLES, RATES, NUM_EMPLOYEES_INITIAL, NUM_EMPLOYEES_LATE_JOINERS

load_dotenv()
conn = psycopg2.connect(os.getenv("NEON_DB_URL"))
cur = conn.cursor()

try:
    # ============================================
    # 1. SUPPLIERS (9)
    # ============================================
    suppliers_data = [
        ('Vardhman Textiles', 'Suresh Jain', '9833344455', '9833344456', 'suresh@vardhman.com',
         'Industrial Area Phase 2', 'Ludhiana', 'Punjab', '141003', 'India',
         '03AABCV1234N1Z2', 'AABCV1234N', 'Manufacturer', 'Fabric', 4.5, 7, 'Minor delay in monsoon 2025'),
        ('National Accessories Co.', 'Vikram Singh', '9844455566', None, 'vikram@nationalacc.com',
         'Ring Road Industrial Estate', 'Surat', 'Gujarat', '395002', 'India',
         '24AAACN5678P1Z8', 'AAACN5678P', 'Wholesaler', 'Accessories', 4.2, 5, 'None recorded'),
        ('Raymond Fabrics Distributor', 'Anil Kapoor', '9855566677', '9855566678', 'anil@raymondfab.com',
         'Textile Market Road', 'Bhilwara', 'Rajasthan', '311001', 'India',
         '08AAACR4321Q1Z1', 'AAACR4321Q', 'Manufacturer', 'Fabric', 4.7, 6, 'None recorded'),
        ('Surat Silk House', 'Mahesh Patel', '9866677788', None, 'mahesh@suratsilk.com',
         'Ring Road', 'Surat', 'Gujarat', '395003', 'India',
         '24AABCS8765R1Z3', 'AABCS8765R', 'Manufacturer', 'Fabric', 4.3, 8, 'One late shipment Feb 2026'),
        ('Delhi Button Traders', 'Rakesh Mehta', '9877788899', '9877788800', 'rakesh@delhibutton.com',
         'Sadar Bazaar', 'Delhi', 'Delhi', '110006', 'India',
         '07AABCD2345S1Z6', 'AABCD2345S', 'Wholesaler', 'Accessories', 4.0, 4, 'None recorded'),
        ('Ludhiana Zipper Co.', 'Harpreet Singh', '9888899900', None, 'harpreet@ludhianazipper.com',
         'Industrial Focal Point', 'Ludhiana', 'Punjab', '141010', 'India',
         '03AABCL6789T1Z9', 'AABCL6789T', 'Manufacturer', 'Accessories', 4.4, 5, 'None recorded'),
        ('Mumbai Packaging Solutions', 'Deepak Rao', '9899900011', '9899900012', 'deepak@mumbaipack.com',
         'Andheri MIDC', 'Mumbai', 'Maharashtra', '400093', 'India',
         '27AABCM3456U1Z2', 'AABCM3456U', 'Manufacturer', 'Packaging', 4.6, 3, 'None recorded'),
        ('Jaipur Embroidery Hub', 'Kavita Sharma', '9800011122', None, 'kavita@jaipurembroidery.com',
         'Sanganer Industrial Area', 'Jaipur', 'Rajasthan', '302029', 'India',
         '08AABCJ7890V1Z4', 'AABCJ7890V', 'Manufacturer', 'Accessories', 4.1, 9, 'Delay during Diwali 2025'),
        ('Tirupur Cotton Mills', 'Senthil Kumar', '9811122200', '9811122201', 'senthil@tirupurcotton.com',
         'SIDCO Industrial Estate', 'Tirupur', 'Tamil Nadu', '641604', 'India',
         '33AABCT2345W1Z7', 'AABCT2345W', 'Manufacturer', 'Fabric', 4.8, 6, 'None recorded'),
    ]

    cur.executemany("""
        INSERT INTO suppliers (supplier_name, contact_person, phone_number, alternate_phone_number,
                                email, supplier_address, supplier_city, supplier_state, supplier_pincode,
                                supplier_country, gst_number, pan_number, supplier_category, material_type,
                                quality_rating, avg_delivery_days, past_issues)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, suppliers_data)
    print(f"✅ Suppliers inserted: {len(suppliers_data)}")

    # ============================================
    # 2. EMPLOYEES (8 initial + 4 staggered late joiners = 12)
    # ============================================
    month_start = date(2026, 6, 1)  # adjust to your simulated month

    initial_employees = [
        ('Rahul Sharma', 'Tailor', '9855566677', month_start - timedelta(days=200)),
        ('Aman Verma', 'Cutter', '9866677788', month_start - timedelta(days=180)),
        ('Suresh Yadav', 'Printer', '9877788899', month_start - timedelta(days=150)),
        ('Kavita Devi', 'Embroidery Operator', '9888899900', month_start - timedelta(days=120)),
        ('Manoj Kumar', 'QC Inspector', '9899900011', month_start - timedelta(days=100)),
        ('Sunita Singh', 'Packer', '9800011122', month_start - timedelta(days=90)),
        ('Ramesh Gupta', 'Supervisor', '9811122200', month_start - timedelta(days=250)),
        ('Pooja Rani', 'Tailor', '9822233300', month_start - timedelta(days=80)),
    ]

    late_joiners = [
        ('Deepak Chauhan', 'Cutter', '9833344400', month_start + timedelta(days=6)),
        ('Anita Kumari', 'Packer', '9844455500', month_start + timedelta(days=12)),
        ('Vikas Rawat', 'Tailor', '9855566600', month_start + timedelta(days=18)),
        ('Meena Kumari', 'QC Inspector', '9866677700', month_start + timedelta(days=24)),
    ]

    all_employees = initial_employees + late_joiners

    cur.executemany("""
        INSERT INTO employees (employee_name, job_role, phone_number, joining_date, is_active)
        VALUES (%s, %s, %s, %s, TRUE)
    """, all_employees)
    print(f"✅ Employees inserted: {len(all_employees)} (8 initial + 4 late joiners)")

    # ============================================
    # 3. PRODUCTS (from PRODUCT_LIST config)
    # ============================================
    style_counter = 100
    products_data = []
    for name in PRODUCT_LIST:
        style_counter += 1
        products_data.append((
            name, f"{name} Category", f"SKU-{style_counter}", f"STY-{style_counter}",
            f"{name} Standard", "Summer 2026", "Summer",
            "Unisex" if name in ["T-shirt", "Trousers", "Pajamas"] else
            ("Women" if name in ["Kurtis", "Salwar Suit", "Blouse", "Dupatta", "Leggings"] else "Men")
        ))

    cur.executemany("""
        INSERT INTO products (product_name, product_category, product_sku, style_number,
                               style_name, collection, season, gender)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
    """, products_data)
    print(f"✅ Products inserted: {len(products_data)}")

    # ============================================
    # 4. RATES (from RATES config dict)
    # ============================================
    rates_data = [(item, value, month_start) for item, value in RATES.items()]
    cur.executemany("""
        INSERT INTO rates (item_type, rate_value, effective_from)
        VALUES (%s, %s, %s)
        ON CONFLICT DO NOTHING
    """, rates_data)
    print(f"✅ Rates inserted: {len(rates_data)}")

    # ============================================
    # 5. FESTIVAL CALENDAR (generic, 3 entries)
    # ============================================
    festivals_data = [
        ('Diwali', date(2026, 11, 8), date(2026, 11, 12), 'high'),
        ('Holi', date(2026, 3, 6), date(2026, 3, 6), 'medium'),
        ('Eid', date(2026, 3, 20), date(2026, 3, 20), 'medium'),
    ]
    cur.executemany("""
        INSERT INTO festival_calendar (festival_name, start_date, end_date, demand_impact)
        VALUES (%s,%s,%s,%s)
    """, festivals_data)
    print(f"✅ Festivals inserted: {len(festivals_data)}")

    # ============================================
    # 6. INVENTORY (15 strategically chosen items)
    # ============================================
    inventory_data = [
        ('raw_material', 'Cotton Fabric - White', 'meters', 800, 200),
        ('raw_material', 'Cotton Fabric - Navy Blue', 'meters', 600, 200),
        ('raw_material', 'Cotton Pique - Assorted', 'meters', 400, 150),
        ('raw_material', 'Silk Blend Fabric', 'meters', 250, 100),
        ('raw_material', 'Denim Fabric', 'meters', 300, 100),
        ('raw_material', 'Linen Fabric', 'meters', 200, 80),
        ('accessory', 'Buttons - Standard', 'pieces', 5000, 1000),
        ('accessory', 'Zippers - 7 inch', 'pieces', 1200, 300),
        ('accessory', 'Elastic - 1 inch', 'meters', 900, 200),
        ('accessory', 'Lace Trim', 'meters', 500, 150),
        ('accessory', 'Embroidery Thread - Assorted', 'spools', 300, 60),
        ('accessory', 'Hooks & Eyes', 'pieces', 2000, 400),
        ('packaging', 'Polybags - Medium', 'pieces', 2000, 500),
        ('packaging', 'Cartons - Standard', 'pieces', 400, 100),
        ('packaging', 'Hang Tags', 'pieces', 3000, 600),
    ]
    cur.executemany("""
        INSERT INTO inventory (item_type, item_name, unit, quantity_available, reorder_threshold)
        VALUES (%s,%s,%s,%s,%s)
    """, inventory_data)
    print(f"✅ Inventory items inserted: {len(inventory_data)}")

    conn.commit()
    print("\n🎉 Master data seeded successfully! Run this script only once.")

except Exception as e:
    conn.rollback()
    print("❌ Master seeding failed:", e)

finally:
    cur.close()
    conn.close()