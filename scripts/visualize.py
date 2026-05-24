import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sqlite3
import os

DB  = "data/processed/olist.db"
VIS = "visuals"
os.makedirs(VIS, exist_ok=True)

conn = sqlite3.connect(DB)

def query(sql):
    return pd.read_sql_query(sql, conn)

print("Generating visualizations...")

# ── CHART 1: Monthly Revenue Trend ──────────────────────────
df = query("""
    SELECT order_year_month, 
           COUNT(DISTINCT order_id) AS orders,
           ROUND(SUM(order_revenue),2) AS revenue
    FROM master
    WHERE order_status IN ('delivered','shipped','processing')
    AND order_year_month IS NOT NULL
    GROUP BY order_year_month
    ORDER BY order_year_month
""")

fig, ax1 = plt.subplots(figsize=(14, 5))
ax1.fill_between(range(len(df)), df["revenue"],
                 alpha=0.3, color="#0D9488")
ax1.plot(range(len(df)), df["revenue"],
         color="#0D9488", linewidth=2)
ax1.set_xticks(range(len(df)))
ax1.set_xticklabels(df["order_year_month"],
                    rotation=45, ha="right", fontsize=8)
ax1.set_ylabel("Revenue (R$)", color="#0D9488")
ax1.set_title("Monthly Revenue Trend", fontsize=14,
              fontweight="bold", pad=15)

ax2 = ax1.twinx()
ax2.plot(range(len(df)), df["orders"],
         color="#F59E0B", linewidth=2,
         linestyle="--", label="Orders")
ax2.set_ylabel("Number of Orders", color="#F59E0B")

plt.tight_layout()
plt.savefig(f"{VIS}/01_monthly_revenue.png",
            dpi=150, bbox_inches="tight")
plt.close()
print("  Chart 1 saved: Monthly Revenue Trend")

# ── CHART 2: Top 10 Categories by Revenue ───────────────────
df = query("""
    SELECT product_category_name_english AS category,
           ROUND(SUM(order_revenue),2)   AS revenue,
           COUNT(DISTINCT order_id)      AS orders
    FROM master
    WHERE order_status IN ('delivered','shipped')
    AND product_category_name_english != 'Other'
    GROUP BY category
    ORDER BY revenue DESC
    LIMIT 10
""")

fig, ax = plt.subplots(figsize=(10, 6))
colors = ["#0D9488","#14B8A6","#2DD4BF","#5EEAD4","#99F6E4",
          "#F59E0B","#FBBF24","#FCD34D","#FDE68A","#FEF3C7"]
bars = ax.barh(df["category"][::-1],
               df["revenue"][::-1], color=colors)
ax.set_xlabel("Revenue (R$)")
ax.set_title("Top 10 Product Categories by Revenue",
             fontsize=14, fontweight="bold", pad=15)
for bar, val in zip(bars, df["revenue"][::-1]):
    ax.text(bar.get_width() + 5000, bar.get_y() +
            bar.get_height()/2,
            f"R${val:,.0f}", va="center", fontsize=8)
plt.tight_layout()
plt.savefig(f"{VIS}/02_top_categories.png",
            dpi=150, bbox_inches="tight")
plt.close()
print("  Chart 2 saved: Top Categories")

# ── CHART 3: Orders by Customer State ───────────────────────
df = query("""
    SELECT customer_state,
           COUNT(DISTINCT order_id) AS orders,
           ROUND(SUM(order_revenue),2) AS revenue
    FROM master
    WHERE order_status IN ('delivered','shipped')
    GROUP BY customer_state
    ORDER BY orders DESC
    LIMIT 12
""")

fig, ax = plt.subplots(figsize=(10, 5))
ax.bar(df["customer_state"], df["orders"], color="#3B82F6")
ax.set_xlabel("Customer State")
ax.set_ylabel("Number of Orders")
ax.set_title("Orders by Customer State (Top 12)",
             fontsize=14, fontweight="bold", pad=15)
for i, (state, val) in enumerate(
        zip(df["customer_state"], df["orders"])):
    ax.text(i, val + 100, f"{val:,}",
            ha="center", fontsize=7)
plt.tight_layout()
plt.savefig(f"{VIS}/03_orders_by_state.png",
            dpi=150, bbox_inches="tight")
plt.close()
print("  Chart 3 saved: Orders by State")

# ── CHART 4: Payment Type Distribution ──────────────────────
df = query("""
    SELECT payment_type,
           COUNT(*) AS count
    FROM master
    WHERE payment_type IS NOT NULL
    GROUP BY payment_type
    ORDER BY count DESC
""")

colors = ["#0D9488","#3B82F6","#F59E0B","#EF4444"]
fig, ax = plt.subplots(figsize=(7, 7))
wedges, texts, autotexts = ax.pie(
    df["count"],
    labels=df["payment_type"],
    autopct="%1.1f%%",
    colors=colors,
    startangle=90,
    wedgeprops={"edgecolor": "white", "linewidth": 2}
)
ax.set_title("Payment Type Distribution",
             fontsize=14, fontweight="bold", pad=15)
plt.tight_layout()
plt.savefig(f"{VIS}/04_payment_types.png",
            dpi=150, bbox_inches="tight")
