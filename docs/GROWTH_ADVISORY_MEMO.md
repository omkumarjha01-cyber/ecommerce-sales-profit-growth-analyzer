# Growth Advisory Memo

**TO:** Chief Executive Officer & Chief Operating Officer, RetailPulse E-Commerce  
**FROM:** Data Analyst  
**DATE:** Q1 2026 Planning (FY 2025 Full-Year Sales & Profit Audit)  
**SUBJECT:** Recovering Profit Lost to Over-Discounting (`31%+`) & COD Returns (`+$63.9K` Net Profit Opportunity)

---

## 1. Executive Summary
In FY 2025, RetailPulse generated **$1,918,417 in Net Sales** and **$436,081 in Net Profit (`22.73%` blended margin)** across **13,200 verified delivered/returned orders**. However, filtering and segmenting the raw data revealed that **high revenue is hiding two major profit leaks**:
1. **`1,501` orders discounted `31%+` lost `-$27,936` net profit (`-14.6%` margin)**, concentrated in `Home & Furniture` and `Appliances`.
2. **`COD` orders (`24.7%` return rate)** cost **`$20,443` in wasted shipping/return fees**, compared to **`6.6%` returns on `UPI`**.

Implementing three targeted pricing and checkout changes on a **$12,000 budget** projects **+$63,859 net profit lift (`5.32x` ROI)**, expanding blended margin from **`22.73%` → `26.06%`**.

---

## 2. Data Filtering First (16,145 Raw Rows → 15,260 Clean Records)
Before calculating profit, our SQL/Python filtering pipeline removed **885 invalid rows**:
- **780 invalid orders filtered:** `250` duplicate order rows, `215` cancelled/payment-failed orders, `110` internal QA test orders, `95` negative-quantity or zero-price glitches, and `110` orphan/missing-customer orders.
- **105 dimension defects cleaned:** `40` internal QA customers, `60` duplicate customer records, `2` test SKUs, and `3` duplicate SKUs, plus standardized category/region labels and mixed date/currency strings.

---

## 3. Three Actionable Growth Recommendations
1. **Cap Promo Discounts at `20%`:** Orders discounted `0%–20%` earn `21.7%–36.9%` net margins, whereas `31%+` loses money (`-14.6%`). Setting a hard `20%` checkout promo ceiling (with `70%` margin-swing capture) adds **`+$41,042`** profit.
2. **Shift `30%` of COD Orders to UPI/Prepaid:** Offering a small instant UPI checkout incentive and OTP confirmation for high-ticket COD cuts return-shipping waste by **`+$4,293`**.
3. **VIP Repeat-Buyer Bundle Campaign:** The top `20%` (`396` customers) drive **`58.3%` (`$254,362`)** of total Net Profit. Launching personalized `Beauty` (`44.2%` margin) & `Electronics` (`28.8%`) bundles for a conservative `+12%` lift adds **`+$30,523`** profit.
