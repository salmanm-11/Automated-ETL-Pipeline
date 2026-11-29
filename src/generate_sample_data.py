"""
Generates realistic retail sales sample datasets across multiple CSV files.
Includes intentional edge cases to test validation and cleansing rules:
- Duplicate records
- Missing values (e.g., missing customer names or shipping costs)
- Mixed date formats (YYYY-MM-DD, DD/MM/YYYY, etc.)
- Inconsistent column names (e.g., whitespace, casing differences)
- Numeric edge cases (negative quantities, invalid zero or negative prices)
"""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

# Seed for deterministic and reproducible data generation
random.seed(42)

REGIONS = {
    "North": [("New York", "NY"), ("Boston", "MA"), ("Philadelphia", "PA")],
    "South": [("Atlanta", "GA"), ("Miami", "FL"), ("Dallas", "TX")],
    "East": [("Pittsburgh", "PA"), ("Baltimore", "MD"), ("Newark", "NJ")],
    "West": [("Los Angeles", "CA"), ("Seattle", "WA"), ("San Francisco", "CA")],
    "Central": [("Chicago", "IL"), ("Detroit", "MI"), ("Minneapolis", "MN")]
}

PRODUCTS = [
    ("PROD-TEC-1001", "Apple MacBook Pro 14", "Technology", "Laptops", 1899.99, 1420.00),
    ("PROD-TEC-1002", "Dell UltraSharp 27 Monitor", "Technology", "Monitors", 449.99, 310.00),
    ("PROD-TEC-1003", "Logitech MX Master 3S Mouse", "Technology", "Accessories", 99.99, 62.00),
    ("PROD-TEC-1004", "Sony WH-1000XM5 Headphones", "Technology", "Audio", 399.99, 275.00),
    ("PROD-FUR-2001", "Ergonomic Mesh Office Chair", "Furniture", "Chairs", 299.99, 180.00),
    ("PROD-FUR-2002", "Standing Desk 60x30", "Furniture", "Desks", 549.99, 360.00),
    ("PROD-FUR-2003", "Solid Oak Bookshelf", "Furniture", "Storage", 219.99, 135.00),
    ("PROD-FUR-2004", "LED Desk Task Lamp", "Furniture", "Furnishings", 49.99, 24.00),
    ("PROD-OFF-3001", "Premium Laser Copy Paper (5 Reams)", "Office Supplies", "Paper", 42.50, 26.00),
    ("PROD-OFF-3002", "Heavy-Duty Cross-Cut Shredder", "Office Supplies", "Equipment", 129.99, 82.00),
    ("PROD-OFF-3003", "Gel Ink Rollerball Pens (Pack of 12)", "Office Supplies", "Pens", 18.99, 9.50),
    ("PROD-OFF-3004", "Expandable Accordion File Folder", "Office Supplies", "Storage", 14.99, 7.20),
]

SEGMENTS = ["Consumer", "Corporate", "Home Office"]
PAYMENT_METHODS = ["Credit Card", "PayPal", "Bank Transfer", "Debit Card"]

CUSTOMERS = [
    ("CUST-101", "Alice Johnson"),
    ("CUST-102", "Bob Martinez"),
    ("CUST-103", "Catherine Lee"),
    ("CUST-104", "David Kim"),
    ("CUST-105", "Emma Watson"),
    ("CUST-106", "Frank Miller"),
    ("CUST-107", "Grace Hopper"),
    ("CUST-108", "Henry Ford"),
    ("CUST-109", "Isabella Garcia"),
    ("CUST-110", "Jack Robinson"),
    ("CUST-111", "Kelly Clark"),
    ("CUST-112", "Liam Smith"),
    ("CUST-113", "Mia Davis"),
    ("CUST-114", "Noah Wilson"),
    ("CUST-115", "Olivia Brown"),
]

def generate_dataset_batch(batch_name: str, num_records: int, output_path: Path):
    start_date = datetime(2024, 1, 1)
    
    # Headers with realistic casing/whitespace variations to test standardization
    headers = [
        "Order_ID", "Order Date", "Customer_ID", "Customer Name", "Customer_Segment",
        "Product_ID", "Product Name", "Category", "Sub_Category",
        "Region", "City", "State", "Quantity", "Unit_Price",
        "Discount", "Shipping_Cost", "Payment_Method"
    ]
    
    rows = []
    
    for i in range(1, num_records + 1):
        order_num = 1000 + (i if batch_name == "batch_1" else i + 500)
        order_id = f"ORD-2024-{order_num}"
        
        # Random date within 2024
        days_offset = random.randint(0, 360)
        dt = start_date + timedelta(days=days_offset)
        
        # Introduce date format variations
        date_variant = random.random()
        if date_variant < 0.70:
            date_str = dt.strftime("%Y-%m-%d")
        elif date_variant < 0.85:
            date_str = dt.strftime("%m/%d/%Y")
        elif date_variant < 0.95:
            date_str = dt.strftime("%d-%m-%Y")
        else:
            date_str = "INVALID_DATE"  # Intentional invalid date to test validation
        
        cust_id, cust_name = random.choice(CUSTOMERS)
        segment = random.choice(SEGMENTS)
        
        prod_id, prod_name, cat, sub_cat, unit_price, cost_price = random.choice(PRODUCTS)
        
        region_key = random.choice(list(REGIONS.keys()))
        city, state = random.choice(REGIONS[region_key])
        
        qty = random.randint(1, 10)
        discount = round(random.choice([0.0, 0.05, 0.10, 0.15, 0.20]), 2)
        shipping = round(random.uniform(5.0, 35.0), 2)
        payment = random.choice(PAYMENT_METHODS)
        
        # Introduce intentional edge cases (anomalies) for testing pipeline robustness
        # Case 1: Missing customer name
        if i % 45 == 0:
            cust_name = ""
        
        # Case 2: Negative quantity
        if i % 67 == 0:
            qty = -qty
            
        # Case 3: Invalid negative or zero unit price
        if i % 73 == 0:
            unit_price = -10.0
            
        # Case 4: Missing shipping cost
        if i % 55 == 0:
            shipping = ""
            
        # Case 5: Missing payment method
        if i % 83 == 0:
            payment = ""
            
        rows.append([
            order_id, date_str, cust_id, cust_name, segment,
            prod_id, prod_name, cat, sub_cat,
            region_key, city, state, qty, unit_price,
            discount, shipping, payment
        ])
        
        # Case 6: Duplicate record insertion
        if i in [15, 42, 108]:
            rows.append(rows[-1].copy())
            
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
        
    print(f"Generated {len(rows)} records in: {output_path}")

if __name__ == "__main__":
    raw_dir = Path("data/raw")
    generate_dataset_batch("batch_1", 250, raw_dir / "retail_sales_2024_part1.csv")
    generate_dataset_batch("batch_2", 250, raw_dir / "retail_sales_2024_part2.csv")
