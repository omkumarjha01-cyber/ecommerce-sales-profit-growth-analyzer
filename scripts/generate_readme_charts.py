"""
Generate 3 crisp, executive-grade 160-DPI PNG charts in docs/images/ directly from
data/clean/verified_summary.json for embedding in README.md.
"""

from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = ROOT / "data" / "clean"
IMG_DIR = ROOT / "docs" / "images"
IMG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.9,
    "figure.facecolor": "#FFFFFF",
    "axes.facecolor": "#FFFFFF",
})

NAVY = "#0F172A"
BLUE = "#2563EB"
TEAL = "#0D9488"
SLATE = "#94A3B8"
RED = "#DC2626"
AMBER = "#D97706"
GREEN = "#16A34A"


def chart_monthly_sales_profit(data):
    mo = data["monthly_trend"]
    kpis = data["kpis"]
    months = [m["month_label"].replace(" 2025", "") for m in mo]
    x = np.arange(len(months))

    sales_k = np.array([m["net_sales"] / 1000.0 for m in mo])
    prof_k = np.array([m["net_profit"] / 1000.0 for m in mo])
    marg = np.array([m["profit_margin_pct"] for m in mo])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 5.2), dpi=160)
    fig.patch.set_facecolor("#FFFFFF")

    # Panel 1: Monthly Net Sales vs Net Profit
    w = 0.38
    b1 = ax1.bar(x - w / 2, sales_k, width=w, color=BLUE, label="Net Sales ($K)")
    b2 = ax1.bar(x + w / 2, prof_k, width=w, color=TEAL, label="Net Profit ($K)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(months, fontsize=9, fontweight="bold", color=NAVY)
    ax1.set_ylabel("Amount ($ Thousands)", fontsize=10, fontweight="bold", color="#334155")
    ax1.set_ylim(0, max(sales_k) * 1.22)
    ax1.yaxis.set_major_formatter(mtick.FormatStrFormatter("$%.0fK"))
    ax1.set_title("FY 2025 Monthly Net Sales vs. Net Profit", fontsize=12, fontweight="bold", color=NAVY, pad=10)
    ax1.grid(axis="y", linestyle=":", alpha=0.5)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="upper left", fontsize=8.8, frameon=True)

    for idx_b in (0, 6, 11):
        ax1.text(x[idx_b] - w / 2, sales_k[idx_b] + 4, f"${sales_k[idx_b]:.0f}K", ha="center", fontsize=8.2, fontweight="bold", color=BLUE)
        ax1.text(x[idx_b] + w / 2, prof_k[idx_b] + 4, f"${prof_k[idx_b]:.0f}K", ha="center", fontsize=8.2, fontweight="bold", color=TEAL)

    # Panel 2: Profit Margin % & Return Rate % Trend
    ret_r = np.array([m["return_rate_pct"] for m in mo])
    ax2.plot(x, marg, color=GREEN, marker="o", linewidth=2.2, markersize=5.5, label="Net Profit Margin %")
    ax2.plot(x, ret_r, color=RED, marker="s", linewidth=2.0, markersize=5.0, linestyle="--", label="Return Rate %")
    ax2.axhline(kpis["profit_margin_pct"], color=SLATE, linestyle=":", linewidth=1.1, label=f"Blended Margin ({kpis['profit_margin_pct']}%)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(months, fontsize=9, fontweight="bold", color=NAVY)
    ax2.set_ylabel("Percentage (%)", fontsize=10, fontweight="bold", color="#334155")
    ax2.set_ylim(0, max(marg) * 1.32)
    ax2.yaxis.set_major_formatter(mtick.FormatStrFormatter("%.0f%%"))
    ax2.set_title("Monthly Margin Stability vs. Return Rate %", fontsize=12, fontweight="bold", color=NAVY, pad=10)
    ax2.grid(axis="y", linestyle=":", alpha=0.5)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="upper right", fontsize=8.5, frameon=True)

    fig.suptitle(
        f"RetailPulse FY 2025 Performance: \\${kpis['net_sales']/1e6:.2f}M Net Sales → \\${kpis['net_profit']/1e3:.1f}K Net Profit ({kpis['profit_margin_pct']}% Margin)",
        fontsize=13.2, fontweight="bold", color=NAVY, y=0.98
    )
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    out = IMG_DIR / "01_monthly_sales_profit_trend.png"
    fig.savefig(out, dpi=160)
    plt.close(fig)
    print(f"Saved {out.name}")


