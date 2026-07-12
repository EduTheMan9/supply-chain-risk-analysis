# Power BI Dashboard — Build Guide

Assembles the **Supply Chain Risk Monitor** in Power BI Desktop (tested against
2.155, Store version) from the exported tables. Time: ~30–45 min. Every number
you'll see is reproducible from `notebooks/analysis.ipynb`.

**Before starting** — regenerate the data (only needed after the analysis changes):

```
.venv\Scripts\python.exe -m src.export
```

This writes 4 CSVs into `powerbi/data/`:

| Table | Grain | Rows | Purpose |
|---|---|---|---|
| `fact_orders` | order item | 180,519 | all slicing/filtering |
| `route_segments` | region × mode | 92 | segment names, high-risk flags, revenue |
| `supplier_segments` | category × department | 51 | supplier segment names |
| `weekly_route_delay` | route × week | ~2,800 | the monitor page |

---

## 1. Import & model

1. **Get Data → Text/CSV** — import all four files from `powerbi/data/`.
2. In Power Query, confirm types: `order_date` and `week` = Date/Time,
   `is_late` / `is_canceled` / `high_risk` = Whole Number, rates = Decimal.
   **Close & Apply.**
3. **Model view** — create these relationships (all many-to-one, single
   direction, from fact side to dimension side):
   - `fact_orders[route_key]` → `route_segments[route_key]`
   - `fact_orders[supplier_key]` → `supplier_segments[supplier_key]`
   - `weekly_route_delay[route_key]` → `route_segments[route_key]`
4. **View → Themes → Browse for themes** → select `powerbi/theme.json`.

## 2. Measures

Create on `fact_orders` (Modeling → New measure), verbatim:

```dax
Total Orders = COUNTROWS(fact_orders)

Total Revenue = SUM(fact_orders[sales])

Late Rate = AVERAGE(fact_orders[is_late])

Cancel Rate = AVERAGE(fact_orders[is_canceled])

Mean Delay (days) = AVERAGE(fact_orders[delivery_delay])

High-Risk Revenue = CALCULATE([Total Revenue], route_segments[high_risk] = 1)

High-Risk Revenue % = DIVIDE([High-Risk Revenue], [Total Revenue])
```

Format `Late Rate`, `Cancel Rate`, `High-Risk Revenue %` as percentages (1
decimal), `Mean Delay (days)` as decimal (2), revenue as currency ($, 0 decimals).

On `weekly_route_delay`, one **calculated column** for the alert rule from
REPORT.md (mean delay > +0.3 days for 2 consecutive weeks):

```dax
consec_breach =
VAR thisWeek = weekly_route_delay[week]
VAR thisRoute = weekly_route_delay[route_key]
VAR prevWeekDelay =
    CALCULATE(
        MAX(weekly_route_delay[mean_delay]),
        FILTER(
            ALL(weekly_route_delay),
            weekly_route_delay[route_key] = thisRoute
                && weekly_route_delay[week]
                    = CALCULATE(
                        MAX(weekly_route_delay[week]),
                        FILTER(
                            ALL(weekly_route_delay),
                            weekly_route_delay[route_key] = thisRoute
                                && weekly_route_delay[week] < thisWeek
                        )
                    )
        )
    )
RETURN
IF(weekly_route_delay[mean_delay] > 0.3 && prevWeekDelay > 0.3, 1, 0)
```

And one measure:

```dax
Alert Weeks = CALCULATE(SUM(weekly_route_delay[consec_breach]))
```

## 3. Page 1 — Network risk overview

- **Four cards** across the top: `Late Rate`, `Mean Delay (days)`,
  `Cancel Rate`, `High-Risk Revenue %`.
  Expected values: **57.3% · 0.57 · 4.3% · 34.9%** — if these don't match,
  stop and re-check the import.
- **Bar chart** (left, half width): *Revenue by route segment*.
  Y = `route_segments[segment]`, X = `Total Revenue`, sorted descending.
  Conditional formatting on bar color: Format → Data colors → fx → rule on
  `MAX(route_segments[high_risk])` — `1` → `#d03b3b`, `0` → `#898781`.
- **Scatter chart** (right): *Where each route sits*.
  Values = `route_segments[route_key]`, X = `late_rate`, Y = `delay_std`,
  Size = `order_count`, Legend = `segment`. The theme's 8 colors map the 7
  segments; First Class routes will stack at x=1.0, y=0.
- **Table** (bottom): top risky routes. Fields: `route_key`, `segment`,
  `late_rate`, `mean_delay`, `cancel_rate`, `revenue`; filter (visual-level):
  `high_risk` = 1; sort by `revenue` descending.

## 4. Page 2 — Backbone monitor

The REPORT.md recommendation #5 made real.

- **Slicer** (left rail): `route_segments[route_key]`, list style. Default
  selection: `Central America | Standard Class` and
  `Western Europe | Standard Class`.
- **Line chart** (main): X = `weekly_route_delay[week]`, Y = average of
  `mean_delay`, Legend = `route_key`.
  Add the threshold: Analytics pane → **Constant line** at `0.3`, color
  `#d03b3b`, dashed off (solid), label "alert threshold +0.3d".
- **Card**: `Alert Weeks` — weeks in consecutive breach for the current
  selection.
- **Table** (below): breach log. Fields: `route_key`, `week`, `mean_delay`,
  `orders`; visual-level filter `consec_breach` = 1; sort by `week` descending.
- Optional: second line chart with `delay_std` to watch volatility drift.

## 5. Page 3 — Hotspots & suppliers

- **Bar chart** (left): *Cancellation hotspots*.
  Y = `route_segments[route_key]`, X = average of `cancel_rate`, top 8 by
  `cancel_rate` (visual-level Top N filter). Analytics → Constant line at
  `0.043`, label "network avg 4.3%". Conditional color rule: `cancel_rate`
  \> 0.10 → `#d03b3b`, else `#2a78d6`.
- **Table** (right): supplier segments. Fields from `supplier_segments`:
  `supplier_key`, `segment`, `late_rate`, `delay_std`, `avg_sales`,
  `order_count`; conditional background on `late_rate` (white → `#d03b3b`).
  Sort by `late_rate` descending — Golf Bags & Carts should top the list at
  68.9%.

## 6. Save

Save as `powerbi/supply_chain_risk.pbix`. The file is gitignored (binary, and
regenerable from data + this guide); screenshot the overview page into
`figures/13_dashboard.png` if you want it in the README.

## Sanity checklist

| Check | Expected |
|---|---|
| Card: Late Rate | 57.3% |
| Card: Cancel Rate | 4.3% |
| Card: High-Risk Revenue % | 34.9% |
| Scatter: First Class routes | vertical stack at late_rate = 100%, σ = 0 |
| Hotspot bar: Southern Africa \| Same Day | 16.0% |
| Supplier table top row | Golf Bags & Carts \| Outdoors, 68.9% |
