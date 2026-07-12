# Supply Chain Disruption Risk Analysis

Identifying high-risk suppliers and distribution routes in the DataCo Smart Supply
Chain dataset using unsupervised machine learning (aggregation → PCA → K-Means).

## Data

[DataCo Smart Supply Chain for Big Data Analysis](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis)
(~180k transaction-level order records). Place `DataCoSupplyChainDataset.csv` in
`data/` (gitignored).

## Structure

```
├── data/                # raw csv (gitignored)
├── figures/             # exported charts
├── notebooks/
│   └── analysis.ipynb   # full pipeline: EDA → features → PCA → clustering → risk report
├── src/
│   ├── load.py          # load + clean, returns a dataframe
│   ├── features.py      # aggregation to route/supplier level
│   └── model.py         # PCA + KMeans pipeline
└── requirements.txt
```

## Setup

```
py -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

## Methodology & findings

_In progress — filled in as phases complete._
