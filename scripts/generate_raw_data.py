"""
Generate a realistic, messy ~16,100-row E-Commerce Sales, Discount & Return dataset
for RetailPulse (FY 2025 Jan-Dec) in data/raw/.

Injected real-world data defects (to be filtered/quarantined by SQL & Python):
  - raw_products.csv: 60 clean SKUs across 5 categories + 5 duplicate/discontinued test SKUs.
  - raw_customers.csv: 2,000 clean customers across 4 regions & 3 segments + duplicate emails & QA accounts.
  - raw_orders_2025.csv: ~13,200 clean orders + ~800 invalid/messy rows (duplicate orders,
    cancelled/payment-failed orders, QA test orders, negative quantity/zero-price glitches,
    orphan IDs, inconsistent region/category casing, mixed date formats, dirty currency strings).

Baked-in Business Growth Signals:
  1. Discount Trap: 0-20% discounts earn strong margins (15%-28%), 21-30% drops to ~3%-6%,
     and >30% heavy discounts produce NEGATIVE margins (-9% to -14%), concentrated in
     Home & Furniture and Appliances.
  2. COD Return Leakage: Cash on Delivery (COD) orders suffer ~24% return rate (highest in
     Apparel ~30%) vs ~7% for UPI/Prepaid Card, incurring reverse-logistics loss per return.
  3. Regional & Category Contrast: West & South lead profit margins (~18%-21%), while
     North & East have strong volume dragged down by COD returns & heavy discounting.
  4. Pareto VIP Buyers: Top 20% repeat buyers drive ~48%-55% of total net profit.
"""

from pathlib import Path
import random
import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)
py_rng = random.Random(SEED)

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

MONTHS_2025 = [f"2025-{m:02d}" for m in range(1, 13)]
MONTH_WEIGHTS = [0.85, 0.80, 0.90, 0.92, 0.95, 0.96, 0.94, 0.98, 1.05, 1.18, 1.32, 1.35]

REGIONS = ["West", "South", "North", "East"]
SEGMENTS = ["Consumer", "Small Business", "Corporate"]
PAY_MODES = ["UPI", "Credit/Debit Card", "Net Banking", "COD"]

