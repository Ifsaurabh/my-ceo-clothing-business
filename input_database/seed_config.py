# ============================================
# MASTER DATA CONFIG (one-time — do not re-run)
# ============================================
NUM_SUPPLIERS = 9
NUM_EMPLOYEES_INITIAL = 8
NUM_EMPLOYEES_LATE_JOINERS = 4
NUM_PRODUCTS = 11
NUM_INVENTORY_ITEMS = 15
NUM_FESTIVALS = 3

PRODUCT_LIST = ["Shirt", "T-shirt", "Polo T-shirt", "Trousers", "Kurtis",
                "Salwar Suit", "Blouse", "Dupatta", "Leggings", "Jeggings", "Pajamas"]

JOB_ROLES = ["Tailor", "Cutter", "Printer", "Embroidery Operator",
             "QC Inspector", "Packer", "Supervisor"]

RATES = {
    "electricity": 8.50,
    "water": 0.05,
    "meals": 45.00,
    "misc": 10.00
}

# ============================================
# MONTHLY DATA CONFIG (re-run per simulated month)
# ============================================
CUSTOMERS_RANGE = (20, 30)
ORDERS_RANGE = (25, 35)
REPEAT_ORDERS = 5
REPEAT_ORDERS_DELIVERED = 4
REPEAT_ORDERS_DELAYED = 1

GST_MISSING_PROBABILITY = 0.3   # ~30% of customers have no GST

# Attendance realism
LOGIN_TIME_WINDOW = ("08:45", "09:30")
LOGOUT_TIME_WINDOW = ("17:30", "18:30")
PIECES_PER_ROLE_RANGE = {
    "Tailor": (80, 130),
    "Cutter": (100, 150),
    "Printer": (90, 140),
    "Embroidery Operator": (60, 100),
    "QC Inspector": (150, 250),
    "Packer": (120, 180),
    "Supervisor": (0, 0)   # supervisors don't produce pieces
}
ATTENDANCE_ERROR_DAYS = 2   # missing logout or absence, per employee per month

# Utility realism
ELECTRICITY_UNITS_RANGE = (35, 55)
WATER_UNITS_RANGE = (1000, 1400)
MEALS_COUNT_RANGE = (15, 25)
MISC_UNITS_RANGE = (400, 600)
UTILITY_ERROR_DAYS = 2      # missing reading entirely, per month

# Order lifecycle distribution (rough %, based on when in month order was placed)
# Week 1 orders → mostly Delivered/Closed
# Week 2-3 orders → mostly In Production / QC stage
# Week 4 orders → mostly New