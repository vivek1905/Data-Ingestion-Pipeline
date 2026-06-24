"""Airflow DAG: runs the ETL ingestion pipeline on a schedule."""

from airflow.decorators import dag, task
from datetime import datetime, timedelta

from dag_utils import (
    initialize_database,
    run_customer_pipeline,
    run_product_pipeline,
    run_order_pipeline,
)

default_args = {
    "owner": "data_eng",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}


@dag(
    dag_id="etl_ingestion_pipeline",
    default_args=default_args,
    schedule="@daily",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["ingestion"],
)
def etl_ingestion_dag():

    @task
    def init_db_task():
        return initialize_database()

    @task
    def etl_customers(db_ready):
        return run_customer_pipeline()

    @task
    def etl_products(db_ready):
        return run_product_pipeline()

    @task
    def etl_orders(db_ready):
        return run_order_pipeline()

    @task
    def summarize(cust, prod, order):
        print(f"Customers: {cust}")
        print(f"Products:  {prod}")
        print(f"Orders:    {order}")

    # Wire the dependencies
    ready = init_db_task()
    c = etl_customers(ready)
    p = etl_products(ready)
    o = etl_orders(ready)
    summarize(c, p, o)


dag = etl_ingestion_dag()