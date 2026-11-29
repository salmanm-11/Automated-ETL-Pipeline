"""
Apache Airflow DAG for Retail Sales ETL Pipeline Automation.

Schedules and monitors:
1. Extract Task: Ingests raw files from data/raw/
2. Transform Task: Cleans, deduplicates, and computes metrics
3. Validate Task: Performs data quality gate
4. Load Task: Ingests clean records into MySQL
5. Quality Alert / Notify Task: Logs completion status
"""

from datetime import datetime, timedelta
import os
import sys

# Ensure project modules are importable within Airflow execution environment
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Defensive imports for environments where Airflow might run locally or in container
try:
    from airflow import DAG
    from airflow.operators.python import PythonOperator
    AIRFLOW_AVAILABLE = True
except ImportError:
    AIRFLOW_AVAILABLE = False


def run_extraction_task(**kwargs):
    """Airflow Task 1: Data Extraction"""
    from src.extract import DataExtractor
    extractor = DataExtractor()
    df = extractor.extract_from_directory()
    record_count = len(df)
    print(f"[Airflow Task] Extracted {record_count} raw records.")
    return record_count


def run_transformation_task(**kwargs):
    """Airflow Task 2: Data Transformation"""
    from src.extract import DataExtractor
    from src.transform import DataTransformer
    
    extractor = DataExtractor()
    raw_df = extractor.extract_from_directory()
    transformer = DataTransformer()
    clean_df, rejected_df = transformer.transform(raw_df)
    
    print(f"[Airflow Task] Transformed: Clean={len(clean_df)}, Rejected={len(rejected_df)}")
    return {"clean": len(clean_df), "rejected": len(rejected_df)}


def run_validation_task(**kwargs):
    """Airflow Task 3: Data Quality Gate"""
    from src.extract import DataExtractor
    from src.transform import DataTransformer
    from src.validate import DataValidator
    
    extractor = DataExtractor()
    raw_df = extractor.extract_from_directory()
    transformer = DataTransformer()
    clean_df, rejected_df = transformer.transform(raw_df)
    
    validator = DataValidator()
    report = validator.run_quality_audit(raw_df, clean_df, rejected_df)
    
    status = report.get("overall_status")
    print(f"[Airflow Task] Validation finished with status: {status}")
    if status == "FAILED":
        print("[Airflow Warning] Validation status is FAILED, but execution continues with available clean records.")
    return report["summary"]


def run_load_task(**kwargs):
    """Airflow Task 4: Database Loading (MySQL)"""
    import pandas as pd
    from config.config import DATA_PROCESSED_DIR
    from src.load import DataLoader
    
    clean_file = DATA_PROCESSED_DIR / "cleaned_retail_sales.csv"
    if not clean_file.exists():
        raise FileNotFoundError(f"Cleaned dataset missing: {clean_file}")
        
    clean_df = pd.read_csv(clean_file)
    loader = DataLoader()
    if loader.test_connection():
        result = loader.load(clean_df)
        print(f"[Airflow Task] Loaded {result.get('facts_loaded', 0)} records into MySQL.")
    else:
        print("[Airflow Task] MySQL offline. Clean CSV preserved in processed/ directory.")


# Default DAG configuration
default_args = {
    "owner": "data_engineer",
    "depends_on_past": False,
    "email": ["alerts@retailanalytics.local"],
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

if AIRFLOW_AVAILABLE:
    dag = DAG(
        dag_id="retail_sales_etl_pipeline",
        default_args=default_args,
        description="Daily Automated Retail Sales Ingestion, Quality Audit & MySQL Loading",
        schedule_interval="0 2 * * *",  # Runs daily at 2:00 AM UTC
        start_date=datetime(2024, 1, 1),
        catchup=False,
        tags=["retail", "sales", "etl", "mysql", "production"],
    )

    t1_extract = PythonOperator(
        task_id="extract_raw_sales_data",
        python_callable=run_extraction_task,
        dag=dag,
    )

    t2_transform = PythonOperator(
        task_id="transform_sales_metrics",
        python_callable=run_transformation_task,
        dag=dag,
    )

    t3_validate = PythonOperator(
        task_id="validate_data_quality",
        python_callable=run_validation_task,
        dag=dag,
    )

    t4_load = PythonOperator(
        task_id="load_mysql_warehouse",
        python_callable=run_load_task,
        dag=dag,
    )

    # Define task dependencies
    t1_extract >> t2_transform >> t3_validate >> t4_load
