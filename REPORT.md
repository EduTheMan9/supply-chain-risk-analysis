# Supply Chain Risk Report — Conclusions & Action Plan

Detailed conclusions from the unsupervised risk analysis of ~180,519 DataCo orders
(2015–2018), with a concrete solution plan per problem. Methodology and full
reproducible pipeline: [notebooks/analysis.ipynb](notebooks/analysis.ipynb) ·
project overview: [README.md](README.md).

## Executive summary

| # | Problem | Scale | Solution in one line |
|---|---------|-------|----------------------|
| 1 | First Class is late on **every order, by exactly +1 day** | 27,814 orders · $5.7M | Re-baseline the delivery promise — a scheduling fix, not a logistics one |
| 2 | Second Class is chronically **and** unpredictably late | 35,216 orders · $7.1M · 80% late | Carrier audit + shift tolerant volume to Standard |
| 3 | Two Same Day routes silently **cancel 12–16%** of orders | Southern Africa & Canada | Gate Same Day behind real capacity; offer fallback instead of canceling |
| 4 | Six premium categories combine worst delays with high tickets | up to $495 avg ticket | Vendor SLAs + buffer stock; manual review of Computers ($1,500 avg) |
| 5 | A fifth of volume rides on 2 unmonitored backbone routes | ~33k orders · $6.9M | Delay-distribution monitoring with alert thresholds |
| 6 | Delay risk is not priced in anywhere | 19% of orders loss-making | Fold route-risk into pricing and margin reviews |

**34.9% of network revenue (~$12.8M of $36.8M) flows through segments 1–3.**

![Revenue exposure by segment](figures/11_revenue_exposure.png)

---

## Background: how the problems were found

Lateness in this network is the norm — 57% of orders arrive after the scheduled
date — but it is not one problem. Clustering 92 routes (order region × shipping
mode) and 51 supplier proxies (category × department) on six risk metrics, after
PCA, separated four **independent** dimensions of risk: chronic lateness, delay
volatility, cancellation, and volume exposure. Each conclusion below is one of
those dimensions showing up somewhere specific.

![Delay distribution](figures/01_delay_distribution.png)

Geography, notably, is **not** one of the dimensions: region-level late rates are
nearly flat (52–61%), and regions that underperform in one shipping mode do not
underperform in others (cross-mode rank correlations ≈ 0). Risk lives in the
*route* — the region × mode combination — and above all in the mode itself.

![Route risk map](figures/09_route_clusters.png)

---

## Problem 1 — First Class: a broken promise, not broken logistics

**Evidence.** All 27,814 First Class orders, on all 23 routes, in every region,
arrived exactly **one day after** the scheduled date: 100% late rate, zero
variance. No real-world carrier fails with zero variance — this is a systematic
mismatch between the promised schedule (1 day) and what the network actually
does (2 days). It is also the *premium-priced* service: customers pay the most
and are the only ones guaranteed to be disappointed.

![Delay by shipping mode](figures/03_delay_by_shipping_mode.png)

**Solution.**
1. **Immediate (config change):** add one day to the First Class promised
   delivery date at checkout. Overnight, ~28k orders per period flip from
   "late" to "on time" with zero operational cost.
2. **Structural:** renegotiate the carrier SLA to actually achieve 1-day
   delivery, with penalty clauses — or accept 2-day reality and reprice/rebrand
   the tier accordingly.
3. **Guard-rail:** A/B test the longer promise on checkout conversion; if the
   1-day promise is commercially essential, the SLA route is mandatory.

**Success metric:** First Class on-time rate (currently 0%) → >95%; refund and
complaint volume on the tier.

## Problem 2 — Second Class: the real operational failure

**Evidence.** The 23 Second Class routes average **+2.0 days** delay with high
dispersion (σ ≈ 1.4) and an **80% late rate** over 35,216 orders and $7.1M of
revenue. Unlike First Class, the variance is real — this cannot be fixed on
paper, because customers can't plan around a delay that is different every time.
The largest exposures are Western Europe ($1.17M, 81% late) and Central America
($1.09M, 78% late).

**Solution.**
1. **Carrier performance audit** on the Second Class network, starting with the
   top-revenue routes above.
2. **Re-route tolerant volume to Standard Class**, which runs on schedule
   (mean delay ≈ 0, 40% late rate) at lower cost — Second Class currently
   delivers a worse outcome than the cheaper tier.
3. **Dual-source carriers** on the five worst routes to create switching
   leverage.
4. **Interim honesty:** set promised dates from the P80 of actual transit times
   until the operational fix lands.

