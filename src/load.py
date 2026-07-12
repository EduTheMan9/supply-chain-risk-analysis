"""Load and clean the DataCo supply chain dataset."""

import pandas as pd

# PII, empty, or heavily missing columns — no risk signal.
DROP_COLUMNS = [
    "Customer Email",
    "Customer Password",
    "Customer Fname",
    "Customer Lname",
    "Customer Street",
    "Customer Zipcode",
    "Order Zipcode",
    "Product Description",
    "Product Image",
    "Product Status",
    "Latitude",
    "Longitude",
]

DATE_COLUMNS = ["order date (DateOrders)", "shipping date (DateOrders)"]


def load_data(path: str) -> pd.DataFrame:
    """Return the cleaned transaction-level dataframe with a delivery_delay column.

    delivery_delay = real shipping days - scheduled shipping days
    (positive = late, 0 = on time, negative = early).
    """
    df = pd.read_csv(path, encoding="latin-1", parse_dates=DATE_COLUMNS)
    df = df.drop(columns=DROP_COLUMNS)
    df["delivery_delay"] = (
        df["Days for shipping (real)"] - df["Days for shipment (scheduled)"]
    )
    return df
