"""Product transformer: cleans the raw products DataFrame."""

import pandas as pd

ALLOWED_CATEGORIES = {"electronics", "kitchen", "furniture", "clothing"}


def transform_products(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # 1. Standardize column names
    df.columns = (df.columns.str.strip()
                            .str.lower()
                            .str.replace(" ", "_", regex=False))

    # 2. Trim whitespace in product names
    if "name" in df.columns:
        df["name"] = df["name"].astype("string").str.strip()

    # 3. Normalize category casing (lowercase + trim)
    if "category" in df.columns:
        df["category"] = df["category"].astype("string").str.strip().str.lower()

    # 4. Coerce numeric fields; unparseable -> NaN
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["stock"] = pd.to_numeric(df["stock"], errors="coerce")
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")

    # 5. Handle missing stock: treat unknown stock as 0
    df["stock"] = df["stock"].fillna(0).astype(int)

    # 6. Coerce datetimes
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")

    # 7. Deduplicate by business key (keep first occurrence)
    df = df.drop_duplicates(subset=["product_id"], keep="first").copy()

    # 8. Business rules: drop non-positive prices and out-of-range ratings
    df = df[df["price"] > 0]
    df = df[df["rating"].between(0, 5)]

    return df.reset_index(drop=True)