**Success metric:** mean delay < +0.5 days, late rate < 50%, delay σ < 1.0 on
the segment.

## Problem 3 — Same Day cancellation hotspots: the invisible failure

**Evidence.** Cancellation is statistically independent of lateness (PCA gives
`cancel_rate` its own component, loading 0.93) — meaning **no lateness KPI can
ever surface this problem**. Two routes cancel at 3–4× the 4.3% network rate:
Southern Africa Same Day (16.0%) and Canada Same Day (12.1%). Elsewhere, Same
Day is a coin flip on punctuality (~49% late).

![Cancellation hotspots](figures/12_cancel_hotspots.png)

**Solution.**
1. **Root-cause audit** of fulfillment in the two markets: stock availability,
   courier capacity, cutoff times. A cancellation is a capacity failure upstream
   of delivery.
2. **Gate the option:** only offer Same Day at checkout when a real-time
   inventory + courier-capacity check passes.
3. **Fail soft:** when capacity disappears after ordering, downgrade to next-day
   with notification instead of canceling outright.
4. **Exit criterion:** if the failure is structural, withdraw Same Day from
   those regions — an express promise kept 84% of the time damages more than it
   earns.

**Caveat:** these are small routes (33–75 orders); confirm the rates on a longer
window before structural decisions — the audit (step 1) is justified either way.

**Success metric:** hotspot cancel rate → ≤ network average; Same Day
order-completion rate.

## Problem 4 — The premium erratic niche: expensive unreliability

**Evidence.** Supplier-proxy clustering separates six categories — Golf Bags &
Carts, As-Seen-on-TV, Basketball, Soccer, Strength Training, Women's Clothing —
combining the worst mean delays (+0.65 days), the highest volatility
(σ ≈ 1.58) and high tickets (up to $495 avg). A late order here is an expensive
refund. One further category, **Computers ($1,500 avg ticket)**, is a singleton
outlier no cluster absorbs.

![Supplier risk map](figures/10_supplier_clusters.png)

**Solution.**
1. **Map the real vendors** behind these categories first — category ×
   department is a proxy forced by the dataset; action lands on vendors.
2. **Vendor SLAs with delay penalties** for the six categories.
3. **Buffer stock** for their top sellers in regional distribution centers, so
   fulfillment decouples from vendor lead-time variance.
4. **Manual review of Computers**: at $1,500 a ticket, its 53% late rate on 442
   orders deserves individual-order attention, not aggregate treatment.

**Success metric:** segment late rate → network average (57%) or better; refund
cost per category.

## Problem 5 — The unmonitored backbone

**Evidence.** Two Standard Class routes — Central America and Western Europe —
each carry ~16.5k orders (~a fifth of network volume, $6.9M combined). They are
*currently reliable* (mean delay ≈ 0). That is exactly the risk: nothing watches
them, and a small drift in their delay distribution moves more revenue than the
entire cancellation hotspot segment.

**Solution.**
1. **Control-chart monitoring** of weekly mean delay and delay σ on both routes.
2. **Alert thresholds:** e.g. mean delay > +0.3 days sustained two consecutive
   weeks triggers review.
3. **Contingency capacity** pre-arranged with a second carrier for both lanes.
4. Include both routes as named items in **quarterly carrier business reviews**.

**Success metric:** alert lead time (drift detected before late rate crosses
45%); sustained on-schedule performance.

## Problem 6 — Risk is not priced in

**Evidence.** Delivery delay correlates ~0 with sales, profit, and discount rate:
the commercial system is blind to logistics risk. Meanwhile **19% of orders
already lose money**. Where the risky segments overlap loss-making orders, the
network pays extra to disappoint customers.

![Profit distribution](figures/02_profit_distribution.png)

**Solution.**
1. **Join this risk segmentation to margin data**: profit per order by route
   segment, flagging late-AND-loss-making combinations first.
2. **Price the promise:** premium delivery tiers that don't deliver premium
   reliability (Problems 1–2) should not carry premium prices until fixed.
3. **Review discounting** on high-risk routes — discounts on orders that arrive
   late compound the loss.

**Success metric:** share of loss-making orders within high-risk segments;
margin per segment.

---

## Limitations

These conclusions inherit the analysis limitations: no true supplier IDs
(category × department proxy), simulated data (the zero-variance First Class
pattern is cleaner than reality would be), the late-flag check is consistency
rather than external validation, and features are computed over the full
2015–2018 window rather than a rolling one. A production deployment would
recompute the same features on a rolling window and re-segment quarterly.
