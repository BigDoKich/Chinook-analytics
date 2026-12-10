import pendulum

from datetime import timedelta
from airflow.sdk import DAG
from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator


def log_retry(context):
    ti = context["ti"]

    print(
        f"[RETRY] Task {ti.task_id} "
        f"is going to retry. Attempt: {ti.try_number}"
    )


def log_dag_success(context):
    dag_run = context["dag_run"]

    print(
        f"[SUCCESS] DAG {dag_run.dag_id} "
        f"completed successfully. Run ID: {dag_run.run_id}"
    )


def log_dag_failure(context):
    dag_run = context["dag_run"]
    print(
        f"[FAILURE] DAG {dag_run.dag_id} "
        f"failed. Run ID: {dag_run.run_id}"
    )

with DAG(
    dag_id="refresh_sales_mart",
    description="Refresh and validate Chinook sales mart",
    start_date=pendulum.datetime(2026, 12, 10, tz="UTC"),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,

    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=1),
        "retry_exponential_backoff": 2.0,
        "max_retry_delay": timedelta(minutes=5),
	"on_retry_callback": log_retry,
    },
    on_success_callback=log_dag_success,
    on_failure_callback=log_dag_failure,

    tags=["chinook", "postgres", "etl"],
) as dag:

    refresh_sales_mart = SQLExecuteQueryOperator(
        task_id="refresh_materialized_view",
        conn_id="chinook_postgres",
        sql="REFRESH MATERIALIZED VIEW marts.sales_mart;",
    )

    validate_sales_mart = SQLExecuteQueryOperator(
        task_id="validate_sales_mart",
        conn_id="chinook_postgres",
        sql="""
            SELECT
                COUNT(*) AS row_count,
                ROUND(SUM(line_revenue)::numeric, 2) AS total_revenue
            FROM marts.sales_mart;
        """,
        do_xcom_push=True,
    )

    refresh_sales_mart >> validate_sales_mart
