# E-Commerce Sales, Discount & Profit Growth Analyzer

![MySQL 8.0](https://img.shields.io/badge/MySQL-8.0-4479A1?style=flat-square&logo=mysql&logoColor=white)
![Excel](https://img.shields.io/badge/Excel-180_Live_Formulas-217346?style=flat-square&logo=microsoftexcel&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-Star_Schema_%26_DAX-F2C811?style=flat-square&logo=powerbi&logoColor=black)
![Python](https://img.shields.io/badge/Python-Filtering_%26_Analytics-3776AB?style=flat-square&logo=python&logoColor=white)

> **End-to-End Retail & E-Commerce Growth Analytics Project** — Filtering **16,145 messy raw product, customer & order rows** into **15,260 clean records**, building an **Interactive Region × Category Filterable Dashboard**, diagnosing **Discount & COD Return Margin Leakage**, and delivering a **3-Lever Profit Growth Plan**.  
> **Live Interactive Dashboard Preview:** [Launch Interactive Dashboard](https://omkumarjha01-cyber.github.io/ecommerce-sales-profit-growth-analyzer/dashboard_preview/) *(also runs offline via `dashboard_preview/index.html`)*

---

## Executive Summary & Key Growth Advice

Many e-commerce businesses chase top-line order volume with aggressive coupon codes and unrestricted Cash-on-Delivery (COD), unknowingly selling thousands of orders at a **net loss**.

By filtering and analyzing **13,200 verified FY 2025 orders** (`$1.92M` Net Sales → `$436.1K` Net Profit at `22.73%` blended margin), I uncovered **3 simple, high-ROI profit levers** for leadership:

### Key Verified Findings (FY 2025 | $1,918,417 Net Sales | $436,081 Net Profit)
| Business Area | Key Finding | Growth Recommendation |
|---|---|---|
| **Data Filtering & Hygiene** | Filtered out **885 invalid rows** across 16,145 raw records (250 duplicate orders, 215 cancelled/payment-failed, 110 QA test orders, 95 negative-qty/zero-price glitches, 110 orphan IDs, 100 QA/duplicate customers, 5 test/duplicate SKUs). | Restored **100% clean reporting** across products, customers, and orders in SQLite & MySQL. |
| **The Discount Trap (`31%+`)** | Full-price (`36.9%` margin) and `1–20%` discounts (`21.7%–30.8%`) are highly profitable, while **`1,501` orders with `31%+` discounts generated `-$27,936` net loss (`-14.6%` margin)** — pulling `Home & Furniture` (`9.5%`) and `Appliances` (`9.3%`) far below `Beauty` (`44.2%`). | **Cap promo codes at `20%`** (recovering `70%` of the margin swing = **`+$41,042`** profit). |
| **COD Return Leakage** | **`COD` orders suffer a `24.7%` return rate** (wasting **`$20,443`** in shipping/reverse-logistics costs), nearly **3.7x higher than `UPI` (`6.6%`)** and **3.3x higher than `Card` (`7.4%`)**. | Offer an instant UPI checkout perk + OTP check to shift `30%` of COD orders (**`+$4,293`** savings). |
| **Pareto 80/20 VIP Buyers** | Just **396 repeat VIP customers (Top 20%) generate `58.3%` of total Net Profit (`$254,362`)** and `53.4%` of Net Sales. | Launch VIP `Beauty` & `Electronics` bundle campaigns (`+12%` repeat lift = **`+$30,523`** profit). |
| **Combined Growth Advisor Impact** | Executing all 3 levers with a `$12,000` checkout & loyalty budget projects **`+$63,859` net profit lift (`5.32x` ROI)**, raising company profit margin from **`22.73%` → `26.06%`**. | Interactive What-If sliders live in Excel & HTML dashboard. |

---

## Visual Analytics & Business Insights

### 1. FY 2025 Monthly Net Sales, Net Profit & Margin Stability
![Monthly Sales and Profit Trend](docs/images/01_monthly_sales_profit_trend.png)

### 2. The Discount Trap (`31%+` Losses) & Category Profitability Gap
![Discount Trap and Category Profit](docs/images/02_discount_trap_and_category_profit.png)

### 3. COD Return-Rate Leakage (`24.7%` vs `6.6%` UPI) & Regional Performance
![COD Returns and Regional Profit](docs/images/03_cod_returns_and_region_growth.png)

---

## Architecture & Workflow

```mermaid
flowchart LR
    A["Raw Messy CSVs (16,145 rows)<br/>Products, Customers, FY25 Orders"] --> B["Filtering & Cleaning Layer<br/>Remove Duplicates, Cancelled, QA & Glitches"]
    B --> C["Clean Star Schema (15,260 rows)<br/>dim_product, dim_customer, fact_orders"]
    C --> D["Excel Growth Model (.xlsx)<br/>5 Sheets, 180 Live Formulas & What-If"]
    C --> E["Power BI Kit<br/>DAX Measures & Corporate Theme"]
    C --> F["Filterable HTML Dashboard<br/>Live Region × Category Pills & Sliders"]
```

---

## Repository Structure

```text
ecommerce-sales-profit-growth-analyzer/
├── data/
│   ├── raw/                                  # 3 messy raw CSV exports (16,145 rows)
│   │   ├── raw_products.csv                  # 65 rows
│   │   ├── raw_customers.csv                 # 2,100 rows
│   │   └── raw_orders_2025.csv               # 13,980 rows
│   └── clean/                                # Filtered Star Schema CSVs + SQLite DB + JSON
│       ├── dim_product.csv, dim_customer.csv, fact_orders.csv
│       ├── dq_cleaning_log.csv, dq_quarantine_orders.csv
│       ├── retailpulse_sales.db
│       └── verified_summary.json
├── sql/
│   ├── 01_load_and_clean.sql                 # MySQL 8.0 staging, filtering & quarantine
│   └── 02_growth_and_profit_queries.sql      # 6 executive SQL queries (Pareto, Discounts, COD)
├── excel/
│   └── RetailPulse_Sales_Growth_Analyzer.xlsx # 5-sheet Excel model (180 live formulas)
├── powerbi/
│   ├── retailpulse_theme.json                # Corporate Power BI JSON theme
│   ├── dax_measures.dax                      # DAX KPI & leakage measure library
│   └── POWERBI_BUILD_GUIDE.md                # Star Schema & 3-page layout guide
├── dashboard_preview/
│   └── index.html                            # Offline-ready filterable HTML dashboard
├── docs/
│   ├── images/                               # 3 high-DPI executive charts
│   └── GROWTH_ADVISORY_MEMO.md               # 1-page CEO/COO profit growth memo
└── scripts/
    ├── generate_raw_data.py                  # Reproducible 16.1K-row dataset generator
    ├── clean_and_analyze.py                  # Filtering, SQLite & verified JSON exporter
    ├── build_excel_workbook.py               # Zero-dependency 5-sheet OOXML builder
    ├── generate_readme_charts.py             # High-DPI matplotlib chart generator
    └── build_dashboard_preview.py            # Filterable HTML dashboard generator
```

---

## Category Profitability Summary (Verified FY 2025)

| Category | Clean Orders | Returned | Return Rate | Net Sales | Discounts Given | Return Cost | Net Profit | Profit Margin |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Electronics** | 2,859 | 329 | 11.5% | $515,041 | $54,312 | $7,712 | **$148,050** | 28.8% |
| **Apparel** | 3,459 | 527 | **15.2%** | $418,962 | $62,862 | $12,306 | **$127,553** | 30.5% |
| **Beauty & Personal Care** | 2,745 | 211 | 7.7% | $194,025 | $16,218 | $4,957 | **$85,825** | **44.2%** |
| **Home & Furniture** | 2,458 | 283 | 11.5% | $479,053 | $122,832 | $6,596 | $45,625 | **9.5%** |
| **Appliances** | 1,679 | 196 | 11.7% | $311,335 | $85,147 | $4,600 | $29,027 | **9.3%** |
| **Total / Blended** | **13,200** | **1,546** | **11.7%** | **$1,918,417** | **$341,370** | **$36,171** | **$436,081** | **22.7%** |

---

## How to Explore

1. **Try the Live Filterable Dashboard:** Launch the [Live Interactive Dashboard](https://omkumarjha01-cyber.github.io/ecommerce-sales-profit-growth-analyzer/dashboard_preview/) (or open `dashboard_preview/index.html`) to filter by **Region** & **Category**, inspect the **Discount Trap & COD Return Leakage**, and test the **Growth Advisor sliders**.
2. **Open the Excel Model:** Open `excel/RetailPulse_Sales_Growth_Analyzer.xlsx` and edit the yellow input cells on `Profit_Growth_Simulator`.
3. **Run the SQL Queries:** Execute `sql/01_load_and_clean.sql` and `sql/02_growth_and_profit_queries.sql` in MySQL 8.0.

---

## Data Methodology Note
To protect client confidentiality while reflecting realistic retail operations, the raw datasets were programmatically generated (`scripts/generate_raw_data.py`, `seed=42`) with authentic Q4 seasonality, discount-margin curves, COD vs. Prepaid return behavior, Pareto VIP concentration, and common e-commerce export defects.
