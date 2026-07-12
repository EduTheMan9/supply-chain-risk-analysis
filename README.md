# Supply Chain Disruption Risk Analysis

Identifying high-risk distribution routes and suppliers in the DataCo Smart Supply
Chain dataset (~180k orders) with unsupervised machine learning: aggregation to
risk entities → PCA → K-Means → an actionable risk report.

![Route risk map](figures/09_route_clusters.png)

**➡ Full conclusions and per-problem action plan: [REPORT.md](REPORT.md)**

## Key findings

- **57% of all orders arrive later than scheduled.** Lateness is the norm, and
  shipping mode — not geography — is the dominant driver: region late rates are
  nearly flat (52–61%) while route-level (region × mode) rates span 20–100%.
- **First Class is late on every single order, by exactly +1 day** — a systematic
  schedule over-promise on the premium service, fixable by re-baselining the
  promised date rather than by logistics changes.
- **Second Class is the real operational problem**: +2.0 days mean delay with
  high variance (σ≈1.4) and an 80% late rate across ~35k orders.
- **Cancellation is an independent risk dimension.** PCA puts `cancel_rate` on
  its own near-pure component (loading 0.93): Same Day routes in Southern Africa
  and Canada silently cancel 12–16% of orders — invisible to any lateness metric.
- **34.9% of revenue (~$12.8M of $36.8M) flows through high-risk route segments.**
- Supplier proxies (category × department) separate on money more than delay:
  a "premium erratic niche" of 6 high-ticket categories combines the worst delays
  with the highest volatility.
- Delay risk is not priced in: delay correlates ~0 with sales and profit, and 19%
  of orders already lose money — late and unprofitable routes are compound risk.

## Methodology

1. **EDA** — data quality, delay/profit distributions, risk signal by mode,
   region, and category. Discovered `Late_delivery_risk` = "late AND not
   canceled", motivating a separate cancellation feature.
2. **Feature engineering** — orders aggregated to 92 routes (order region ×
   shipping mode) and 51 supplier proxies (category × department; the dataset has
   no supplier IDs), each with `mean_delay`, `delay_std`, `late_rate` (delivered
   orders only), `cancel_rate` (all orders), `order_count`, `avg_sales`; groups
   under 30 orders dropped.
3. **PCA** — StandardScaler + PCA per table, components kept to 85% variance.
   Loadings name four independent risk axes: chronic lateness, volatility,
   cancellation, exposure.
4. **K-Means** — k chosen by elbow + silhouette (routes k=7, s=0.55; suppliers
   k=5, s=0.35), clusters profiled in original units and named; segments verified
   against the dataset's own late-delivery flag.
5. **Risk report** — revenue exposure per segment, top risky routes/suppliers,
   five mitigation recommendations. See the end of
   [notebooks/analysis.ipynb](notebooks/analysis.ipynb).

## Structure

```
├── data/                # raw csv (gitignored)
├── figures/             # exported charts (01–10)
├── notebooks/
│   └── analysis.ipynb   # full pipeline: EDA → features → PCA → clustering → report
├── src/
│   ├── load.py          # load + clean, adds delivery_delay
│   ├── features.py      # aggregation to route/supplier level
│   └── model.py         # PCA + K-Means pipeline
└── requirements.txt
```

## Setup

Data: [DataCo Smart Supply Chain for Big Data Analysis](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis)
— place `DataCoSupplyChainDataset.csv` in `data/`.

```
py -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m jupyter nbconvert --to notebook --execute --inplace notebooks\analysis.ipynb
```

## Dashboard (Power BI)

A monitoring dashboard implementing the report's recommendation #5: KPI
overview, weekly backbone delay control charts with an alert rule, and
cancellation hotspots. Ships as a **code-authored Power BI Project** (PBIP):
TMSL semantic model + PBIR report JSON, validated against Microsoft's published
schemas.

```
.venv\Scripts\python.exe -m src.export   # writes powerbi/data/*.csv
```

Then open `powerbi/supply_chain_risk.pbip` in Power BI Desktop and hit
**Refresh**. Verification checklist and internals:
[powerbi/BUILD_GUIDE.md](powerbi/BUILD_GUIDE.md).

## Limitations

No true supplier IDs (category × department proxy); the dataset is simulated, so
some patterns are cleaner than real logistics data; the late-flag comparison is a
consistency check, not external validation; features are computed over the full
2015–2018 window rather than a rolling one.
