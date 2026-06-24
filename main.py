"""Standalone entry point: runs the full ETL pipeline end-to-end."""

import logging
import sys
import time

from pipeline.loaders.db_connection import SessionLocal, init_db
from pipeline.extractors.csv_extractor import extract_csv
from pipeline.extractors.json_extractor import extract_json
from pipeline.extractors.api_extractor import extract_api
from pipeline.transformers.customer_transformer import transform_customers
from pipeline.transformers.product_transformer import transform_products
from pipeline.transformers.order_transformer import transform_orders
from pipeline.loaders.db_loader import load_customers, load_products, load_orders
from pipeline.config import API_BASE_URL
from pipeline.utils.logger import setup_logging

logger = logging.getLogger(__name__)


def run_customer_pipeline(session):
    raw = extract_csv("data/raw/customers.csv")
    clean = transform_customers(raw)
    loaded = load_customers(session, clean)
    return {"raw": len(raw), "loaded": loaded}


def run_product_pipeline(session):
    raw = extract_json("data/raw/products.json")
    clean = transform_products(raw)
    loaded = load_products(session, clean)
    return {"raw": len(raw), "loaded": loaded}


def run_order_pipeline(session):
    raw = extract_api(f"{API_BASE_URL}/posts")
    clean = transform_orders(raw)
    loaded = load_orders(session, clean)
    return {"raw": len(raw), "loaded": loaded}


def run_pipeline() -> int:
    setup_logging()    
    start = time.time()
    init_db()  # ensure tables exist

    results, errors = {}, {}
    sub_pipelines = [
        ("customers", run_customer_pipeline),
        ("products", run_product_pipeline),
        ("orders", run_order_pipeline),
    ]

    with SessionLocal() as session:
        for name, runner in sub_pipelines:
            try:
                results[name] = runner(session)
            except Exception as e:
                logger.exception(f"{name} pipeline failed")
                errors[name] = str(e)

    elapsed = time.time() - start
    print("\n===== PIPELINE SUMMARY =====")
    for name, res in results.items():
        print(f"  {name:10} raw={res['raw']:>4}  loaded={res['loaded']:>4}")
    for name, err in errors.items():
        print(f"  {name:10} FAILED: {err}")
    print(f"  elapsed: {elapsed:.2f}s")
    print("============================\n")

    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(run_pipeline())