"""Database loader: UPSERTs cleaned DataFrames into PostgreSQL."""

from sqlalchemy.dialects.postgresql import insert
from pipeline.loaders.db_connection import Customer, Product, Order
import pandas as pd


def _upsert(session, model, df: pd.DataFrame, conflict_col: str) -> int:
    """Generic UPSERT: insert rows, update on primary-key conflict."""
    if df.empty:
        return 0

    # Convert NaN / NaT / pd.NA to native None for the DB driver
    safe = df.astype(object).where(pd.notnull(df), None)
    records = safe.to_dict(orient="records")

    table = model.__table__
    stmt = insert(table).values(records)

    # Build the SET clause from every non-primary-key column
    pk_cols = {col.name for col in table.primary_key.columns}
    update_cols = {
        c.name: c for c in stmt.excluded if c.name not in pk_cols
    }

    upsert_stmt = stmt.on_conflict_do_update(
        index_elements=[conflict_col],
        set_=update_cols,
    )

    try:
        session.execute(upsert_stmt)
        session.commit()
        return len(records)
    except Exception:
        session.rollback()
        raise


def load_customers(session, df: pd.DataFrame) -> int:
    return _upsert(session, Customer, df, "customer_id")


def load_products(session, df: pd.DataFrame) -> int:
    return _upsert(session, Product, df, "product_id")


def load_orders(session, df: pd.DataFrame) -> int:
    return _upsert(session, Order, df, "order_id")