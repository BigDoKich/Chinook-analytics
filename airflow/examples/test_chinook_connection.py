import pendulum

from airflow.sdk import DAG
from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator


with DAG(
    dag_id="test_chinook_connection",
    description="Test connection to Chinook PostgreSQL",
    start_date=pendulum.datetime(2026, 12, 10, tz="UTC"),
    schedule=None,
    catchup=False,
    tags=["learning", "postgres"],
) as dag:

    check_connection = SQLExecuteQueryOperator(
        task_id="check_connection",
        conn_id="chinook_postgres",
        sql="""
            SELECT
                current_database(),
                current_user,
                COUNT(*)
            FROM marts.sales_mart;
        """,
        do_xcom_push=True,
    )
