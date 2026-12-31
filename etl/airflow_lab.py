import os
import shlex
from datetime import datetime
from airflow import DAG
from airflow.operators.bash import BashOperator
root = shlex.quote(os.environ.get('PRODUCT_ROOT', '/opt/product'))
with DAG('product_demo', schedule='@daily', start_date=datetime(2025, 5, 1), catchup=False, max_active_runs=1) as dag:
    load = BashOperator(
        task_id='build', bash_command=f'cd {root} && .venv/bin/python build.py', retries=1)
    check = BashOperator(task_id='verify', bash_command=f'cd {root} && .venv/bin/python -m pytest -q')
    load >> check