plt.close()
print("  Chart 4 saved: Payment Types")

# ── CHART 5: Delivery Delay vs Review Score ──────────────────
df = query("""
    SELECT
        CASE
            WHEN is_late = 0 THEN 'On Time'
            WHEN delay_days <= 3 THEN 'Late 1-3 Days'
            WHEN delay_days <= 7 THEN 'Late 4-7 Days'
            ELSE 'Late 8+ Days'
        END AS delivery_bucket,
        ROUND(AVG(review_score), 2) AS avg_review,
        COUNT(*) AS orders
    FROM master
    WHERE order_status = 'delivered'
    AND review_score IS NOT NULL
    GROUP BY delivery_bucket
    ORDER BY avg_review DESC
""")

colors = ["#10B981","#F59E0B","#F97316","#EF4444"]
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(df["delivery_bucket"],
              df["avg_review"], color=colors)
ax.set_ylim(0, 5.5)
ax.set_ylabel("Average Review Score")
ax.set_title("Delivery Timeliness vs Review Score",
             fontsize=14, fontweight="bold", pad=15)
for bar, val in zip(bars, df["avg_review"]):
    ax.text(bar.get_x() + bar.get_width()/2,
            bar.get_height() + 0.05,
            f"{val:.2f}", ha="center",
            fontweight="bold", fontsize=11)
ax.axhline(y=4.0, color="gray",
           linestyle="--", alpha=0.5, label="Score = 4.0")
plt.tight_layout()
plt.savefig(f"{VIS}/05_delay_vs_review.png",
            dpi=150, bbox_inches="tight")
plt.close()
print("  Chart 5 saved: Delay vs Review Score")

# ── CHART 6: Review Score Distribution ──────────────────────
df = query("""
    SELECT review_score,
           COUNT(*) AS count
    FROM master
    WHERE review_score IS NOT NULL
    GROUP BY review_score
    ORDER BY review_score
""")

colors = ["#EF4444","#F97316","#F59E0B",
          "#84CC16","#10B981"]
fig, ax = plt.subplots(figsize=(7, 5))
bars = ax.bar(df["review_score"].astype(str),
              df["count"], color=colors)
ax.set_xlabel("Review Score")
ax.set_ylabel("Number of Reviews")
ax.set_title("Review Score Distribution",
             fontsize=14, fontweight="bold", pad=15)
for bar, val in zip(bars, df["count"]):
    ax.text(bar.get_x() + bar.get_width()/2,
            bar.get_height() + 50,
            f"{val:,}", ha="center", fontsize=10)
plt.tight_layout()
plt.savefig(f"{VIS}/06_review_distribution.png",
            dpi=150, bbox_inches="tight")
plt.close()
print("  Chart 6 saved: Review Distribution")

# ── CHART 7: Late Delivery Rate by Seller State ──────────────
df = query("""
    SELECT seller_state,
           ROUND(AVG(is_late)*100, 1) AS late_pct,
           COUNT(DISTINCT order_id)   AS orders
    FROM master
    WHERE order_status = 'delivered'
    AND seller_state IS NOT NULL
    GROUP BY seller_state
    HAVING orders >= 100
    ORDER BY late_pct DESC
    LIMIT 10
""")

fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.bar(df["seller_state"],
              df["late_pct"], color="#EF4444")
ax.set_xlabel("Seller State")
ax.set_ylabel("Late Delivery Rate (%)")
ax.set_title("Late Delivery Rate by Seller State (Top 10)",
             fontsize=14, fontweight="bold", pad=15)
for bar, val in zip(bars, df["late_pct"]):
    ax.text(bar.get_x() + bar.get_width()/2,
            bar.get_height() + 0.1,
            f"{val}%", ha="center", fontsize=9)
plt.tight_layout()
plt.savefig(f"{VIS}/07_late_delivery_by_state.png",
            dpi=150, bbox_inches="tight")
plt.close()
print("  Chart 7 saved: Late Delivery by State")

# ── CHART 8: Quarterly Revenue Growth ───────────────────────
df = query("""
    SELECT order_year || '-Q' || order_quarter AS period,
           COUNT(DISTINCT order_id)            AS orders,
           ROUND(SUM(order_revenue), 2)        AS revenue
    FROM master
    WHERE order_status IN ('delivered','shipped','processing')
    AND order_year IS NOT NULL
    GROUP BY period
    ORDER BY period
""")

fig, ax = plt.subplots(figsize=(10, 5))
ax.bar(df["period"], df["revenue"], color="#8B5CF6")
ax.set_xlabel("Quarter")
ax.set_ylabel("Revenue (R$)")
ax.set_title("Quarterly Revenue Growth",
             fontsize=14, fontweight="bold", pad=15)
for i, (p, val) in enumerate(
        zip(df["period"], df["revenue"])):
    ax.text(i, val + 10000,
            f"R${val/1e6:.1f}M",
            ha="center", fontsize=8)
plt.tight_layout()
plt.savefig(f"{VIS}/08_quarterly_growth.png",
            dpi=150, bbox_inches="tight")
plt.close()
print("  Chart 8 saved: Quarterly Growth")

conn.close()
print("\nAll 8 charts saved to visuals/ folder!")