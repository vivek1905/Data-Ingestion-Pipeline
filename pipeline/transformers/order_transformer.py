"""Order transformer: reshapes the raw API DataFrame into the orders schema."""

import pandas as pd


def transform_orders(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # 1. Rename API field names to match the relational schema
    rename_map = {
        "id": "order_id",
        "userId": "customer_id",
        "title": "description",
    }
    df = df.rename(columns=rename_map)

    # 2. Keep only the columns the schema needs (drop 'body')
    keep_cols = ["order_id", "customer_id", "description"]
    df = df[keep_cols]

    # 3. Coerce numeric keys; unparseable -> NaN
    df["order_id"] = pd.to_numeric(df["order_id"], errors="coerce")
    df["customer_id"] = pd.to_numeric(df["customer_id"], errors="coerce")

    # 4. Drop rows with null foreign keys (an order needs both IDs)
    df = df.dropna(subset=["order_id", "customer_id"])

    # 5. Cast keys to integers
    df["order_id"] = df["order_id"].astype(int)
    df["customer_id"] = df["customer_id"].astype(int)

    return df.reset_index(drop=True)