# 60 Realistic SKUs across 5 categories (12 SKUs each): (name, sub_cat, price, cost)
CATALOG = {
    "Electronics": [
        ("Noise-Canceling Wireless Headphones", "Audio", 149.0, 88.0),
        ("4K Ultra-HD Smart Monitor 27\"", "Monitors", 329.0, 212.0),
        ("Mechanical RGB Gaming Keyboard", "Peripherals", 119.0, 68.0),
        ("USB-C 10-in-1 Docking Hub", "Accessories", 79.0, 41.0),
        ("Portable SSD 1TB NVMe", "Storage", 139.0, 84.0),
        ("Smart Fitness Watch Pro", "Wearables", 199.0, 120.0),
        ("1080p Autofocus Streaming Webcam", "Peripherals", 89.0, 49.0),
        ("Bluetooth Soundbar Mini", "Audio", 129.0, 76.0),
        ("Wi-Fi 6 Mesh Router Pack", "Networking", 219.0, 142.0),
        ("Ergonomic Wireless Vertical Mouse", "Peripherals", 59.0, 31.0),
        ("20000mAh Fast Power Bank", "Accessories", 49.0, 26.0),
        ("Tablet Stylus & Folio Bundle", "Accessories", 95.0, 52.0),
    ],
    "Apparel": [
        ("Merino Wool Crewneck Sweater", "Knitwear", 92.0, 48.0),
        ("Tailored Stretch Chino Trousers", "Bottoms", 74.0, 39.0),
        ("Waterproof All-Weather Jacket", "Outerwear", 138.0, 76.0),
        ("Organic Cotton Oxford Shirt", "Tops", 64.0, 33.0),
        ("Running Performance Sneakers", "Footwear", 115.0, 62.0),
        ("Slim Fit Selvedge Denim Jeans", "Bottoms", 98.0, 51.0),
        ("Thermal Puffer Winter Vest", "Outerwear", 109.0, 58.0),
        ("Breathable Activewear Polo", "Tops", 52.0, 26.0),
        ("Leather Chelsea Ankle Boots", "Footwear", 159.0, 89.0),
        ("Linen Summer Casual Blazer", "Outerwear", 145.0, 79.0),
        ("Athleisure Fleece Hoodie", "Tops", 68.0, 35.0),
        ("Classic Canvas Everyday Backpack", "Accessories", 76.0, 39.0),
    ],
    "Home & Furniture": [
        ("Ergonomic Mesh Office Chair", "Seating", 289.0, 198.0),
        ("Standing Desk Converter Dual", "Desks", 239.0, 165.0),
        ("Solid Oak Coffee Table", "Living Room", 319.0, 224.0),
        ("Memory Foam Orthopedic Pillow Set", "Bedding", 84.0, 54.0),
        ("5-Tier Industrial Bookshelf", "Storage", 195.0, 134.0),
        ("Blackout Linen Curtain Pair", "Decor", 72.0, 46.0),
        ("Modular Velvet Accent Ottoman", "Seating", 159.0, 110.0),
        ("Bamboo Expandable Pantry Rack", "Storage", 64.0, 41.0),
        ("Minimalist LED Floor Lamp", "Lighting", 112.0, 74.0),
        ("Queen Quilted Microfiber Comforter", "Bedding", 118.0, 78.0),
        ("Foldable Dining Bench Set", "Dining", 249.0, 174.0),
        ("Ceramic Matte Tableware 16-Pc", "Dining", 129.0, 86.0),
    ],
    "Beauty & Personal Care": [
        ("Vitamin C Brightening Serum 30ml", "Skincare", 46.0, 17.0),
        ("Hyaluronic Acid Hydrating Gel", "Skincare", 39.0, 14.0),
        ("Botanical Argan Hair Repair Oil", "Haircare", 34.0, 12.5),
        ("Sonic Facial Cleansing Brush", "Devices", 78.0, 34.0),
        ("SPF 50 Invisible Daily Sunscreen", "Skincare", 32.0, 11.5),
        ("Keratin Smooth Shampoo & Cond. Set", "Haircare", 48.0, 18.0),
        ("Retinol Night Renewal Cream", "Skincare", 54.0, 20.0),
        ("Ceramic Ionic Hair Dryer", "Devices", 96.0, 44.0),
        ("Matte Mineral Lip & Cheek Tint", "Cosmetics", 29.0, 10.5),
        ("Charcoal Detox Clay Mask", "Skincare", 36.0, 13.0),
        ("Cordless Precision Beard Trimmer", "Grooming", 69.0, 31.0),
        ("Aromatherapy Lavender Bath Kit", "Bodycare", 44.0, 16.5),
    ],
    "Appliances": [
        ("Digital Air Fryer 5.5L Pro", "Kitchen", 149.0, 99.0),
        ("HEPA Air Purifier Smart Room", "Home Air", 189.0, 128.0),
        ("Espresso & Cappuccino Maker", "Kitchen", 249.0, 169.0),
        ("Cordless Stick Vacuum Cleaner", "Floor Care", 269.0, 184.0),
        ("Electric Variable-Temp Kettle", "Kitchen", 68.0, 43.0),
        ("High-Speed Smoothie Blender 1200W", "Kitchen", 119.0, 79.0),
        ("Portable Dehumidifier Compact", "Home Air", 159.0, 108.0),
        ("Garment Steamer Handheld Pro", "Laundry", 62.0, 39.0),
        ("Smart Wi-Fi Robotic Mop Vacuum", "Floor Care", 329.0, 226.0),
        ("Cold-Press Slow Juicer", "Kitchen", 179.0, 121.0),
        ("Induction Countertop Cooktop", "Kitchen", 109.0, 72.0),
        ("Ultrasonic Cool Mist Humidifier", "Home Air", 74.0, 47.0),
    ],
}

FIRST_NAMES = ["Aarav", "Vivaan", "Aditya", "Rohan", "Kabir", "Ishaan", "Neha", "Ananya", "Priya", "Kavya", "Diya", "Meera", "Rahul", "Siddharth", "Pooja", "Nikhil", "Tanvi", "Karan", "Sneha", "Arjun"]
LAST_NAMES = ["Sharma", "Verma", "Patel", "Nair", "Iyer", "Reddy", "Gupta", "Mehta", "Joshi", "Kulkarni", "Bhat", "Malhotra", "Kapoor", "Rao", "Das", "Bose", "Sinha", "Agarwal", "Menon", "Chauhan"]


