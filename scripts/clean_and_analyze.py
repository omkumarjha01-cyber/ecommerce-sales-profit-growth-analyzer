"""
Clean and filter the 16,145 raw e-commerce rows, remove duplicates/cancelled/QA/glitch
records into quarantine logs, compute per-order Net Sales, COGS, Return Loss & Net Profit,
save clean Star Schema CSVs + SQLite DB (retailpulse_sales.db), and export verified_summary.json.
"""

from pathlib import Path
import json
import sqlite3
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
CLEAN_DIR = ROOT / "data" / "clean"
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

CAT_MAP = {
    "electronics": "Electronics",
    "elec": "Electronics",
    "apparel": "Apparel",
    "apparel_fashion": "Apparel",
    "home & furniture": "Home & Furniture",
    "home and furniture": "Home & Furniture",
    "home_furn": "Home & Furniture",
    "beauty & personal care": "Beauty & Personal Care",
    "beauty": "Beauty & Personal Care",
    "beauty_care": "Beauty & Personal Care",
    "appliances": "Appliances",
}

REG_MAP = {
    "west": "West",
    "west_zone": "West",
    "south": "South",
    "north": "North",
    "north_zone": "North",
    "east": "East",
}


def parse_mixed_date(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip()
    dt = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
    for fmt in ("%m/%d/%Y", "%d-%b-%Y", "%Y/%m/%d"):
        mask = dt.isna()
        if mask.any():
            dt.loc[mask] = pd.to_datetime(s.loc[mask], format=fmt, errors="coerce")
    return dt


def parse_currency(series: pd.Series) -> pd.Series:
    cleaned = (
        series.astype(str)
        .str.strip()
        .replace({"": "0", "nan": "0", "N/A": "0", "null": "0", "None": "0"})
    )
    cleaned = cleaned.str.replace(r"[^0-9.\-]", "", regex=True).replace({"": "0", "-": "0"})
    return pd.to_numeric(cleaned, errors="coerce").fillna(0.0)


def run_pipeline():
    dq_log = []
    quarantine_frames = []

    # ------------------------------------------------------------------
    # 1. CLEAN PRODUCTS (dim_product)
    # ------------------------------------------------------------------
    raw_prod = pd.read_csv(RAW_DIR / "raw_products.csv", dtype=str)
    n_raw_prod = len(raw_prod)

    p = raw_prod.copy()
    p["product_id"] = p["product_id"].fillna("").str.strip()
    p["product_name"] = p["product_name"].fillna("").str.strip()
    p["category"] = p["category"].fillna("").str.strip().str.lower().map(CAT_MAP)
    p["sub_category"] = p["sub_category"].fillna("").str.strip()
    p["unit_price"] = parse_currency(p["unit_price"]).round(2)
    p["unit_cost"] = parse_currency(p["unit_cost"]).round(2)

    p_qa = p["product_id"].str.contains("TEST", case=False)
    p_clean = p.loc[~p_qa].drop_duplicates(subset=["product_id"], keep="first").sort_values("product_id").reset_index(drop=True)
    dq_log.append({
        "source_table": "raw_products",
        "raw_rows": n_raw_prod,
        "clean_rows": len(p_clean),
        "filtered_out": n_raw_prod - len(p_clean),
        "cleaning_summary": f"Removed {int(p_qa.sum())} test SKUs & {len(p[~p_qa]) - len(p_clean)} duplicate SKUs; standardized categories & currency",
    })

    # ------------------------------------------------------------------
    # 2. CLEAN CUSTOMERS (dim_customer)
    # ------------------------------------------------------------------
    raw_cust = pd.read_csv(RAW_DIR / "raw_customers.csv", dtype=str)
    n_raw_cust = len(raw_cust)

    c = raw_cust.copy()
    c["customer_id"] = c["customer_id"].fillna("").str.strip()
    c["customer_name"] = c["customer_name"].fillna("").str.strip()
    c["email"] = c["email"].fillna("").str.strip().str.lower()
    c["region"] = c["region"].fillna("").str.strip().str.lower().map(REG_MAP)
    c["segment"] = c["segment"].fillna("").str.strip()

    c_qa = c["customer_id"].str.startswith("QA-") | c["email"].str.endswith("@retailpulse.internal")
    c_clean = c.loc[~c_qa].drop_duplicates(subset=["customer_id"], keep="first").sort_values("customer_id").reset_index(drop=True)
    dq_log.append({
        "source_table": "raw_customers",
        "raw_rows": n_raw_cust,
        "clean_rows": len(c_clean),
        "filtered_out": n_raw_cust - len(c_clean),
        "cleaning_summary": f"Removed {int(c_qa.sum())} internal QA accounts & {len(c[~c_qa]) - len(c_clean)} duplicate customer records; normalized regions",
    })

    valid_prods = p_clean.set_index("product_id")
    valid_custs = set(c_clean["customer_id"])

    # ------------------------------------------------------------------
    # 3. CLEAN & FILTER ORDERS (fact_orders)
    # ------------------------------------------------------------------
    raw_ord = pd.read_csv(RAW_DIR / "raw_orders_2025.csv", dtype=str)
    n_raw_ord = len(raw_ord)

    o = raw_ord.copy()
    o["order_id"] = o["order_id"].fillna("").str.strip()
    o["order_dt"] = parse_mixed_date(o["order_date"])
    o["order_date"] = o["order_dt"].dt.strftime("%Y-%m-%d")
    o["order_month"] = o["order_dt"].dt.strftime("%Y-%m")
    o["customer_id"] = o["customer_id"].fillna("").str.strip()
    o["product_id"] = o["product_id"].fillna("").str.strip()
    o["category"] = o["category"].fillna("").str.strip().str.lower().map(CAT_MAP)
    o["region"] = o["region"].fillna("").str.strip().str.lower().map(REG_MAP)
    o["segment"] = o["segment"].fillna("").str.strip()
    o["payment_mode"] = o["payment_mode"].fillna("").str.strip()
    o["quantity"] = pd.to_numeric(o["quantity"], errors="coerce").fillna(0).astype(int)
    o["unit_price"] = parse_currency(o["unit_price"]).round(2)
    o["discount_pct"] = pd.to_numeric(o["discount_pct"], errors="coerce").fillna(0.0).round(1)
    o["shipping_cost"] = pd.to_numeric(o["shipping_cost"], errors="coerce").fillna(0.0).round(2)
    o["order_status"] = o["order_status"].fillna("").str.strip()

    # Step 3a: Deduplicate order_id
    o_dedup = o.drop_duplicates(subset=["order_id"], keep="first").copy()
    n_dup_ord = len(o) - len(o_dedup)

    # Step 3b: Filter out QA, Orphan, Cancelled/Failed, Negative Qty / Zero Price
    m_qa = o_dedup["order_id"].str.startswith("ORD-QA-") | ~o_dedup["product_id"].isin(valid_prods.index)
    m_orphan = ~m_qa & ~o_dedup["customer_id"].isin(valid_custs)
    m_canc = ~m_qa & ~m_orphan & o_dedup["order_status"].isin(["Cancelled", "Payment Failed"])
    m_glitch = ~m_qa & ~m_orphan & ~m_canc & ((o_dedup["quantity"] <= 0) | (o_dedup["unit_price"] <= 0))

    for mask, reason in [
        (m_qa, "Internal QA / Test Order"),
        (m_orphan, "Orphan / Missing Customer ID"),
        (m_canc, "Cancelled or Payment Failed Order"),
        (m_glitch, "Negative Quantity or Zero Price Glitch"),
    ]:
        sub_q = o_dedup.loc[mask]
        if len(sub_q):
            quarantine_frames.append(pd.DataFrame({
                "order_id": sub_q["order_id"],
                "customer_id": sub_q["customer_id"],
                "order_month": sub_q["order_month"],
                "order_status": sub_q["order_status"],
                "filter_reason": reason,
            }))

    fact = o_dedup.loc[~(m_qa | m_orphan | m_canc | m_glitch)].copy()
    fact["unit_cost"] = fact["product_id"].map(valid_prods["unit_cost"])
    fact["product_name"] = fact["product_id"].map(valid_prods["product_name"])

    # Compute exact financial metrics
    fact["is_returned"] = (fact["order_status"] == "Returned").astype(int)
    fact["gross_sales"] = (fact["quantity"] * fact["unit_price"]).round(2)
    fact["discount_amount"] = np.where(
        fact["is_returned"] == 0,
        (fact["gross_sales"] * (fact["discount_pct"] / 100.0)).round(2),
        0.0,
    )
    fact["net_sales"] = np.where(
        fact["is_returned"] == 0,
        (fact["gross_sales"] - fact["discount_amount"]).round(2),
        0.0,
    )
    fact["cogs"] = np.where(
        fact["is_returned"] == 0,
        (fact["quantity"] * fact["unit_cost"]).round(2),
        0.0,
    )
    # Returned orders generate $0 revenue and lose outbound + reverse-logistics shipping_cost
    fact["net_profit"] = (fact["net_sales"] - fact["cogs"] - fact["shipping_cost"]).round(2)

    fact["discount_band"] = np.select(
        [
            fact["discount_pct"] == 0.0,
            fact["discount_pct"] <= 10.0,
            fact["discount_pct"] <= 20.0,
            fact["discount_pct"] <= 30.0,
        ],
        ["0% (Full Price)", "1-10% (Light)", "11-20% (Moderate)", "21-30% (Heavy)"],
        default="31%+ (Over-Discounted)",
    )

    fact = fact[[
        "order_id", "order_date", "order_month", "customer_id", "product_id", "product_name",
        "category", "region", "segment", "payment_mode", "order_status", "is_returned",
        "quantity", "unit_price", "unit_cost", "discount_pct", "discount_band",
        "gross_sales", "discount_amount", "net_sales", "cogs", "shipping_cost", "net_profit"
    ]].sort_values(["order_date", "order_id"]).reset_index(drop=True)

    dq_log.append({
        "source_table": "raw_orders_2025",
        "raw_rows": n_raw_ord,
        "clean_rows": len(fact),
        "filtered_out": n_raw_ord - len(fact),
        "cleaning_summary": (
            f"Filtered {n_dup_ord} duplicate orders, {int(m_canc.sum())} cancelled/failed, "
            f"{int(m_qa.sum())} QA test, {int(m_glitch.sum())} negative-qty/zero-price & "
            f"{int(m_orphan.sum())} orphan orders; parsed mixed dates & currency strings"
        ),
    })

    dq_log_df = pd.DataFrame(dq_log)
    dq_quarantine_df = pd.concat(quarantine_frames, ignore_index=True)

    # ------------------------------------------------------------------
    # 4. EXPORT CLEAN CSVs & SQLITE DATABASE
    # ------------------------------------------------------------------
    p_clean.to_csv(CLEAN_DIR / "dim_product.csv", index=False)
    c_clean.to_csv(CLEAN_DIR / "dim_customer.csv", index=False)
    fact.to_csv(CLEAN_DIR / "fact_orders.csv", index=False)
    dq_log_df.to_csv(CLEAN_DIR / "dq_cleaning_log.csv", index=False)
    dq_quarantine_df.to_csv(CLEAN_DIR / "dq_quarantine_orders.csv", index=False)

    db_path = CLEAN_DIR / "retailpulse_sales.db"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    p_clean.to_sql("dim_product", conn, index=False)
    c_clean.to_sql("dim_customer", conn, index=False)
    fact.to_sql("fact_orders", conn, index=False)
    dq_log_df.to_sql("dq_cleaning_log", conn, index=False)
    dq_quarantine_df.to_sql("dq_quarantine_orders", conn, index=False)

    cur = conn.cursor()
    cur.execute("SELECT COUNT(*), ROUND(SUM(net_sales), 2), ROUND(SUM(net_profit), 2) FROM fact_orders")
    sql_cnt, sql_sales, sql_profit = cur.fetchone()
    conn.close()

    # ------------------------------------------------------------------
    # 5. AGGREGATED ANALYTICS FOR EXCEL, CHARTS & INTERACTIVE DASHBOARD
    # ------------------------------------------------------------------
    def agg_slice(df_in: pd.DataFrame) -> dict:
        orders = len(df_in)
        delivered = int((df_in["is_returned"] == 0).sum())
        returned = int((df_in["is_returned"] == 1).sum())
        sales = round(float(df_in["net_sales"].sum()), 2)
        profit = round(float(df_in["net_profit"].sum()), 2)
        cogs = round(float(df_in["cogs"].sum()), 2)
        disc = round(float(df_in["discount_amount"].sum()), 2)
        ret_loss = round(float(df_in.loc[df_in["is_returned"] == 1, "shipping_cost"].sum()), 2)
        margin = round((profit / sales) * 100.0, 2) if sales > 0 else 0.0
        ret_rate = round((returned / orders) * 100.0, 2) if orders > 0 else 0.0
        aov = round(sales / delivered, 2) if delivered > 0 else 0.0
        return {
            "orders": orders,
            "delivered_orders": delivered,
            "returned_orders": returned,
            "return_rate_pct": ret_rate,
            "net_sales": sales,
            "cogs": cogs,
            "discount_given": disc,
            "return_cost_leakage": ret_loss,
            "net_profit": profit,
            "profit_margin_pct": margin,
            "aov": aov,
        }

    kpis = agg_slice(fact)
    raw_total = int(dq_log_df["raw_rows"].sum())
    clean_total = int(dq_log_df["clean_rows"].sum())
    filtered_total = int(dq_log_df["filtered_out"].sum())

    heavy_disc_df = fact[fact["discount_band"] == "31%+ (Over-Discounted)"]
    heavy_disc_loss = round(float(-heavy_disc_df.loc[heavy_disc_df["net_profit"] < 0, "net_profit"].sum()), 2)
    heavy_disc_net_profit = round(float(heavy_disc_df["net_profit"].sum()), 2)

    cod_df = fact[fact["payment_mode"] == "COD"]
    cod_ret_loss = round(float(cod_df.loc[cod_df["is_returned"] == 1, "shipping_cost"].sum()), 2)

    kpis.update({
        "raw_total_rows": raw_total,
        "clean_total_rows": clean_total,
        "filtered_out_rows": filtered_total,
        "heavy_discount_orders": len(heavy_disc_df),
        "heavy_discount_net_profit": heavy_disc_net_profit,
        "loss_from_heavy_discounts": heavy_disc_loss,
        "cod_return_cost_leakage": cod_ret_loss,
    })

    # Monthly trend
    monthly_trend = []
    for ym in sorted(fact["order_month"].unique()):
        m_df = fact[fact["order_month"] == ym]
        row = agg_slice(m_df)
        row["order_month"] = ym
        row["month_label"] = pd.Timestamp(f"{ym}-01").strftime("%b %Y")
        monthly_trend.append(row)

    # Category summary
    cat_order = ["Beauty & Personal Care", "Electronics", "Apparel", "Appliances", "Home & Furniture"]
    by_category = []
    for cat in cat_order:
        r = agg_slice(fact[fact["category"] == cat])
        r["category"] = cat
        by_category.append(r)

    # Region summary
    reg_order = ["West", "South", "North", "East"]
    by_region = []
    for reg in reg_order:
        r = agg_slice(fact[fact["region"] == reg])
        r["region"] = reg
        by_region.append(r)

    # Full Region x Category x Month matrix for instant exact filtering in HTML
    region_category_monthly = []
    for reg in reg_order:
        for cat in cat_order:
            for ym in sorted(fact["order_month"].unique()):
                sub = fact[(fact["region"] == reg) & (fact["category"] == cat) & (fact["order_month"] == ym)]
                if len(sub):
                    r = agg_slice(sub)
                    r["region"] = reg
                    r["category"] = cat
                    r["order_month"] = ym
                    region_category_monthly.append(r)

    # Discount band breakdown
    band_order = ["0% (Full Price)", "1-10% (Light)", "11-20% (Moderate)", "21-30% (Heavy)", "31%+ (Over-Discounted)"]
    by_discount_band = []
    for b in band_order:
        r = agg_slice(fact[fact["discount_band"] == b])
        r["discount_band"] = b
        r["order_share_pct"] = round((r["orders"] / len(fact)) * 100.0, 1)
        by_discount_band.append(r)

    # Payment mode breakdown
    by_payment_mode = []
    for pm in ["COD", "Net Banking", "Credit/Debit Card", "UPI"]:
        r = agg_slice(fact[fact["payment_mode"] == pm])
        r["payment_mode"] = pm
        r["order_share_pct"] = round((r["orders"] / len(fact)) * 100.0, 1)
        by_payment_mode.append(r)

    # Pareto 80/20 Customer concentration
    cust_agg = fact.groupby("customer_id").agg(
        orders=("order_id", "count"),
        net_sales=("net_sales", "sum"),
        net_profit=("net_profit", "sum"),
    ).sort_values("net_profit", ascending=False).reset_index()
    top20_n = max(1, int(round(len(cust_agg) * 0.20)))
    top20_profit = round(float(cust_agg.head(top20_n)["net_profit"].sum()), 2)
    top20_sales = round(float(cust_agg.head(top20_n)["net_sales"].sum()), 2)
    pareto = {
        "active_customers": len(cust_agg),
        "top_20_pct_customers": top20_n,
        "top_20_profit": top20_profit,
        "top_20_profit_share_pct": round((top20_profit / kpis["net_profit"]) * 100.0, 1),
        "top_20_sales": top20_sales,
        "top_20_sales_share_pct": round((top20_sales / kpis["net_sales"]) * 100.0, 1),
    }

    # SKU Profit Leaders & Bleeders
    sku_agg = fact.groupby(["product_id", "product_name", "category"]).agg(
        orders=("order_id", "count"),
        avg_disc_pct=("discount_pct", "mean"),
        return_rate_pct=("is_returned", lambda x: round(x.mean() * 100.0, 1)),
        net_sales=("net_sales", "sum"),
        net_profit=("net_profit", "sum"),
    ).reset_index()
    sku_agg["avg_disc_pct"] = sku_agg["avg_disc_pct"].round(1)
    sku_agg["net_sales"] = sku_agg["net_sales"].round(2)
    sku_agg["net_profit"] = sku_agg["net_profit"].round(2)
    sku_agg["margin_pct"] = np.where(sku_agg["net_sales"] > 0, (sku_agg["net_profit"] / sku_agg["net_sales"] * 100.0).round(1), 0.0)

    top_skus = sku_agg.sort_values("net_profit", ascending=False).head(12).to_dict(orient="records")
    loss_skus = sku_agg.sort_values("net_profit", ascending=True).head(10).to_dict(orient="records")

    # Simple 3-Lever Growth & Profit Simulator Defaults
    cap_disc_recovery = 0.70   # Cap >30% discounts at 20% -> capture 70% of margin swing toward 16% target
    cod_shift_pct = 0.30       # Convert 30% of COD orders to UPI/Prepaid (cuts return rate 3.7x)
    vip_uplift_pct = 0.12      # 12% repeat-order uplift on Top 20% VIP buyers
    program_cost = 12000.0

    # Pool math:
    # 1. Capping 31%+ discounts at 20% swings -$27.9K net profit toward a conservative +16% margin
    target_margin_if_capped = 0.16
    pool_disc_recovery = round(float(heavy_disc_df["net_sales"].sum() * target_margin_if_capped - heavy_disc_net_profit), 2)
    lever1_profit = round(pool_disc_recovery * cap_disc_recovery, 2)
    # 2. COD return savings: Prepaid return rate ~7% vs COD ~24.7%, saving ~70% of converted COD return cost leakage
    cod_savings_factor = 0.70
    lever2_profit = round(cod_ret_loss * cod_shift_pct * cod_savings_factor, 2)
    # 3. VIP repeat-buyer uplift
    lever3_profit = round(top20_profit * vip_uplift_pct, 2)

    gross_lift = round(lever1_profit + lever2_profit + lever3_profit, 2)
    net_lift = round(gross_lift - program_cost, 2)
    new_profit = round(kpis["net_profit"] + net_lift, 2)
    new_margin = round((new_profit / kpis["net_sales"]) * 100.0, 2)

    summary = {
        "company": "RetailPulse E-Commerce",
        "audit_period": "FY 2025 (Jan-Dec 2025)",
        "kpis": kpis,
        "pareto": pareto,
        "whatif_defaults": {
            "cap_disc_recovery": cap_disc_recovery,
            "pool_disc_recovery": pool_disc_recovery,
            "cod_shift_pct": cod_shift_pct,
            "cod_savings_factor": cod_savings_factor,
            "vip_uplift_pct": vip_uplift_pct,
            "program_cost": program_cost,
            "lever1_profit": lever1_profit,
            "lever2_profit": lever2_profit,
            "lever3_profit": lever3_profit,
            "gross_lift": gross_lift,
            "net_lift": net_lift,
            "projected_net_profit": new_profit,
            "projected_margin_pct": new_margin,
            "roi_multiple": round(net_lift / program_cost, 2),
        },
        "monthly_trend": monthly_trend,
        "by_category": by_category,
        "by_region": by_region,
        "by_discount_band": by_discount_band,
        "by_payment_mode": by_payment_mode,
        "region_category_monthly": region_category_monthly,
        "top_skus": top_skus,
        "loss_skus": loss_skus,
        "dq_log": dq_log,
    }

    with open(CLEAN_DIR / "verified_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("=" * 68)
    print("RETAILPULSE E-COMMERCE CLEANING & ANALYSIS COMPLETE")
    print("=" * 68)
    print(f"Raw Total Rows:     {raw_total:,}")
    print(f"Clean Total Rows:   {clean_total:,} (Filtered Out: {filtered_total:,})")
    print(f"SQLite Verified:    {sql_cnt:,} orders | Net Sales ${sql_sales:,.2f} | Net Profit ${sql_profit:,.2f}")
    print(f"Blended Margin:     {kpis['profit_margin_pct']}% | Overall Return Rate: {kpis['return_rate_pct']}%")
    print(f"Pareto Top 20% VIP: {pareto['top_20_pct_customers']} buyers drive {pareto['top_20_profit_share_pct']}% of Net Profit (${top20_profit:,.2f})")
    print("-" * 68)
    for b in by_discount_band:
        print(f"  Disc {b['discount_band']:<24} | Orders: {b['orders']:>4} | Sales: ${b['net_sales']:>10,.0f} | Profit: ${b['net_profit']:>9,.0f} | Margin: {b['profit_margin_pct']:>6.1f}%")
    print("-" * 68)
    for pm in by_payment_mode:
        print(f"  Pay  {pm['payment_mode']:<20} | Orders: {pm['orders']:>4} | Ret Rate: {pm['return_rate_pct']:>5.1f}% | Ret Loss: ${pm['return_cost_leakage']:>8,.0f}")
    print("-" * 68)
    print(f"What-If Net Profit Lift: +${net_lift:,.2f} ({summary['whatif_defaults']['roi_multiple']}x ROI) -> Margin {kpis['profit_margin_pct']}% -> {new_margin}%")


if __name__ == "__main__":
    run_pipeline()
