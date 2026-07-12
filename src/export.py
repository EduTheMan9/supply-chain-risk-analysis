"""Export analysis-ready tables for the Power BI dashboard."""

from pathlib import Path

import pandas as pd

from src.features import (
    ROUTE_FEATURES,
    SUPPLIER_FEATURES,
    aggregate_routes,
    aggregate_suppliers,
)
from src.load import load_data
from src.model import (
    ROUTE_CLUSTER_NAMES,
    ROUTE_HIGH_RISK,
    ROUTE_K,
    SUPPLIER_CLUSTER_NAMES,
    SUPPLIER_HIGH_RISK,
    SUPPLIER_K,
    fit_kmeans,
    fit_pca,
)

FACT_COLUMNS = {
    "order date (DateOrders)": "order_date",
    "Order Region": "order_region",
    "Market": "market",
    "Shipping Mode": "shipping_mode",
    "Category Name": "category",
    "Department Name": "department",
    "Sales": "sales",
    "Order Profit Per Order": "profit",
    "delivery_delay": "delivery_delay",
}


def export_powerbi_tables(df: pd.DataFrame, out_dir: str) -> None:
    """Write fact_orders, route_segments, supplier_segments and
    weekly_route_delay CSVs into `out_dir`."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    routes = aggregate_routes(df)
    suppliers = aggregate_suppliers(df)
    routes["cluster"] = fit_kmeans(fit_pca(routes[ROUTE_FEATURES])[1], ROUTE_K)
    suppliers["cluster"] = fit_kmeans(
        fit_pca(suppliers[SUPPLIER_FEATURES])[1], SUPPLIER_K
    )
    routes["segment"] = routes["cluster"].map(ROUTE_CLUSTER_NAMES)
    routes["high_risk"] = routes["cluster"].isin(ROUTE_HIGH_RISK).astype(int)
    routes["route_key"] = routes["Order Region"] + " | " + routes["Shipping Mode"]
    suppliers["segment"] = suppliers["cluster"].map(SUPPLIER_CLUSTER_NAMES)
    suppliers["high_risk"] = suppliers["cluster"].isin(SUPPLIER_HIGH_RISK).astype(int)
    suppliers["supplier_key"] = (
        suppliers["Category Name"] + " | " + suppliers["Department Name"]
    )

    fact = df[list(FACT_COLUMNS)].rename(columns=FACT_COLUMNS)
    # 0/1 instead of True/False so Power BI measures reduce to AVERAGE()
    fact["is_late"] = (df["delivery_delay"] > 0).astype(int)
    fact["is_canceled"] = (df["Delivery Status"] == "Shipping canceled").astype(int)
    fact["route_key"] = fact["order_region"] + " | " + fact["shipping_mode"]
    fact["supplier_key"] = fact["category"] + " | " + fact["department"]

    # revenue per route for the segment table
    routes = routes.merge(
        fact.groupby("route_key")["sales"].sum().rename("revenue"), on="route_key"
    )

    weekly = (
        fact.assign(week=fact["order_date"].dt.to_period("W").dt.start_time)
        .groupby(["route_key", "week"])
        .agg(mean_delay=("delivery_delay", "mean"),
             delay_std=("delivery_delay", "std"),
             orders=("delivery_delay", "size"))
        .reset_index()
    )

    fact.to_csv(out / "fact_orders.csv", index=False)
    routes.drop(columns="cluster").to_csv(out / "route_segments.csv", index=False)
    suppliers.drop(columns="cluster").to_csv(out / "supplier_segments.csv", index=False)
    weekly.to_csv(out / "weekly_route_delay.csv", index=False)


if __name__ == "__main__":
    export_powerbi_tables(load_data("data/DataCoSupplyChainDataset.csv"), "powerbi/data")
    print("exported to powerbi/data/")