def dirty_date(iso_date: str, prob: float = 0.08) -> str:
    if py_rng.random() >= prob:
        return iso_date
    dt = pd.Timestamp(iso_date)
    return dt.strftime(py_rng.choice(["%m/%d/%Y", "%d-%b-%Y", "%Y/%m/%d"]))


def dirty_curr(val: float, prob: float = 0.08) -> str:
    if py_rng.random() >= prob:
        return f"{val:.2f}"
    style = py_rng.choice(["dollar", "usd", "space"])
    if style == "dollar":
        return f"${val:,.2f}"
    if style == "usd":
        return f"USD {val:.2f}"
    return f" {val:.2f} "


def dirty_cat(cat: str, prob: float = 0.09) -> str:
    if py_rng.random() >= prob:
        return cat
    variants = {
        "Electronics": ["electronics", "ELECTRONICS", "Elec ", "Electronics "],
        "Apparel": ["apparel", "APPAREL ", "Apparel_Fashion"],
        "Home & Furniture": ["home & furniture", "Home and Furniture", "HOME_FURN"],
        "Beauty & Personal Care": ["beauty & personal care", "Beauty", "BEAUTY_CARE"],
        "Appliances": ["appliances", "APPLIANCES", "Appliances "],
    }
    return py_rng.choice(variants[cat])


def dirty_region(reg: str, prob: float = 0.09) -> str:
    if py_rng.random() >= prob:
        return reg
    variants = {
        "West": ["west", "WEST ", "West_Zone"],
        "South": ["south", "SOUTH", "South "],
        "North": ["north", "NORTH ", "North_Zone"],
        "East": ["east", "EAST", "East "],
    }
    return py_rng.choice(variants[reg])


