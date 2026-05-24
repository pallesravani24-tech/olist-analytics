# Olist E-Commerce Analytics

## Objective
Build an end-to-end analytics solution using the Brazilian
E-Commerce Public Dataset by Olist to understand revenue
performance, delivery operations, seller performance,
product category trends, payment behavior, and customer
satisfaction.

---

## Dataset
Source: Kaggle - Brazilian E-Commerce by Olist
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

- 99,441 orders from 2016 to 2018
- 96,478 delivered orders
- 3,095 sellers across Brazil
- 73 product categories
- Payment, review, and delivery information included

---

## Project Structure

olist_analytics/
├── data/
│   ├── raw/               # Original CSV files from Kaggle
│   └── processed/         # Cleaned data + SQLite database
├── scripts/
│   ├── etl_pipeline.py    # Data cleaning + master table
│   └── visualize.py       # Chart generation (8 charts)
├── sql/
│   └── analysis_queries.sql  # 10 business SQL queries
├── visuals/               # 8 saved chart images
└── README.md              # Project documentation

---

## How to Run

1. Install dependencies
python3 -m venv venv
source venv/bin/activate
pip install pandas numpy matplotlib seaborn plotly jupyter

2. Run ETL Pipeline
python scripts/etl_pipeline.py

3. Generate Visualizations
python scripts/visualize.py

---

## KPIs

| KPI                  | Value              |
|----------------------|--------------------|
| Total Orders         | 99,441             |
| Delivered Orders     | 96,478             |
| Total Revenue        | R$ 13,591,643.70   |
| Avg Order Value      | R$ 137.75          |
| Late Delivery Rate   | 7.9%               |
| Avg Delivery Days    | 12.1 days          |
| Avg Review Score     | 4.09 / 5           |

---

## Key Findings

### Revenue
- Revenue grew consistently from 2016 to 2018
- November 2017 had the highest spike due to Black Friday
- Q4 2017 was the strongest quarter overall

### Product Categories
- Health and Beauty is the top revenue category
- Computers and Accessories follows closely
- Bed Bath and Table has the highest order volume

### Customer Geography
- Sao Paulo drives over 40% of all orders
- Rio de Janeiro and Minas Gerais follow
- Northern states have the lowest order volumes

### Delivery Performance
- 7.9% of orders are delivered late
- Average delivery takes 12.1 days
- States farther from SP have higher late delivery rates

### Payment Behavior
- 74% of customers pay by credit card
- Average of 3+ installments on credit card payments
- Boleto bank slip accounts for 19% of payments

### Customer Satisfaction
- Overall average review score is 4.09 out of 5
- On-time deliveries average 4.2 score
- Late deliveries of 8 or more days score below 2.5
- Strong negative link between delay and review score

---

## Recommendations

1. Improve delivery in northern states
   Focus logistics in states with late rates above 10%

2. Invest in top categories
   Health and Beauty and Electronics show high potential

3. Target SP and RJ customers
   These states have highest volume and growth opportunity

4. Reduce delivery promise gaps
   Tighten estimated delivery dates to match actual times

5. Promote credit card installments
   Offering more installment options could increase AOV

---

## Limitations
- Dataset covers 2016 to 2018 only
- Trends may not reflect current market conditions
- Seller identity is anonymized
- Geolocation data not used in this version

---

## Tools Used
- Python 3.10
- pandas, numpy, matplotlib
- SQLite via sqlite3
- VS Code