def chart_discount_trap_and_categories(data):
    discs = data["by_discount_band"]
    cats = sorted(data["by_category"], key=lambda x: x["net_profit"], reverse=True)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 5.4), dpi=160)
    fig.patch.set_facecolor("#FFFFFF")

    # Panel 1: Discount Trap (Margin % collapse across bands)
    b_lbls = [d["discount_band"] for d in discs]
    b_marg = [d["profit_margin_pct"] for d in discs]
    b_prof = [d["net_profit"] / 1000.0 for d in discs]
    b_cols = [GREEN if m >= 20 else (AMBER if m >= 5 else RED) for m in b_marg]
    y1 = np.arange(len(b_lbls))

    bars1 = ax1.barh(y1, b_marg, height=0.56, color=b_cols, alpha=0.92)
    ax1.axvline(0, color=NAVY, linewidth=1.1)
    ax1.set_yticks(y1)
    ax1.set_yticklabels(b_lbls, fontsize=9.5, fontweight="bold", color=NAVY)
    ax1.invert_yaxis()
    ax1.set_xlim(-28, 56)
    ax1.xaxis.set_major_formatter(mtick.FormatStrFormatter("%.0f%%"))
    ax1.set_xlabel("Net Profit Margin (%)", fontsize=9.8, fontweight="bold", color="#334155")
    ax1.set_title("The Discount Trap: Profit Margin by Discount Band", fontsize=11.5, fontweight="bold", color=NAVY, pad=10)
    ax1.grid(axis="x", linestyle=":", alpha=0.5)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    for b, m, p in zip(bars1, b_marg, b_prof):
        if m >= 0:
            ax1.text(m + 1.2, b.get_y() + b.get_height() / 2, f"{m:.1f}% (+${p:.0f}K)", va="center", ha="left", fontsize=8.8, fontweight="bold", color=NAVY)
        else:
            ax1.text(m + 1.2 if m > -10 else 1.5, b.get_y() + b.get_height() / 2, f"{m:.1f}% (-${abs(p):.1f}K Loss)", va="center", ha="left", fontsize=8.8, fontweight="bold", color=RED)

    # Panel 2: Category Net Sales vs Net Profit
    c_lbls = [c["category"] for c in cats]
    c_sales = [c["net_sales"] / 1000.0 for c in cats]
    c_prof = [c["net_profit"] / 1000.0 for c in cats]
    c_marg = [c["profit_margin_pct"] for c in cats]
    y2 = np.arange(len(c_lbls))
    h = 0.35

    b_s = ax2.barh(y2 - h / 2, c_sales, height=h, color="#CBD5E1", label="Net Sales ($K)")
    b_p = ax2.barh(y2 + h / 2, c_prof, height=h, color=BLUE, label="Net Profit ($K)")
    ax2.set_yticks(y2)
    ax2.set_yticklabels(c_lbls, fontsize=9.5, fontweight="bold", color=NAVY)
    ax2.invert_yaxis()
    ax2.set_xlim(0, max(c_sales) * 1.32)
    ax2.xaxis.set_major_formatter(mtick.FormatStrFormatter("$%.0fK"))
    ax2.set_xlabel("Amount ($ Thousands)", fontsize=9.8, fontweight="bold", color="#334155")
    ax2.set_title("Category Performance: High Revenue != High Profit", fontsize=11.5, fontweight="bold", color=NAVY, pad=10)
    ax2.grid(axis="x", linestyle=":", alpha=0.5)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="lower right", fontsize=8.5, frameon=True)

    for b, val in zip(b_s, c_sales):
        ax2.text(val + 7, b.get_y() + b.get_height() / 2, f"${val:.0f}K", va="center", fontsize=8.4, color="#475569")
    for b, val, mg in zip(b_p, c_prof, c_marg):
        col = GREEN if mg >= 28 else (RED if mg < 12 else BLUE)
        ax2.text(val + 7, b.get_y() + b.get_height() / 2, f"${val:.0f}K ({mg:.1f}%)", va="center", fontsize=8.6, fontweight="bold", color=col)

    fig.suptitle("Why Over-Discounting (31%+) Destroys Profit & Leaves Home/Appliances at <10% Margin", fontsize=13.0, fontweight="bold", color=NAVY, y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    out = IMG_DIR / "02_discount_trap_and_category_profit.png"
    fig.savefig(out, dpi=160)
    plt.close(fig)
    print(f"Saved {out.name}")


def chart_cod_returns_and_regions(data):
    pays = sorted(data["by_payment_mode"], key=lambda x: x["return_rate_pct"], reverse=True)
    regs = sorted(data["by_region"], key=lambda x: x["net_profit"], reverse=True)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 5.2), dpi=160)
    fig.patch.set_facecolor("#FFFFFF")

    # Panel 1: Return Rate % by Payment Mode
    p_lbls = [p["payment_mode"] for p in pays]
    p_ret = [p["return_rate_pct"] for p in pays]
    p_loss = [p["return_cost_leakage"] / 1000.0 for p in pays]
    p_cols = [RED if r > 15 else TEAL for r in p_ret]
    y1 = np.arange(len(p_lbls))

    b1 = ax1.barh(y1, p_ret, height=0.52, color=p_cols, alpha=0.92)
    ax1.set_yticks(y1)
    ax1.set_yticklabels(p_lbls, fontsize=10, fontweight="bold", color=NAVY)
    ax1.invert_yaxis()
    ax1.set_xlim(0, max(p_ret) * 1.48)
    ax1.xaxis.set_major_formatter(mtick.FormatStrFormatter("%.0f%%"))
    ax1.set_xlabel("Order Return Rate (%)", fontsize=9.8, fontweight="bold", color="#334155")
    ax1.set_title("COD vs. Prepaid Return Rate & Shipping Loss", fontsize=11.5, fontweight="bold", color=NAVY, pad=10)
    ax1.grid(axis="x", linestyle=":", alpha=0.5)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    for b, r, ls in zip(b1, p_ret, p_loss):
        ax1.text(r + 0.5, b.get_y() + b.get_height() / 2, f"{r:.1f}% (-${ls:.1f}K shipping)", va="center", fontsize=8.8, fontweight="bold", color=NAVY)

    # Panel 2: Regional Net Sales vs Net Profit
    r_lbls = [r["region"] for r in regs]
    r_sales = [r["net_sales"] / 1000.0 for r in regs]
    r_prof = [r["net_profit"] / 1000.0 for r in regs]
    r_marg = [r["profit_margin_pct"] for r in regs]
    x2 = np.arange(len(r_lbls))
    w = 0.34

    bs = ax2.bar(x2 - w / 2, r_sales, width=w, color="#DBEAFE", edgecolor=BLUE, label="Net Sales ($K)")
    bp = ax2.bar(x2 + w / 2, r_prof, width=w, color=BLUE, label="Net Profit ($K)")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(r_lbls, fontsize=10, fontweight="bold", color=NAVY)
    ax2.set_ylabel("Amount ($ Thousands)", fontsize=9.8, fontweight="bold", color="#334155")
    ax2.set_ylim(0, max(r_sales) * 1.24)
    ax2.yaxis.set_major_formatter(mtick.FormatStrFormatter("$%.0fK"))
    ax2.set_title("Regional Sales, Profit & Margin % Comparison", fontsize=11.5, fontweight="bold", color=NAVY, pad=10)
    ax2.grid(axis="y", linestyle=":", alpha=0.5)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="upper right", fontsize=8.5, frameon=True)

    for b, val in zip(bs, r_sales):
        ax2.text(b.get_x() + b.get_width() / 2, val + 8, f"${val:.0f}K", ha="center", fontsize=8.4, color="#334155")
    for b, val, mg in zip(bp, r_prof, r_marg):
        ax2.text(b.get_x() + b.get_width() / 2, val + 8, f"${val:.0f}K\n({mg:.1f}%)", ha="center", fontsize=8.2, fontweight="bold", color=NAVY)

    fig.suptitle(
        f"COD Return Leakage ({pays[0]['return_rate_pct']}% vs. {pays[-1]['return_rate_pct']}% UPI) & Regional Profit Growth Potential",
        fontsize=13.0, fontweight="bold", color=NAVY, y=0.98
    )
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    out = IMG_DIR / "03_cod_returns_and_region_growth.png"
    fig.savefig(out, dpi=160)
    plt.close(fig)
    print(f"Saved {out.name}")


def main():
    with open(CLEAN_DIR / "verified_summary.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    chart_monthly_sales_profit(data)
    chart_discount_trap_and_categories(data)
    chart_cod_returns_and_regions(data)


if __name__ == "__main__":
    main()