def main():
    # ------------------------------------------------------------------
    # 1. RAW PRODUCTS (60 clean SKUs + 5 duplicate/QA test SKUs = 65)
    # ------------------------------------------------------------------
    clean_products = []
    pid = 101
    for cat, items in CATALOG.items():
        for pname, subcat, price, cost in items:
            clean_products.append({
                "product_id": f"SKU-{pid}",
                "product_name": pname,
                "category": cat,
                "sub_category": subcat,
                "unit_price": round(price, 2),
                "unit_cost": round(cost, 2),
            })
            pid += 1

    raw_products = []
    for p in clean_products:
        raw_products.append({
            "product_id": p["product_id"],
            "product_name": p["product_name"],
            "category": dirty_cat(p["category"], 0.12),
            "sub_category": p["sub_category"],
            "unit_price": dirty_curr(p["unit_price"], 0.10),
            "unit_cost": dirty_curr(p["unit_cost"], 0.10),
        })
    # 3 duplicate SKUs + 2 QA test SKUs
    for d in py_rng.sample(raw_products, 3):
        dup = dict(d)
        dup["product_name"] = " " + dup["product_name"] + " "
        raw_products.append(dup)
    for k in range(1, 3):
        raw_products.append({
            "product_id": f"SKU-TEST-{k}",
            "product_name": f"QA_Dummy_Product_{k}",
            "category": "Electronics",
            "sub_category": "Test",
            "unit_price": "1.00",
            "unit_cost": "0.50",
        })

    # ------------------------------------------------------------------
    # 2. RAW CUSTOMERS (2,000 clean customers + 60 dups + 40 QA = 2,100)
    # ------------------------------------------------------------------
    clean_customers = []
    for c_idx in range(1, 2001):
        cid = f"CUST-{c_idx:04d}"
        fn = py_rng.choice(FIRST_NAMES)
        ln = py_rng.choice(LAST_NAMES)
        reg = py_rng.choices(REGIONS, weights=[0.29, 0.27, 0.24, 0.20], k=1)[0]
        seg = py_rng.choices(SEGMENTS, weights=[0.62, 0.24, 0.14], k=1)[0]
        # Top 20% VIP repeat propensity
        is_vip = (c_idx <= 400)
        clean_customers.append({
            "customer_id": cid,
            "customer_name": f"{fn} {ln}",
            "email": f"{fn.lower()}.{ln.lower()}{c_idx}@shopmail.in",
            "region": reg,
            "segment": seg,
            "is_vip": is_vip,
        })

    raw_customers = []
    for c in clean_customers:
        raw_customers.append({
            "customer_id": c["customer_id"],
            "customer_name": c["customer_name"],
            "email": c["email"],
            "region": dirty_region(c["region"], 0.10),
            "segment": c["segment"],
        })
    for d in py_rng.sample(raw_customers, 60):
        dup = dict(d)
        dup["email"] = " " + dup["email"].upper() + " "
        raw_customers.append(dup)
    for k in range(1, 41):
        raw_customers.append({
            "customer_id": f"QA-CUST-{k:02d}",
            "customer_name": f"Internal_QA_Tester_{k}",
            "email": f"qa{k}@retailpulse.internal",
            "region": "West",
            "segment": "Consumer",
        })

    # ------------------------------------------------------------------
    # 3. RAW ORDERS (13,200 clean orders + ~800 invalid/dup/QA = ~14,000)
    # ------------------------------------------------------------------
    vip_custs = [c for c in clean_customers if c["is_vip"]]
    reg_custs = [c for c in clean_customers if not c["is_vip"]]
    prods_by_cat = {cat: [p for p in clean_products if p["category"] == cat] for cat in CATALOG}

    clean_orders = []
    ord_seq = 100001
    n_clean_orders = 13200

    for _ in range(n_clean_orders):
        # Pareto 80/20: Top 20% VIP customers place ~46% of orders & slightly higher qty
        if py_rng.random() < 0.46:
            cust = py_rng.choice(vip_custs)
            qty = int(py_rng.choices([1, 2, 3, 4], weights=[0.42, 0.32, 0.18, 0.08], k=1)[0])
        else:
            cust = py_rng.choice(reg_custs)
            qty = int(py_rng.choices([1, 2, 3], weights=[0.68, 0.24, 0.08], k=1)[0])

        region = cust["region"]
        ym = py_rng.choices(MONTHS_2025, weights=MONTH_WEIGHTS, k=1)[0]
        day = int(rng.integers(1, 29))
        order_date = f"{ym}-{day:02d}"

        # Category mix
        cat = py_rng.choices(
            ["Electronics", "Apparel", "Home & Furniture", "Beauty & Personal Care", "Appliances"],
            weights=[0.22, 0.26, 0.18, 0.21, 0.13],
            k=1,
        )[0]
        prod = py_rng.choice(prods_by_cat[cat])

        # Payment Mode by Region (West/South favor Prepaid; North/East higher COD)
        if region in ("West", "South"):
            pay = py_rng.choices(PAY_MODES, weights=[0.44, 0.31, 0.11, 0.14], k=1)[0]
        else:
            pay = py_rng.choices(PAY_MODES, weights=[0.26, 0.22, 0.10, 0.42], k=1)[0]

        # Discount Behavior (Home & Furniture and Appliances over-discount heavily in North/East/Q4)
        if cat in ("Home & Furniture", "Appliances"):
            disc_weights = [0.14, 0.18, 0.24, 0.22, 0.22]  # heavy 21-30% & 31%+ discounting!
        elif cat == "Beauty & Personal Care":
            disc_weights = [0.38, 0.36, 0.18, 0.06, 0.02]
        elif cat == "Electronics":
            disc_weights = [0.34, 0.34, 0.22, 0.07, 0.03]
        else:
            disc_weights = [0.24, 0.28, 0.26, 0.14, 0.08]

        if region in ("North", "East") and cat in ("Home & Furniture", "Appliances"):
            disc_weights = [0.10, 0.14, 0.22, 0.24, 0.30]

        band_choice = py_rng.choices([0, 1, 2, 3, 4], weights=disc_weights, k=1)[0]
        if band_choice == 0:
            disc_pct = 0.0
        elif band_choice == 1:
            disc_pct = round(float(rng.choice([5, 8, 10])), 1)
        elif band_choice == 2:
            disc_pct = round(float(rng.choice([12, 15, 18, 20])), 1)
        elif band_choice == 3:
            disc_pct = round(float(rng.choice([22, 25, 28, 30])), 1)
        else:
            disc_pct = round(float(rng.choice([35, 38, 40, 42])), 1)

        # Return Rate Signal (COD returns ~24%, Apparel COD ~31%, Prepaid ~6.5%)
        base_ret = 0.24 if pay == "COD" else 0.065
        if cat == "Apparel":
            base_ret *= 1.32
        elif cat == "Beauty & Personal Care":
            base_ret *= 0.65
        if disc_pct >= 35:
            base_ret *= 1.15

        is_returned = py_rng.random() < min(base_ret, 0.42)
        status = "Returned" if is_returned else "Delivered"

        # Base outbound shipping cost ($6-$10); return adds reverse-logistics + restocking cost ($13-$19)
        ship_cost = round(float(rng.uniform(5.5, 9.5)), 2)
        return_fee = round(float(rng.uniform(13.0, 19.0)), 2) if is_returned else 0.0

        clean_orders.append({
            "order_id": f"ORD-{ord_seq}",
            "order_date": dirty_date(order_date, 0.08),
            "order_month": ym,
            "customer_id": cust["customer_id"],
            "product_id": prod["product_id"],
            "category": dirty_cat(cat, 0.08),
            "region": dirty_region(region, 0.08),
            "segment": cust["segment"],
            "payment_mode": pay,
            "quantity": qty,
            "unit_price": dirty_curr(prod["unit_price"], 0.07),
            "discount_pct": disc_pct,
            "shipping_cost": round(ship_cost + return_fee, 2),
            "order_status": status,
        })
        ord_seq += 1

    # Inject realistic raw order defects (~780 dirty/filtered rows)
    dup_orders = [dict(r) for r in py_rng.sample(clean_orders, 250)]

    cancelled_orders = []
    for k in range(215):
        src = dict(py_rng.choice(clean_orders))
        src["order_id"] = f"ORD-CANC-{k+1:04d}"
        src["order_status"] = py_rng.choice(["Cancelled", "Payment Failed"])
        cancelled_orders.append(src)

    qa_orders = []
    for k in range(110):
        qa_orders.append({
            "order_id": f"ORD-QA-{k+1:04d}",
            "order_date": f"2025-{int(rng.integers(1,13)):02d}-15",
            "order_month": "2025-06",
            "customer_id": f"QA-CUST-{(k%40)+1:02d}",
            "product_id": "SKU-TEST-1",
            "category": "Electronics",
            "region": "West",
            "segment": "Consumer",
            "payment_mode": "UPI",
            "quantity": 1,
            "unit_price": "1.00",
            "discount_pct": 0.0,
            "shipping_cost": 0.0,
            "order_status": "Delivered",
        })

    glitch_orders = []
    for k in range(95):
        src = dict(py_rng.choice(clean_orders))
        src["order_id"] = f"ORD-ERR-{k+1:04d}"
        if k % 2 == 0:
            src["quantity"] = -int(rng.integers(1, 4))
        else:
            src["unit_price"] = "0.00"
        glitch_orders.append(src)

    orphan_orders = []
    for k in range(110):
        src = dict(py_rng.choice(clean_orders))
        src["order_id"] = f"ORD-ORP-{k+1:04d}"
        src["customer_id"] = "" if k % 2 == 0 else "CUST-99999"
        orphan_orders.append(src)

    all_orders = clean_orders + dup_orders + cancelled_orders + qa_orders + glitch_orders + orphan_orders

    py_rng.shuffle(raw_products)
    py_rng.shuffle(raw_customers)
    py_rng.shuffle(all_orders)

    df_prod = pd.DataFrame(raw_products)
    df_cust = pd.DataFrame(raw_customers)
    df_ord = pd.DataFrame(all_orders)

    df_prod.to_csv(RAW_DIR / "raw_products.csv", index=False)
    df_cust.to_csv(RAW_DIR / "raw_customers.csv", index=False)
    df_ord.to_csv(RAW_DIR / "raw_orders_2025.csv", index=False)

    total_raw = len(df_prod) + len(df_cust) + len(df_ord)
    print(f"Generated raw_products.csv:    {len(df_prod):,} rows")
    print(f"Generated raw_customers.csv:   {len(df_cust):,} rows")
    print(f"Generated raw_orders_2025.csv: {len(df_ord):,} rows")
    print(f"TOTAL RAW ROWS:                {total_raw:,} rows")


if __name__ == "__main__":
    main()
