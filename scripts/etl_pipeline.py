import pandas as pd
import numpy as np
import sqlite3
import os

RAW = "data/raw"
PROC = "data/processed"
os.makedirs(PROC, exist_ok=True)

print("="*50)
print("OLIST ETL PIPELINE STARTING")
print("="*50)

print("\n[1] Loading datasets...")
orders    = pd.read_csv(f"{RAW}/olist_orders_dataset.csv")
items     = pd.read_csv(f"{RAW}/olist_order_items_dataset.csv")
customers = pd.read_csv(f"{RAW}/olist_customers_dataset.csv")
sellers   = pd.read_csv(f"{RAW}/olist_sellers_dataset.csv")
products  = pd.read_csv(f"{RAW}/olist_products_dataset.csv")
payments  = pd.read_csv(f"{RAW}/olist_order_payments_dataset.csv")
reviews   = pd.read_csv(f"{RAW}/olist_order_reviews_dataset.csv")
cat_trans = pd.read_csv(f"{RAW}/product_category_name_translation.csv")

print(f"  Orders:    {len(orders):,}")
print(f"  Items:     {len(items):,}")
print(f"  Customers: {len(customers):,}")
print(f"  Products:  {len(products):,}")
print(f"  Payments:  {len(payments):,}")
print(f"  Reviews:   {len(reviews):,}")

print("\n[2] Cleaning orders...")
date_cols = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]
for col in date_cols:
    orders[col] = pd.to_datetime(orders[col], errors="coerce")

orders = orders.drop_duplicates(subset=["order_id"])
orders["delivery_days"] = (
    orders["order_delivered_customer_date"] -
    orders["order_purchase_timestamp"]
).dt.days
orders["is_late"] = (
    orders["order_delivered_customer_date"] >
    orders["order_estimated_delivery_date"]
).astype("Int64")
orders["delay_days"] = (
    orders["order_delivered_customer_date"] -
    orders["order_estimated_delivery_date"]
).dt.days.clip(lower=0)
orders["order_year_month"] = (
    orders["order_purchase_timestamp"]
    .dt.to_period("M").astype(str)
)
orders["order_year"]    = orders["order_purchase_timestamp"].dt.year
orders["order_month"]   = orders["order_purchase_timestamp"].dt.month
orders["order_quarter"] = orders["order_purchase_timestamp"].dt.quarter
print("  Orders cleaned successfully")

print("\n[3] Cleaning order items...")
items = items.drop_duplicates()
items = items[(items["price"] > 0) & (items["freight_value"] >= 0)]
print(f"  Clean items: {len(items):,}")

print("\n[4] Cleaning products...")
products = products.drop_duplicates(subset=["product_id"])
products = products.merge(cat_trans, on="product_category_name", how="left")
products["product_category_name_english"] = (
    products["product_category_name_english"].fillna("Other")
)
print(f"  Clean products: {len(products):,}")

print("\n[5] Cleaning reviews...")
reviews = reviews.drop_duplicates(subset=["review_id"])
reviews = reviews[
    (reviews["review_score"] >= 1) &
    (reviews["review_score"] <= 5)
]
reviews = reviews.drop_duplicates(subset=["order_id"], keep="first")
print(f"  Clean reviews: {len(reviews):,}")

print("\n[6] Cleaning payments...")
payments = payments.drop_duplicates()
payments = payments[payments["payment_value"] > 0]
print(f"  Clean payments: {len(payments):,}")

print("\n[7] Building master analytical table...")
order_revenue = items.groupby("order_id").agg(
    order_revenue=("price", "sum"),
    order_freight=("freight_value", "sum"),
    item_count=("order_item_id", "count")
).reset_index()

pay_agg = payments.groupby("order_id").agg(
    payment_value=("payment_value", "sum"),
    payment_type=("payment_type", "first"),
    payment_installments=("payment_installments", "max")
).reset_index()

order_seller = (
    items.groupby("order_id")["seller_id"]
    .first().reset_index()
)

item_cat = items.merge(
    products[["product_id", "product_category_name_english"]],
    on="product_id", how="left"
)
order_cat = (
    item_cat.sort_values("price", ascending=False)
    .drop_duplicates("order_id")
    [["order_id", "product_category_name_english"]]
)

master = orders.merge(
    customers[["customer_id","customer_state","customer_city"]],
    on="customer_id", how="left"
)
master = master.merge(order_revenue, on="order_id", how="left")
master = master.merge(pay_agg, on="order_id", how="left")
master = master.merge(order_seller, on="order_id", how="left")
master = master.merge(
    sellers[["seller_id","seller_state"]],
    on="seller_id", how="left"
)
master = master.merge(order_cat, on="order_id", how="left")
master = master.merge(
    reviews[["order_id","review_score"]],
    on="order_id", how="left"
)

master["freight_pct"] = np.where(
    master["order_revenue"] > 0,
    (master["order_freight"] / master["order_revenue"] * 100).round(2),
    np.nan
)
master["product_category_name_english"] = (
    master["product_category_name_english"].fillna("Other")
)

master.to_csv(f"{PROC}/master_analytical_table.csv", index=False)
print(f"  Master table: {len(master):,} rows, {master.shape[1]} columns")

print("\n[8] Saving to SQLite database...")
conn = sqlite3.connect(f"{PROC}/olist.db")
master.to_sql("master", conn, if_exists="replace", index=False)
orders.to_sql("orders", conn, if_exists="replace", index=False)
items.to_sql("order_items", conn, if_exists="replace", index=False)
customers.to_sql("customers", conn, if_exists="replace", index=False)
sellers.to_sql("sellers", conn, if_exists="replace", index=False)
products.to_sql("products", conn, if_exists="replace", index=False)
payments.to_sql("payments", conn, if_exists="replace", index=False)
reviews.to_sql("reviews", conn, if_exists="replace", index=False)
conn.close()
print("  Database saved!")

print("\n" + "="*50)
print("KPI SUMMARY")
print("="*50)
delivered = master[master["order_status"] == "delivered"]
print(f"  Total Orders:       {len(master):,}")
print(f"  Delivered Orders:   {len(delivered):,}")
print(f"  Total Revenue:      R$ {master['order_revenue'].sum():,.2f}")
print(f"  Avg Order Value:    R$ {master['order_revenue'].mean():,.2f}")
print(f"  Late Delivery Rate: {master['is_late'].mean()*100:.1f}%")
print(f"  Avg Delivery Days:  {master['delivery_days'].mean():.1f}")
print(f"  Avg Review Score:   {master['review_score'].mean():.2f}")
print("\nETL Pipeline Complete!")