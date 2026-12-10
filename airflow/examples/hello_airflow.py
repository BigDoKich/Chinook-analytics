import pendulum

from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator


with DAG(
    dag_id="hello_airflow",
    description="My first test DAG",
    start_date=pendulum.datetime(2026, 12, 10, tz="UTC"),
    schedule=None,
    catchup=False,
    tags=["learning"],
) as dag:

    hello_task = BashOperator(
        task_id="print_hello",
        bash_command='echo "Hello from Airflow!" && date',
    )
