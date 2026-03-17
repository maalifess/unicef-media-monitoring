import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from datetime import datetime, timedelta
import random

DB_USER = "postgres"
DB_PASS = "Labali20_04"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "unicef_monitoring"

engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

random.seed(42)
np.random.seed(42)

cities = {
    "Sindh":       ["Karachi", "Hyderabad", "Sukkur", "Larkana"],
    "Punjab":      ["Lahore", "Faisalabad", "Rawalpindi", "Multan", "Gujranwala"],
    "KPK":         ["Peshawar", "Abbottabad", "Mardan", "Swat"],
    "Balochistan": ["Quetta", "Gwadar", "Turbat"],
    "Islamabad":   ["Islamabad"],
}

categories = {
    "Electronics":   [("iPhone 15", 85000),       ("Samsung Galaxy S24", 75000),
                      ("Laptop HP", 95000),         ("Wireless Earbuds", 8000),
                      ("Smart Watch", 25000),       ("Tablet", 45000)],
    "Fashion":       [("Men Shalwar Kameez", 2500), ("Women Kurta", 3200),
                      ("Sneakers Nike", 12000),     ("Handbag", 8500),
                      ("Winter Jacket", 6500),      ("Jeans", 4500)],
    "Home & Living": [("Rice Cooker", 4500),        ("Ceiling Fan", 8500),
                      ("Bed Sheet Set", 3200),       ("Sofa Cover", 2800),
                      ("Kitchen Set", 6500),         ("Curtains", 2200)],
    "Books":         [("IELTS Preparation", 1800),  ("Python Programming", 2500),
                      ("Urdu Novel", 800),           ("CSS Guide", 3200),
                      ("Data Science Book", 2800),   ("Business English", 1500)],
    "Beauty":        [("Face Cream", 1200),          ("Perfume", 4500),
                      ("Hair Oil", 800),             ("Makeup Kit", 6500),
                      ("Sunscreen", 1500),           ("Shampoo", 900)],
    "Sports":        [("Cricket Bat", 4500),         ("Football", 2800),
                      ("Gym Gloves", 1200),          ("Yoga Mat", 2200),
                      ("Badminton Set", 3500),       ("Running Shoes", 9500)],
}

payment_methods = ["Credit Card", "Debit Card", "EasyPaisa", "JazzCash", "Cash on Delivery"]
statuses        = ["Delivered", "Delivered", "Delivered", "Returned", "Cancelled"]

rows = []
start_date = datetime(2024, 1, 1)

for i in range(1, 1001):
    province   = random.choice(list(cities.keys()))
    city       = random.choice(cities[province])
    category   = random.choice(list(categories.keys()))
    product, base_price = random.choice(categories[category])
    quantity   = random.choices([1, 2, 3, 4, 5], weights=[50, 25, 12, 8, 5])[0]
    unit_price   = round(base_price * random.uniform(0.9, 1.1), -1)
    total_amount = round(unit_price * quantity, -1)
    order_date   = start_date + timedelta(days=random.randint(0, 364))

    rows.append({
        "order_id":           f"ORD-{i:04d}",
        "order_date":         order_date.strftime("%Y-%m-%d"),
        "city":               city,
        "province":           province,
        "category":           category,
        "product_name":       product,
        "quantity":           quantity,
        "unit_price":         unit_price,
        "total_amount":       total_amount,
        "payment_method":     random.choice(payment_methods),
        "status":             random.choices(statuses, weights=[70, 70, 70, 15, 10])[0],
        "customer_age":       random.randint(18, 60),
        "is_repeat_customer": random.choice([True, False]),
    })

df = pd.DataFrame(rows)
df["order_date"] = pd.to_datetime(df["order_date"])

print(f"Generated {len(df)} orders")
print(f"Columns: {list(df.columns)}")
print(f"\nSample data:")
print(df.head(5).to_string())

df.to_sql("ecommerce_orders", engine, if_exists="replace", index=False)
print(f"\nDone — table 'ecommerce_orders' loaded into PostgreSQL.")