"""Aggregate transactions to route and supplier-proxy level for clustering."""

import pandas as pd

# Groups with fewer orders than this produce noisy aggregates (a late rate
# from 5 orders is meaningless) and are dropped.
MIN_ORDERS = 30

CANCELED = "Shipping canceled"

# Clustering feature sets. avg_sales is near-constant across routes (~$180-220),
# so standardizing it would inflate noise — it is a supplier-level feature only
# (routes keep it in the table for reporting).
ROUTE_FEATURES = ["mean_delay", "delay_std", "late_rate", "cancel_rate", "order_count"]
SUPPLIER_FEATURES = ROUTE_FEATURES + ["avg_sales"]


def _group_metrics(g: pd.DataFrame) -> pd.Series:
    """Compute the risk metrics for one route / supplier-proxy group.

    `g` holds all transaction rows of the group. Canceled shipments never
    completed a delivery, so delay-based metrics must be computed on
    delivered orders only — but cancellation itself is a risk signal,
    captured as a rate over ALL of the group's orders.
    """
    delivered = g[g["Delivery Status"] != CANCELED]
    return pd.Series({
        "mean_delay": delivered["delivery_delay"].mean(),
        "delay_std": delivered["delivery_delay"].std(),
        "late_rate": (delivered["delivery_delay"] > 0).mean(),
        "cancel_rate": (g["Delivery Status"] == CANCELED).mean(),
        "order_count": len(g),
        "avg_sales": g["Sales"].mean(),
    })


def _aggregate(df: pd.DataFrame, group_cols: list[str]) -> pd.DataFrame:
    agg = df.groupby(group_cols, observed=True).apply(_group_metrics)
    agg = agg[agg["order_count"] >= MIN_ORDERS]
    agg["order_count"] = agg["order_count"].astype(int)
    return agg.reset_index()


def aggregate_routes(df: pd.DataFrame) -> pd.DataFrame:
    """One row per (order region, shipping mode) route."""
    return _aggregate(df, ["Order Region", "Shipping Mode"])


def aggregate_suppliers(df: pd.DataFrame) -> pd.DataFrame:
    """One row per (category, department) supplier proxy — the dataset has
    no supplier IDs, so this is the closest actionable unit."""
    return _aggregate(df, ["Category Name", "Department Name"])
