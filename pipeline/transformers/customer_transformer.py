"""Customer transformer: cleans the raw customers DataFrame."""

import pandas as pd


def transform_customers(df: pd.DataFrame) -> pd.DataFrame:
    # Work on a copy so the caller's raw frame stays intact
    df = df.copy()

    # 1. Standardize column names: strip, lowercase, spaces -> underscores
    df.columns = (df.columns.str.strip()
                            .str.lower()
                            .str.replace(" ", "_", regex=False))

    # 2. Remove exact duplicate rows
    df = df.drop_duplicates().copy()

    # 3. Normalize email: lowercase + trim, then invalidate bad ones
    if "email" in df.columns:
        df["email"] = df["email"].astype("string").str.strip().str.lower()
        valid_email = df["email"].str.contains(
            r"^[\w\.-]+@[\w\.-]+\.\w+$", regex=True, na=False)
        df.loc[~valid_email, "email"] = pd.NA

    # 4. Normalize first name: trim + title-case
    if "first_name" in df.columns:
        df["first_name"] = df["first_name"].astype("string").str.strip().str.title()

    # 5. Coerce types (format='mixed' handles both 2022-03-15 and 2022/07/22)
    df["signup_date"] = pd.to_datetime(df["signup_date"], errors="coerce", format="mixed")
    df["annual_spend"] = pd.to_numeric(df["annual_spend"], errors="coerce")

    # 6. Drop rows missing critical identifiers
    df = df.dropna(subset=["first_name", "email"])

    # 7. Business rule: drop negative spend, but keep unknown (NaN) spend
    df = df[df["annual_spend"].isna() | (df["annual_spend"] >= 0)]

    return df.reset_index(drop=True)