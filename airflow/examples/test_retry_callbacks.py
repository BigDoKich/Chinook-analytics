from datetime import timedelta

import pendulum

from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator


def log_retry(context):
    ti = context["ti"]
    print(f"[RETRY] Task {ti.task_id}, attempt {ti.try_number}")


def log_failure(context):
    dag_run = context["dag_run"]
    print(f"[FAILURE] DAG {dag_run.dag_id} failed")


with DAG(
    dag_id="test_retry_callbacks",
    description="Test retries and failure callback",
    start_date=pendulum.datetime(2026, 12, 10, tz="UTC"),
    schedule=None,
    catchup=False,
    on_failure_callback=log_failure,
    tags=["learning", "test"],
) as dag:

    fail_on_purpose = BashOperator(
        task_id="fail_on_purpose",
        bash_command='echo "Intentional failure"; exit 1',
        retries=2,
        retry_delay=timedelta(seconds=10),
        on_retry_callback=log_retry,
    )
