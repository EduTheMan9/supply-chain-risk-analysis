# Power BI Dashboard — Open & Verify Guide

The dashboard ships as a **pre-built Power BI Project** (`supply_chain_risk.pbip`):
the semantic model (tables, relationships, all DAX measures, the alert rule) and
the three report pages are authored as code and validated against Microsoft's
published PBIR JSON schemas. You open it, refresh, and verify — no manual
assembly.

## 1. Generate the data (first time, or after the analysis changes)

```
.venv\Scripts\python.exe -m src.export
```

Writes 4 CSVs to `powerbi/data/` (gitignored). The model's Power Query loads them
from the **absolute path** `C:\Users\eduar\Supply_Chain_Analysis\powerbi\data\` —
if you move the project folder, update the paths in
`supply_chain_risk.SemanticModel/model.bim` (4 occurrences) or in
Power BI Desktop → Transform data.

## 2. Open

Double-click `powerbi/supply_chain_risk.pbip` (or File → Open in Power BI
Desktop). The project ships without cached data, so visuals start empty:
**Home → Refresh** loads the CSVs (~15 s).

If Desktop shows a *blocking error* naming a specific file, note the file and
error message — the report definition is externally authored and any
incompatibility with your Desktop version will point at one file. (Report it
back and it can be fixed; the semantic model and report are independent, so a
report-layer error never affects the model/DAX.)

## 3. Verify — the sanity checklist

Page **Network risk overview**:

| Check | Expected |
|---|---|
| Card: Late Rate | **57.3%** |
| Card: Mean Delay (days) | **0.57** |
| Card: Cancel Rate | **4.3%** |
| Card: High-Risk Revenue % | **34.9%** |
| Scatter: First Class routes | stack at late rate 100%, delay std 0 |
| Table (bottom) | high-risk routes only, Western Europe · Second Class first |

Page **Backbone delay monitor**: select `Central America | Standard Class` in
the slicer — the weekly line should hover near 0 delay, well under the 0.30
alert line. The breach-log table lists only consecutive-breach weeks.

Page **Hotspots & suppliers**: cancel-rate bar topped by
`Southern Africa | Same Day` (16.0%); supplier table topped by
`Golf Bags & Carts | Outdoors` (68.9%).

## 4. Two optional finishing touches (UI-only)

1. **Theme**: View → Themes → Browse for themes → `powerbi/theme.json`
   (project palette; high-risk red `#d03b3b` stays reserved).
2. **Top N on the cancel bar** (Hotspots page): visual-level filter →
   Top N → 8 by `Route Cancel Rate`, to match the report figure.
3. Conditional red on the revenue bar: Format → Bars → Colors → fx → rule
   `MAX(route_segments[high_risk]) = 1` → `#d03b3b`.

## 5. Save

Saving may prompt to upgrade storage formats (TMDL/PBIR) — either choice is
fine. Export a `.pbix` via File → Save As if you want a single shareable file
(`*.pbix` is gitignored).

---

## What's inside (for reference / interviews)

```
powerbi/
├── supply_chain_risk.pbip            # project entry point
├── supply_chain_risk.SemanticModel/
│   └── model.bim                     # TMSL: 4 tables (M partitions over the
│                                     #   CSVs), 3 relationships, 21 measures,
│                                     #   consec_breach calculated column
└── supply_chain_risk.Report/
    └── definition/                   # PBIR: 3 pages, 13 visuals, all
                                      #   schema-validated JSON
```

Key DAX shipped in the model:

- `Late Rate = AVERAGE(fact_orders[is_late])` — flags exported as 0/1 exactly so
  rates reduce to averages.
- `High-Risk Revenue % = DIVIDE(CALCULATE([Total Revenue],
  route_segments[high_risk] = 1), [Total Revenue])` — filter context flows
  fact ← route_segments through the `route_key` relationship.
- `consec_breach` (calculated column on `weekly_route_delay`) — 1 when a route's
  weekly mean delay exceeds +0.3 days for the second consecutive week;
  `Alert Weeks = SUM(consec_breach)` drives the monitor card and breach log.
- The monitor line chart plots `Weekly Mean Delay` against a constant
  `Alert Threshold = 0.3` measure — a measure-as-reference-line, which survives
  format changes better than an Analytics-pane constant line.
