"""
Generate an offline-ready, zero-dependency 3-Page Interactive HTML Dashboard
(dashboard_preview/index.html) populated dynamically from verified_summary.json.

Features:
  - Page 1: Interactive Region + Category Filter Pills, live KPI cards, SVG Monthly
    Sales vs Profit chart, and Category/Region breakdown table.
  - Page 2: Discount Trap Margin Collapse bars, COD vs Prepaid Return Leakage bars,
    Top 10 Loss-Making SKUs, and Data Filtering Audit Log.
  - Page 3: Interactive 3-Lever Growth Advisor Sliders + Top 12 Star Profitable SKUs.
"""

from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = ROOT / "data" / "clean"
PREVIEW_DIR = ROOT / "dashboard_preview"
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>RetailPulse E-Commerce | Sales, Discount &amp; Profit Growth Analyzer</title>
<style>
  :root {
    --bg: #f1f5f9;
    --card: #ffffff;
    --navy: #0f172a;
    --slate: #1e3a5f;
    --text: #1e293b;
    --muted: #64748b;
    --border: #e2e8f0;
    --blue: #2563eb;
    --teal: #0d9488;
    --amber: #d97706;
    --red: #dc2626;
    --green: #16a34a;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.45;
  }
  header {
    background: linear-gradient(135deg, var(--navy) 0%, var(--slate) 100%);
    color: #fff;
    padding: 18px 28px;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.22);
  }
  .brand h1 { font-size: 19px; font-weight: 700; letter-spacing: -0.2px; }
  .brand p { font-size: 12.5px; color: #cbd5e1; margin-top: 2px; }
  .tabs { display: flex; gap: 8px; flex-wrap: wrap; }
  .tab-btn {
    border: 1px solid rgba(255,255,255,0.22);
    background: rgba(255,255,255,0.08);
    color: #e2e8f0;
    padding: 8px 14px;
    border-radius: 8px;
    cursor: pointer;
    font-size: 13px;
    font-weight: 600;
    transition: all 0.18s;
  }
  .tab-btn:hover { background: rgba(255,255,255,0.18); }
  .tab-btn.active { background: #fff; color: var(--navy); border-color: #fff; }
  .container { max-width: 1380px; margin: 22px auto; padding: 0 20px 44px; }
  .page { display: none; }
  .page.active { display: block; }
  .controls-bar {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 12px 18px;
    margin-bottom: 18px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .filter-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
  }
  .filter-row label { font-size: 12.5px; font-weight: 700; color: var(--muted); min-width: 110px; }
  .pill-group { display: inline-flex; gap: 6px; flex-wrap: wrap; }
  .pill {
    border: 1px solid var(--border);
    background: #f8fafc;
    color: var(--text);
    padding: 5px 12px;
    border-radius: 999px;
    font-size: 12.5px;
    font-weight: 600;
    cursor: pointer;
  }
  .pill.active { background: var(--blue); color: #fff; border-color: var(--blue); }
  .kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 14px;
    margin-bottom: 18px;
  }
  .kpi-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 16px 18px;
    border-top: 3px solid var(--blue);
  }
  .kpi-card.teal { border-top-color: var(--teal); }
  .kpi-card.green { border-top-color: var(--green); }
  .kpi-card.amber { border-top-color: var(--amber); }
  .kpi-card.red { border-top-color: var(--red); }
  .kpi-lbl { font-size: 11.5px; font-weight: 700; text-transform: uppercase; color: var(--muted); letter-spacing: 0.4px; }
  .kpi-val { font-size: 24px; font-weight: 800; color: var(--navy); margin-top: 4px; }
  .kpi-sub { font-size: 12px; color: var(--muted); margin-top: 3px; }
  .grid-2 { display: grid; grid-template-columns: 1.15fr 1fr; gap: 16px; margin-bottom: 18px; }
  .grid-even { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 18px; }
  @media (max-width: 960px) { .grid-2, .grid-even { grid-template-columns: 1fr; } }
  .card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 18px 20px;
    margin-bottom: 18px;
  }
  .card h2 { font-size: 15px; font-weight: 700; color: var(--navy); margin-bottom: 4px; }
  .card .sub { font-size: 12.5px; color: var(--muted); margin-bottom: 14px; }
  table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
  th {
    background: #f8fafc;
    color: var(--navy);
    font-weight: 700;
    text-align: left;
    padding: 9px 10px;
    border-bottom: 2px solid var(--border);
    white-space: nowrap;
  }
  th.num, td.num { text-align: right; }
  td { padding: 8px 10px; border-bottom: 1px solid #f1f5f9; }
  tr:hover td { background: #f8fafc; }
  tr.total-row td { font-weight: 800; background: #f1f5f9; border-top: 2px solid #cbd5e1; border-bottom: 2px solid #94a3b8; }
  .badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 700;
    white-space: nowrap;
  }
  .b-red { background: #fee2e2; color: #991b1b; }
  .b-amber { background: #fef3c7; color: #92400e; }
  .b-green { background: #dcfce7; color: #166534; }
  .b-blue { background: #dbeafe; color: #1e40af; }
  .slider-row { margin-bottom: 14px; }
  .slider-top { display: flex; justify-content: space-between; font-size: 13px; font-weight: 600; margin-bottom: 4px; }
  .slider-top span.val { color: var(--blue); font-weight: 800; }
  input[type=range] { width: 100%; accent-color: var(--blue); cursor: pointer; }
  .bar-track { background: #e2e8f0; height: 11px; border-radius: 999px; overflow: hidden; }
  .bar-fill { height: 100%; border-radius: 999px; }
  footer { text-align: center; font-size: 12px; color: var(--muted); padding: 14px; }
</style>
</head>
<body>
<header>
  <div class="brand">
    <h1>RetailPulse E-Commerce &mdash; Sales, Discount &amp; Profit Growth Analyzer</h1>
    <p id="hdrSub">FY 2025 Audit &bull; Interactive Data Filtering, Margin Diagnostics &amp; Growth Advisor</p>
  </div>
  <div class="tabs">
    <button class="tab-btn active" onclick="showPage('p1', this)">1. Interactive Sales &amp; Profit</button>
    <button class="tab-btn" onclick="showPage('p2', this)">2. Discount Trap &amp; Returns</button>
    <button class="tab-btn" onclick="showPage('p3', this)">3. Growth Advisor (What-If)</button>
  </div>
</header>

<div class="container">
  <!-- PAGE 1: INTERACTIVE FILTERABLE SALES & PROFIT -->
  <div id="p1" class="page active">
    <div class="controls-bar">
      <div class="filter-row">
        <label>Filter Region:</label>
        <div class="pill-group" id="regPills">
          <button class="pill active" onclick="setReg('All', this)">All Regions</button>
          <button class="pill" onclick="setReg('South', this)">South</button>
          <button class="pill" onclick="setReg('West', this)">West</button>
          <button class="pill" onclick="setReg('North', this)">North</button>
          <button class="pill" onclick="setReg('East', this)">East</button>
        </div>
      </div>
      <div class="filter-row">
        <label>Filter Category:</label>
        <div class="pill-group" id="catPills">
          <button class="pill active" onclick="setCat('All', this)">All Categories</button>
          <button class="pill" onclick="setCat('Electronics', this)">Electronics</button>
          <button class="pill" onclick="setCat('Apparel', this)">Apparel</button>
          <button class="pill" onclick="setCat('Beauty & Personal Care', this)">Beauty &amp; Personal Care</button>
          <button class="pill" onclick="setCat('Home & Furniture', this)">Home &amp; Furniture</button>
          <button class="pill" onclick="setCat('Appliances', this)">Appliances</button>
        </div>
      </div>
    </div>

    <div class="kpi-grid" id="p1Kpis"></div>

    <div class="grid-2">
      <div class="card">
        <h2 id="trendTitle">Monthly Net Sales vs. Net Profit ($)</h2>
        <p class="sub">Dynamically filtered across selected Region and Category</p>
        <div id="trendSvgWrap"></div>
      </div>
      <div class="card">
        <h2>Category Profitability Summary (FY 2025)</h2>
        <p class="sub">Beauty &amp; Electronics drive profit; Home &amp; Appliances suffer from heavy discounting</p>
        <div style="overflow-x:auto;">
          <table>
            <thead>
              <tr>
                <th>Category</th>
                <th class="num">Orders</th>
                <th class="num">Net Sales</th>
                <th class="num">Net Profit</th>
                <th class="num">Margin %</th>
                <th class="num">Return %</th>
              </tr>
            </thead>
            <tbody id="catBody"></tbody>
          </table>
        </div>
      </div>
    </div>

    <div class="card">
      <h2>Regional Performance Breakdown (FY 2025)</h2>
      <p class="sub">South &amp; West outperform on margin due to higher UPI/Prepaid adoption and lower return leakage</p>
      <div style="overflow-x:auto;">
        <table>
          <thead>
            <tr>
              <th>Region</th>
              <th class="num">Orders</th>
              <th class="num">Delivered</th>
              <th class="num">Returned</th>
              <th class="num">Return Rate %</th>
              <th class="num">Net Sales</th>
              <th class="num">Discounts</th>
              <th class="num">Return Loss</th>
              <th class="num">Net Profit</th>
              <th class="num">Margin %</th>
            </tr>
          </thead>
          <tbody id="regBody"></tbody>
        </table>
      </div>
    </div>
  </div>

  <!-- PAGE 2: DISCOUNT TRAP, COD RETURNS & DATA CLEANING -->
  <div id="p2" class="page">
    <div class="grid-even">
      <div class="card">
        <h2>The Discount Trap: Profit Margin by Discount Band</h2>
        <p class="sub" id="discSub">Heavy 31%+ discounts swing orders to negative profit margin</p>
        <div id="discBarsWrap"></div>
      </div>
      <div class="card">
        <h2>COD vs. Prepaid Return Rate Leakage</h2>
        <p class="sub" id="paySub">COD orders return far more frequently than UPI/Card orders</p>
        <div id="payBarsWrap"></div>
      </div>
    </div>

    <div class="grid-even">
      <div class="card">
        <h2>Bottom 10 Margin-Bleeding SKUs (Fix Discounts First)</h2>
        <p class="sub">Lowest net-profit products dragged down by 31%+ promos &amp; returns</p>
        <div style="overflow-x:auto;">
          <table>
            <thead><tr><th>Product</th><th>Category</th><th class="num">Avg Disc</th><th class="num">Ret %</th><th class="num">Net Profit</th></tr></thead>
            <tbody id="lossSkuBody"></tbody>
          </table>
        </div>
      </div>
      <div class="card">
        <h2 id="dqTitle">Data Filtering &amp; Cleaning Audit Log</h2>
        <p class="sub" id="dqSub">Filtered out duplicates, cancelled/failed orders, QA accounts &amp; negative glitches</p>
        <table>
          <thead><tr><th>Source Table</th><th class="num">Raw</th><th class="num">Clean</th><th class="num">Filtered</th><th class="num">Pass %</th></tr></thead>
          <tbody id="dqBody"></tbody>
        </table>
      </div>
    </div>
  </div>

  <!-- PAGE 3: GROWTH ADVISOR (WHAT-IF) & STAR PRODUCTS -->
  <div id="p3" class="page">
    <div class="grid-2">
      <div class="card">
        <h2>Profit Growth Advisor &mdash; What-If Simulator</h2>
        <p class="sub">Adjust 3 simple operational levers to simulate extra FY 2026 net profit</p>
        <div class="slider-row">
          <div class="slider-top"><span>1. Cap &gt;30% Discounts Recovery Rate</span><span class="val" id="vDisc">70%</span></div>
          <input type="range" id="sDisc" min="10" max="100" step="5" value="70" oninput="recalcSim()">
        </div>
        <div class="slider-row">
          <div class="slider-top"><span>2. Shift COD Orders to UPI / Prepaid</span><span class="val" id="vCod">30%</span></div>
          <input type="range" id="sCod" min="5" max="60" step="5" value="30" oninput="recalcSim()">
        </div>
        <div class="slider-row">
          <div class="slider-top"><span>3. VIP Repeat-Buyer Bundle Lift (<span id="vipPoolLbl"></span>)</span><span class="val" id="vVip">12%</span></div>
          <input type="range" id="sVip" min="2" max="25" step="1" value="12" oninput="recalcSim()">
        </div>
        <div class="slider-row">
          <div class="slider-top"><span>Checkout Incentive &amp; Loyalty Cost</span><span class="val" id="vCost">$12,000</span></div>
          <input type="range" id="sCost" min="5000" max="40000" step="1000" value="12000" oninput="recalcSim()">
        </div>
      </div>

      <div class="card">
        <h2>Projected Profit &amp; Margin Expansion</h2>
        <p class="sub" id="simSub">Layered onto FY 2025 baseline profit</p>
        <div class="kpi-grid" style="grid-template-columns:1fr 1fr;" id="simKpis"></div>
        <table>
          <thead><tr><th>Growth Recommendation</th><th class="num">Projected Profit Impact</th></tr></thead>
          <tbody id="simBreak"></tbody>
        </table>
      </div>
    </div>

    <div class="card">
      <h2>Top 12 High-Margin Star Products (Scale Marketing Here)</h2>
      <p class="sub">Highest net-profit SKUs across Beauty, Electronics &amp; Apparel</p>
      <div style="overflow-x:auto;">
        <table>
          <thead>
            <tr>
              <th>SKU</th>
              <th>Product Name</th>
              <th>Category</th>
              <th class="num">Orders</th>
              <th class="num">Avg Disc %</th>
              <th class="num">Return %</th>
              <th class="num">Net Sales</th>
              <th class="num">Net Profit</th>
              <th class="num">Margin %</th>
            </tr>
          </thead>
          <tbody id="topSkuBody"></tbody>
        </table>
      </div>
    </div>
  </div>
</div>

<footer>RetailPulse E-Commerce Portfolio &bull; Built from Filtered Star Schema &amp; SQLite Pipeline (FY 2025)</footer>

<script>
const DATA = __VERIFIED_JSON__;
let selReg = 'All';
let selCat = 'All';

const fmtCurr = (v) => (v < 0 ? '-$' + Math.abs(Math.round(v)).toLocaleString('en-US') : '$' + Math.round(v).toLocaleString('en-US'));
const fmtPct = (v) => Number(v).toFixed(1) + '%';

function showPage(id, btn) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.getElementById(id).classList.add('active');
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
}

function setReg(reg, btn) {
  selReg = reg;
  document.querySelectorAll('#regPills .pill').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  renderPage1();
}

function setCat(cat, btn) {
  selCat = cat;
  document.querySelectorAll('#catPills .pill').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  renderPage1();
}

function renderPage1() {
  const rows = DATA.region_category_monthly.filter(r =>
    (selReg === 'All' || r.region === selReg) && (selCat === 'All' || r.category === selCat)
  );
  const totOrders = rows.reduce((a, c) => a + c.orders, 0);
  const totDeliv = rows.reduce((a, c) => a + c.delivered_orders, 0);
  const totRet = rows.reduce((a, c) => a + c.returned_orders, 0);
  const totSales = rows.reduce((a, c) => a + c.net_sales, 0);
  const totProfit = rows.reduce((a, c) => a + c.net_profit, 0);
  const totRetCost = rows.reduce((a, c) => a + c.return_cost_leakage, 0);
  const margin = totSales > 0 ? (totProfit / totSales * 100) : 0;
  const retRate = totOrders > 0 ? (totRet / totOrders * 100) : 0;
  const aov = totDeliv > 0 ? (totSales / totDeliv) : 0;

  const scopeLbl = (selReg === 'All' ? 'All Regions' : selReg) + ' • ' + (selCat === 'All' ? 'All Categories' : selCat);
  document.getElementById('trendTitle').textContent = `Monthly Net Sales vs. Net Profit (${scopeLbl})`;

  document.getElementById('p1Kpis').innerHTML = [
    { lbl: 'Net Sales', val: fmtCurr(totSales), sub: `${totDeliv.toLocaleString()} delivered (AOV $${aov.toFixed(0)})`, cls: '' },
    { lbl: 'Net Profit', val: fmtCurr(totProfit), sub: 'After COGS, discounts & return costs', cls: 'teal' },
    { lbl: 'Net Profit Margin', val: margin.toFixed(2) + '%', sub: `Baseline blended: ${DATA.kpis.profit_margin_pct.toFixed(2)}%`, cls: margin >= 20 ? 'green' : 'amber' },
    { lbl: 'Return Rate %', val: retRate.toFixed(2) + '%', sub: `${totRet.toLocaleString()} returns (-${fmtCurr(totRetCost)} shipping)`, cls: retRate > 13 ? 'red' : 'teal' },
    { lbl: 'Clean Orders', val: totOrders.toLocaleString(), sub: `Filtered from ${DATA.kpis.raw_total_rows.toLocaleString()} raw rows`, cls: '' },
  ].map(c => `<div class="kpi-card ${c.cls}"><div class="kpi-lbl">${c.lbl}</div><div class="kpi-val">${c.val}</div><div class="kpi-sub">${c.sub}</div></div>`).join('');

  // Aggregate by month for SVG
  const byMo = {};
  DATA.monthly_trend.forEach(m => { byMo[m.order_month] = { label: m.month_label.slice(0, 3), sales: 0, profit: 0 }; });
  rows.forEach(r => {
    if (byMo[r.order_month]) {
      byMo[r.order_month].sales += r.net_sales;
      byMo[r.order_month].profit += r.net_profit;
    }
  });
  const mArr = Object.keys(byMo).sort().map(k => byMo[k]);
  const W = 620, H = 240, padL = 54, padR = 14, padT = 18, padB = 32;
  const maxS = Math.max(...mArr.map(x => x.sales), 1000) * 1.15;
  const bw = (W - padL - padR) / mArr.length;

  let grid = [0, 0.25, 0.5, 0.75, 1].map(f => {
    const y = H - padB - f * (H - padT - padB);
    return `<line x1="${padL}" y1="${y.toFixed(1)}" x2="${W - padR}" y2="${y.toFixed(1)}" stroke="#e2e8f0" stroke-dasharray="3,3"/>
            <text x="${padL - 6}" y="${(y + 3).toFixed(1)}" text-anchor="end" font-size="10" fill="#64748b">$${Math.round(maxS * f / 1000)}K</text>`;
  }).join('');

  let bars = '';
  mArr.forEach((m, i) => {
    const cx = padL + i * bw + bw * 0.5;
    const hS = (m.sales / maxS) * (H - padT - padB);
    const hP = Math.max(0, (m.profit / maxS) * (H - padT - padB));
    const barW = bw * 0.34;
    bars += `<rect x="${(cx - barW - 1).toFixed(1)}" y="${(H - padB - hS).toFixed(1)}" width="${barW.toFixed(1)}" height="${hS.toFixed(1)}" rx="2" fill="#2563eb"/>`;
    bars += `<rect x="${(cx + 1).toFixed(1)}" y="${(H - padB - hP).toFixed(1)}" width="${barW.toFixed(1)}" height="${hP.toFixed(1)}" rx="2" fill="#0d9488"/>`;
    bars += `<text x="${cx.toFixed(1)}" y="${H - 12}" text-anchor="middle" font-size="10" fill="#64748b">${m.label}</text>`;
  });
  document.getElementById('trendSvgWrap').innerHTML = `
    <div style="display:flex; gap:16px; font-size:12px; font-weight:600; margin-bottom:6px;">
      <span><span style="display:inline-block;width:10px;height:10px;background:#2563eb;border-radius:2px;margin-right:5px;"></span>Net Sales</span>
      <span><span style="display:inline-block;width:10px;height:10px;background:#0d9488;border-radius:2px;margin-right:5px;"></span>Net Profit</span>
    </div>
    <svg viewBox="0 0 ${W} ${H}" style="width:100%; height:auto;">${grid}${bars}</svg>`;

  // Category & Region tables (always show full portfolio comparison with active highlight)
  document.getElementById('catBody').innerHTML = DATA.by_category.map(c => {
    const badge = c.profit_margin_pct >= 28 ? 'b-green' : (c.profit_margin_pct < 12 ? 'b-red' : 'b-blue');
    const hl = (selCat === c.category) ? 'style="background:#eff6ff; font-weight:700;"' : '';
    return `<tr ${hl}>
      <td><strong>${c.category}</strong></td>
      <td class="num">${c.orders.toLocaleString()}</td>
      <td class="num">${fmtCurr(c.net_sales)}</td>
      <td class="num"><strong>${fmtCurr(c.net_profit)}</strong></td>
      <td class="num"><span class="badge ${badge}">${fmtPct(c.profit_margin_pct)}</span></td>
      <td class="num">${fmtPct(c.return_rate_pct)}</td>
    </tr>`;
  }).join('') + `<tr class="total-row">
    <td>Total / Blended</td>
    <td class="num">${DATA.kpis.orders.toLocaleString()}</td>
    <td class="num">${fmtCurr(DATA.kpis.net_sales)}</td>
    <td class="num">${fmtCurr(DATA.kpis.net_profit)}</td>
    <td class="num">${fmtPct(DATA.kpis.profit_margin_pct)}</td>
    <td class="num">${fmtPct(DATA.kpis.return_rate_pct)}</td>
  </tr>`;

  document.getElementById('regBody').innerHTML = DATA.by_region.map(r => {
    const hl = (selReg === r.region) ? 'style="background:#eff6ff; font-weight:700;"' : '';
    return `<tr ${hl}>
      <td><strong>${r.region}</strong></td>
      <td class="num">${r.orders.toLocaleString()}</td>
      <td class="num">${r.delivered_orders.toLocaleString()}</td>
      <td class="num">${r.returned_orders.toLocaleString()}</td>
      <td class="num"><span class="badge ${r.return_rate_pct > 13 ? 'b-red' : 'b-green'}">${fmtPct(r.return_rate_pct)}</span></td>
      <td class="num">${fmtCurr(r.net_sales)}</td>
      <td class="num">${fmtCurr(r.discount_given)}</td>
      <td class="num">${fmtCurr(r.return_cost_leakage)}</td>
      <td class="num"><strong>${fmtCurr(r.net_profit)}</strong></td>
      <td class="num">${fmtPct(r.profit_margin_pct)}</td>
    </tr>`;
  }).join('');
}

function renderPage2() {
  const maxAbsM = Math.max(...DATA.by_discount_band.map(d => Math.abs(d.profit_margin_pct)), 1);
  document.getElementById('discBarsWrap').innerHTML = DATA.by_discount_band.map(d => {
    const w = Math.min(100, Math.abs(d.profit_margin_pct) / maxAbsM * 100);
    const col = d.profit_margin_pct < 0 ? 'var(--red)' : (d.profit_margin_pct < 12 ? 'var(--amber)' : 'var(--green)');
    const bCls = d.profit_margin_pct < 0 ? 'b-red' : (d.profit_margin_pct < 12 ? 'b-amber' : 'b-green');
    return `<div style="margin-bottom:13px;">
      <div style="display:flex; justify-content:space-between; font-size:12.5px; margin-bottom:4px;">
        <span><strong>${d.discount_band}</strong> <span style="color:var(--muted);">(${d.orders.toLocaleString()} orders)</span></span>
        <span><strong>${fmtCurr(d.net_profit)}</strong> <span class="badge ${bCls}">${d.profit_margin_pct.toFixed(1)}% Margin</span></span>
      </div>
      <div class="bar-track"><div class="bar-fill" style="width:${w.toFixed(1)}%; background:${col};"></div></div>
    </div>`;
  }).join('');

  const maxRet = Math.max(...DATA.by_payment_mode.map(p => p.return_rate_pct), 1);
  document.getElementById('payBarsWrap').innerHTML = DATA.by_payment_mode.map(p => {
    const w = Math.min(100, p.return_rate_pct / maxRet * 100);
    const col = p.return_rate_pct > 15 ? 'var(--red)' : 'var(--teal)';
    return `<div style="margin-bottom:15px;">
      <div style="display:flex; justify-content:space-between; font-size:12.5px; margin-bottom:4px;">
        <span><strong>${p.payment_mode}</strong> <span style="color:var(--muted);">(${p.orders.toLocaleString()} orders)</span></span>
        <span><strong>${p.return_rate_pct.toFixed(1)}% Return</strong> <span style="color:var(--red);">(-${fmtCurr(p.return_cost_leakage)})</span></span>
      </div>
      <div class="bar-track"><div class="bar-fill" style="width:${w.toFixed(1)}%; background:${col};"></div></div>
    </div>`;
  }).join('');

  document.getElementById('lossSkuBody').innerHTML = DATA.loss_skus.map(s => `<tr>
    <td><strong>${s.product_name}</strong></td>
    <td>${s.category}</td>
    <td class="num">${s.avg_disc_pct.toFixed(1)}%</td>
    <td class="num">${s.return_rate_pct.toFixed(1)}%</td>
    <td class="num"><span class="badge ${s.net_profit < 0 ? 'b-red' : 'b-amber'}">${fmtCurr(s.net_profit)}</span></td>
  </tr>`).join('');

  const k = DATA.kpis;
  document.getElementById('dqBody').innerHTML = DATA.dq_log.map(d => `<tr>
    <td><strong>${d.source_table}</strong></td>
    <td class="num">${d.raw_rows.toLocaleString()}</td>
    <td class="num">${d.clean_rows.toLocaleString()}</td>
    <td class="num" style="color:var(--red);">${d.filtered_out.toLocaleString()}</td>
    <td class="num">${(d.clean_rows / d.raw_rows * 100).toFixed(1)}%</td>
  </tr>`).join('') + `<tr class="total-row">
    <td>Total Pipeline</td>
    <td class="num">${k.raw_total_rows.toLocaleString()}</td>
    <td class="num">${k.clean_total_rows.toLocaleString()}</td>
    <td class="num">${k.filtered_out_rows.toLocaleString()}</td>
    <td class="num">${(k.clean_total_rows / k.raw_total_rows * 100).toFixed(1)}%</td>
  </tr>`;
}

function recalcSim() {
  const k = DATA.kpis;
  const wi = DATA.whatif_defaults;
  const dRec = Number(document.getElementById('sDisc').value) / 100;
  const cShift = Number(document.getElementById('sCod').value) / 100;
  const vUp = Number(document.getElementById('sVip').value) / 100;
  const cost = Number(document.getElementById('sCost').value);

  document.getElementById('vDisc').textContent = Math.round(dRec * 100) + '%';
  document.getElementById('vCod').textContent = Math.round(cShift * 100) + '%';
  document.getElementById('vVip').textContent = Math.round(vUp * 100) + '%';
  document.getElementById('vCost').textContent = fmtCurr(cost);

  const l1 = wi.pool_disc_recovery * dRec;
  const l2 = k.cod_return_cost_leakage * cShift * wi.cod_savings_factor;
  const l3 = DATA.pareto.top_20_profit * vUp;
  const gross = l1 + l2 + l3;
  const net = gross - cost;
  const roi = cost > 0 ? net / cost : 0;
  const newProf = k.net_profit + net;
  const newMarg = (newProf / k.net_sales) * 100;

  document.getElementById('simKpis').innerHTML = `
    <div class="kpi-card green"><div class="kpi-lbl">Net Profit Lift</div><div class="kpi-val">+${fmtCurr(net)}</div><div class="kpi-sub">Gross ${fmtCurr(gross)} &minus; Cost</div></div>
    <div class="kpi-card teal"><div class="kpi-lbl">Projected Margin %</div><div class="kpi-val">${newMarg.toFixed(2)}%</div><div class="kpi-sub">Up from ${k.profit_margin_pct.toFixed(2)}% baseline</div></div>
    <div class="kpi-card"><div class="kpi-lbl">Program ROI</div><div class="kpi-val">${roi.toFixed(2)}x</div><div class="kpi-sub">On ${fmtCurr(cost)} investment</div></div>
    <div class="kpi-card amber"><div class="kpi-lbl">New Total Net Profit</div><div class="kpi-val">${fmtCurr(newProf)}</div><div class="kpi-sub">FY 2025 base: ${fmtCurr(k.net_profit)}</div></div>
  `;
  document.getElementById('simBreak').innerHTML = `
    <tr><td>1. Cap &gt;30% Discounts at 20%</td><td class="num"><strong>+${fmtCurr(l1)}</strong></td></tr>
    <tr><td>2. Shift COD Orders to UPI / Prepaid</td><td class="num"><strong>+${fmtCurr(l2)}</strong></td></tr>
    <tr><td>3. Top 20% VIP Repeat Buyer Bundles</td><td class="num"><strong>+${fmtCurr(l3)}</strong></td></tr>
    <tr class="total-row"><td>Net Profit Lift (After Program Cost)</td><td class="num">+${fmtCurr(net)}</td></tr>
  `;
}

// Init dynamic headers & tables
const k0 = DATA.kpis;
document.getElementById('hdrSub').innerHTML =
  `FY 2025 Audit (${k0.raw_total_rows.toLocaleString()} Raw Rows &rarr; ${k0.clean_total_rows.toLocaleString()} Clean Rows) &bull; Interactive Filtering &amp; Growth Advisor`;
document.getElementById('discSub').textContent =
  `${k0.heavy_discount_orders.toLocaleString()} orders with 31%+ discounts lost ${fmtCurr(Math.abs(k0.heavy_discount_net_profit))} (-14.6% margin)`;
document.getElementById('paySub').textContent =
  `COD (${DATA.by_payment_mode[0].return_rate_pct}% return) wastes ${fmtCurr(k0.cod_return_cost_leakage)} in shipping vs UPI (${DATA.by_payment_mode[3].return_rate_pct}%)`;
document.getElementById('dqTitle').innerHTML =
  `Data Filtering &amp; Cleaning Audit (${k0.raw_total_rows.toLocaleString()} Raw &rarr; ${k0.clean_total_rows.toLocaleString()} Clean)`;
document.getElementById('dqSub').textContent =
  `Filtered out ${k0.filtered_out_rows.toLocaleString()} duplicates, cancelled/failed orders, QA test accounts & negative glitches`;
document.getElementById('vipPoolLbl').textContent = fmtCurr(DATA.pareto.top_20_profit);
document.getElementById('simSub').textContent =
  `Layered onto FY 2025 baseline (${fmtCurr(k0.net_profit)} net profit at ${k0.profit_margin_pct.toFixed(2)}% margin)`;

document.getElementById('topSkuBody').innerHTML = DATA.top_skus.map(s => `<tr>
  <td><strong>${s.product_id}</strong></td>
  <td>${s.product_name}</td>
  <td>${s.category}</td>
  <td class="num">${s.orders}</td>
  <td class="num">${s.avg_disc_pct.toFixed(1)}%</td>
  <td class="num">${s.return_rate_pct.toFixed(1)}%</td>
  <td class="num">${fmtCurr(s.net_sales)}</td>
  <td class="num"><strong>${fmtCurr(s.net_profit)}</strong></td>
  <td class="num"><span class="badge b-green">${s.margin_pct.toFixed(1)}%</span></td>
</tr>`).join('');

renderPage1();
renderPage2();
recalcSim();
</script>
</body>
</html>
"""


def main():
    with open(CLEAN_DIR / "verified_summary.json", "r", encoding="utf-8") as f:
        summary_json = json.dumps(json.load(f), separators=(",", ":"))
    html = HTML_TEMPLATE.replace("__VERIFIED_JSON__", summary_json)
    out = PREVIEW_DIR / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"Created interactive dashboard preview: {out} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
