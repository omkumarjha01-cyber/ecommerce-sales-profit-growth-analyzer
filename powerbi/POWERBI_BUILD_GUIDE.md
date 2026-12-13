# Power BI Build Guide — RetailPulse E-Commerce Growth Analyzer

## 1. Star Schema Data Model
Load `data/clean/fact_orders.csv`, `dim_product.csv`, and `dim_customer.csv` into Power BI Desktop:

```mermaid
erDiagram
    dim_product ||--o{ fact_orders : "product_id (1:N)"
    dim_customer ||--o{ fact_orders : "customer_id (1:N)"
```

## 2. Import Theme & Measures
1. Apply `powerbi/retailpulse_theme.json` via **View -> Themes -> Browse for themes**.
2. Create a `_Measures` table and paste the measures from `powerbi/dax_measures.dax`.

## 3. 3-Page Report Blueprint
- **Page 1 (Filter & Overview):** Slicers on `Region` and `Category`, 5 KPI Cards (`Total Net Sales`, `Total Net Profit`, `Profit Margin %`, `Return Rate %`, `Total Orders`), Monthly Sales vs. Profit Clustered Column Chart, and Category Matrix.
- **Page 2 (Discount & Return Diagnostics):** Horizontal Bar Charts for `Profit Margin %` by `discount_band` (highlighting `-14.6%` on `31%+`) and `Return Rate %` by `payment_mode` (`COD 24.7%` vs `UPI 6.6%`).
- **Page 3 (Top VIPs & SKU Action List):** Top 12 Profitable SKUs and Bottom 10 Loss-Making SKUs tables for immediate merchandising action.
