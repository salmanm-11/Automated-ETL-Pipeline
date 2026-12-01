# Automated Retail Sales ETL Pipeline & Analytics System

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg?logo=python&logoColor=white)](https://python.org)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-orange.svg?logo=mysql&logoColor=white)](https://www.mysql.com/)
[![Pandas](https://img.shields.io/badge/Pandas-2.3-darkblue.svg?logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Apache Airflow](https://img.shields.io/badge/Apache%20Airflow-2.8-teal.svg?logo=apacheairflow&logoColor=white)](https://airflow.apache.org/)
[![Power BI](https://img.shields.io/badge/Power%20BI-Desktop-yellow.svg?logo=powerbi&logoColor=white)](https://powerbi.microsoft.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Monitoring%20UI-FF4B4B.svg?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Tests](https://img.shields.io/badge/Tests-Passing%20(9%2F9)-brightgreen.svg?logo=pytest&logoColor=white)](https://docs.pytest.org/)

A complete, production-oriented **Data Engineering ETL Pipeline & Analytics System** built with Python, Pandas, NumPy, SQLAlchemy, MySQL, Apache Airflow, Streamlit, and Power BI. It ingests multi-batch retail sales CSV files, cleans and standardizes messy records, enforces automated data quality gates, loads an analytics-ready Star Schema in MySQL, and powers both a Web/Streamlit monitoring UI and Power BI executive dashboards.

---

## Table of Contents

- [Project Overview](#-project-overview)
- [Business Problem](#-business-problem)
- [Project Objectives](#-project-objectives)
- [ETL Architecture & Pipeline Workflow](#-etl-architecture--pipeline-workflow)
- [Technology Stack](#-technology-stack)
- [Project Folder Structure](#-project-folder-structure)
- [Installation Instructions](#-installation-instructions)
- [Configuration Instructions](#-configuration-instructions)
- [Execution Instructions](#-execution-instructions)
- [Database Schema](#-database-schema)
- [Power BI Integration](#-power-bi-integration)
- [Monitoring Dashboards & Screenshots](#-monitoring-dashboards--screenshots)
- [Testing Instructions](#-testing-instructions)
- [Future Enhancements](#-future-enhancements)

---

## Project Overview

The **Automated Retail Sales ETL Pipeline & Analytics System** demonstrates end-to-end data engineering best practices:
- **Modular ETL Architecture**: Clean separation of concerns across `extract.py`, `transform.py`, `validate.py`, `load.py`, and `pipeline.py`.
- **Automated Data Quality & Quarantine**: Validates schemas, nulls, duplicate keys, date formats, and numeric domain constraints—quarantining bad rows with explicit rejection reasons into `data/rejected/` and exporting JSON/CSV audit reports into `reports/`.
- **Idempotent Warehouse Loading**: Uses SQLAlchemy and PyMySQL with `ON DUPLICATE KEY UPDATE` to populate normalized Star Schema dimensions and fact tables in MySQL (`retail_analytics`).
- **Scheduling & Containerization**: Includes an Apache Airflow DAG (`retail_sales_etl_pipeline`) and `docker-compose.yml` for Windows/Linux execution.
- **Interactive Monitoring**: Includes both a serverless-ready Web Control Center (`main.py` / `vercel.json`) with drag-and-drop CSV inspection and a local Streamlit Monitoring Hub (`src/dashboard.py`).

---

## Business Problem

Multi-channel retail businesses receive daily transaction exports from stores, e-commerce checkouts, and regional warehouses. Raw datasets frequently contain:
- **Inconsistent Schemas & Date Formats**: Column names with mixed casing/spaces (`Order Date`, `Customer Name`) and non-uniform dates (`YYYY-MM-DD`, `MM/DD/YYYY`, `DD-MM-YYYY`, or malformed strings).
- **Corrupted & Duplicate Records**: Duplicate transaction rows from retries, negative item quantities, invalid unit prices, and missing customer or shipping fields.
- **Lack of Analytics Modeling**: Querying raw CSV dumps directly in BI tools is slow, error-prone, and lacks calculated business KPIs such as Net Revenue, COGS, Profit, and Profit Margin %.

---

## Project Objectives

1. **Reliable Extraction**: Read single or multiple CSV files cleanly without mutating raw source data, with a built-in REST API extraction interface for future expansion.
2. **Standardized Transformation**: Deduplicate business keys, standardize column names to `snake_case`, normalize dates to ISO-8601 (`YYYY-MM-DD`), enforce numeric types, and compute financial KPIs.
3. **Automated Quality Auditing**: Validate every batch against schema and domain rules, quarantine defective records, and generate audit summaries.
4. **Relational Warehousing**: Model and load clean records into a MySQL Star Schema (`dim_customers`, `dim_products`, `dim_geography`, `fact_sales`, and `vw_retail_sales_analytics`).
5. **Automation & Observability**: Orchestrate daily runs via Apache Airflow, track execution logs in `logs/`, and visualize health/KPIs via Streamlit, the Web UI, and Power BI.

---

## ETL Architecture & Pipeline Workflow

```text
+-----------------------------------------------------------------------------------+
|                              1. DATA EXTRACTION                                   |
|  - Multi-file CSV ingestion from data/raw/ (read-only, tracks source_file)        |
|  - Optional REST API extractor interface (DataExtractor.extract_from_api)         |
+-----------------------------------------+-----------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                            2. DATA TRANSFORMATION                                 |
|  - Standardize headers to lowercase snake_case                                    |
|  - Flag duplicates on (order_id, product_id, customer_id)                         |
|  - Parse mixed date formats to YYYY-MM-DD & coerce numeric columns                |
|  - Compute gross_revenue, discount_amount, net_revenue, cogs, profit, margin %    |
+-----------------------------------------+-----------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                        3. DATA VALIDATION & QUALITY AUDIT                         |
|  - Check required 17 columns, missing values, duplicates, and numeric/date rules  |
|  - Export clean rows   -> data/processed/cleaned_retail_sales.csv                 |
|  - Quarantine bad rows -> data/rejected/rejected_records.csv (with reason)        |
|  - Save audit reports  -> reports/data_quality_report_*.json & summary CSV        |
+-----------------------------------------+-----------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                        4. MYSQL STAR SCHEMA WAREHOUSE                             |
|  - Upsert dimensions: dim_customers, dim_products                                 |
|  - Batch upsert facts: fact_sales (unique constraint uq_order_product)            |
|  - Expose unified Power BI view: vw_retail_sales_analytics                        |
+--------------------+---------------------------------------+----------------------+
                     |                                       |
                     v                                       v
+------------------------------------+    +-----------------------------------------+
|        5. BI & ANALYTICS           |    |     6. AUTOMATION & MONITORING          |
|  - Power BI Desktop (MySQL / CSV)  |    |  - Apache Airflow DAG (daily 02:00 UTC) |
|  - Executive KPIs & DAX Measures   |    |  - Streamlit Hub & Web Control Center   |
+------------------------------------+    +-----------------------------------------+
```

### Pipeline Execution Order (`src/pipeline.py`)
1. **Extract** (`DataExtractor.extract_from_directory`) reads all `*.csv` files in `data/raw/`.
2. **Transform** (`DataTransformer.transform`) cleans headers, parses dates/numbers, calculates revenue/profit metrics, and splits records into `clean_df` and `rejected_df`.
3. **Validate** (`DataValidator.run_quality_audit`) verifies schema compliance, missing values, duplicates, and domain rule violations, writing JSON and CSV quality reports.
4. **Load** (`DataLoader.load`) initializes `database/schema.sql` if needed, upserts dimension tables, and batch-loads `fact_sales` (or skips gracefully if MySQL is offline while keeping `cleaned_retail_sales.csv` ready).

---

## Technology Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Language** | Python 3.12 | Core ETL logic, CLI, web entrypoint, and automation |
| **Data Processing** | Pandas, NumPy | Vectorized cleaning, deduplication, and metric calculations |
| **Database & ORM** | MySQL 8.0, SQLAlchemy, PyMySQL | Relational Star Schema warehouse and idempotent upserts |
| **Orchestration** | Apache Airflow 2.8 (Docker) | Scheduled DAG execution, retries, and task monitoring |
| **BI & Visualization** | Microsoft Power BI Desktop | Executive sales, profit, category, and regional dashboards |
| **Monitoring UI** | Streamlit, Plotly, Chart.js | Interactive pipeline health, quarantine, and staging views |
| **Testing & Config** | Pytest, python-dotenv | Automated unit tests and environment-based secret management |

---

## Project Folder Structure

```text
Automated-ETL-Pipeline/
│
├── airflow/
│   └── dags/
│       └── retail_etl_dag.py          # Airflow DAG (extract -> transform -> validate -> load)
│
├── config/
│   ├── __init__.py
│   └── config.py                      # Environment variables, paths, and REQUIRED_COLUMNS
│
├── data/
│   ├── raw/                           # Immutable input CSV batches (part1 & part2)
│   ├── processed/                     # Output cleaned_retail_sales.csv
│   └── rejected/                      # Quarantined rejected_records.csv with reasons
│
├── database/
│   ├── schema.sql                     # Star Schema DDL, indexes, constraints & Power BI view
│   ├── sample_queries.sql             # 7 analytical SQL queries for business KPIs
│   └── POWER_BI_GUIDE.md              # Power BI Desktop setup, Star Schema diagram & DAX
│
├── logs/                              # Timestamped daily pipeline execution logs
│
├── reports/                           # JSON quality reports, summary CSV & run manifest
│
├── src/
│   ├── generate_sample_data.py        # Deterministic sample dataset generator (with edge cases)
│   ├── logger.py                      # Dual console + file logger
│   ├── extract.py                     # Multi-CSV & REST API extraction module
│   ├── transform.py                   # Cleansing, deduplication & financial metric engine
│   ├── validate.py                    # Schema, null, duplicate & domain validation suite
│   ├── load.py                        # SQLAlchemy Star Schema MySQL loader
│   ├── pipeline.py                    # Master ETL orchestrator & manifest writer
│   └── dashboard.py                   # Streamlit monitoring & analytics dashboard
│
├── tests/
│   ├── test_extract.py                # Unit tests for CSV & directory extraction
│   ├── test_transform.py              # Unit tests for column cleaning, dedup & profit math
│   └── test_validate.py               # Unit tests for schema & domain rule validation
│
├── .env.example                       # Template for database credentials & paths
├── .gitignore                         # Excludes .env, caches, logs, and generated outputs
├── docker-compose.yml                 # Docker setup for MySQL 8.0 + Airflow Webserver/Scheduler
├── LICENSE                            # Repository license
├── main.py                            # CLI runner + Web Control Center & Vercel entrypoint
├── requirements.txt                   # Python dependencies
├── vercel.json                        # Serverless routing config for main.py
└── README.md                          # Project documentation
```

---

## Installation Instructions

### Prerequisites
- Python 3.10+ (tested on Python 3.12 on Windows)
- Git
- MySQL 8.0 (local installation or Docker Desktop)
- *(Optional)* Power BI Desktop for BI dashboards

### Setup Steps (Windows PowerShell)

1. **Clone the repository**
   ```powershell
   git clone https://github.com/salmanm-11/Automated-ETL-Pipeline.git
   cd Automated-ETL-Pipeline
   ```

2. **Create and activate a virtual environment**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**
   ```powershell
   pip install -r requirements.txt
   ```

---

## Configuration Instructions

Never hardcode database passwords or credentials in source files. Configure the pipeline using `.env`:

1. **Copy the environment template**
   ```powershell
   Copy-Item .env.example .env
   ```

2. **Edit `.env` with your MySQL settings**
   ```ini
   DB_HOST=localhost
   DB_PORT=3306
   DB_NAME=retail_analytics
   DB_USER=root
   DB_PASSWORD=your_secure_password_here

   DATA_RAW_DIR=data/raw
   DATA_PROCESSED_DIR=data/processed
   DATA_REJECTED_DIR=data/rejected
   REPORTS_DIR=reports
   LOGS_DIR=logs
   LOG_LEVEL=INFO
   BATCH_SIZE=1000
   ```

3. *(Optional)* Initialize the MySQL schema manually if needed (also executed automatically by `DataLoader`):
   ```powershell
   mysql -u root -p < database/schema.sql
   ```

---

## Execution Instructions

### 1. Run the Full ETL Pipeline (CLI)
```powershell
# Run full pipeline (Extract -> Transform -> Validate -> Load to MySQL)
python main.py

# Regenerate sample CSV batches before running the pipeline
python main.py --demo

# Run Extract, Transform, and Validate without connecting to MySQL
python main.py --skip-db
```

### 2. Run Individual Modules
```powershell
python src/generate_sample_data.py
python -m src.extract
python -m src.transform
python -m src.validate
python -m src.load
```

### 3. Launch the Streamlit Monitoring Dashboard
```powershell
streamlit run src/dashboard.py
```

### 4. Run with Apache Airflow & MySQL (Docker on Windows)
Since native Apache Airflow execution is not supported directly on Windows, use the included `docker-compose.yml` (or WSL2):
```powershell
docker-compose up -d
```
- Access the Airflow UI at `http://localhost:8080` (default credentials: `admin` / `admin`).
- Enable the `retail_sales_etl_pipeline` DAG (scheduled daily at `0 2 * * *` UTC).

---

## Database Schema

The warehouse database `retail_analytics` (defined in [`database/schema.sql`](database/schema.sql)) follows a **Star Schema** design:

- **`dim_customers`**: `customer_id` (PK), `customer_name`, `customer_segment`, timestamps.
- **`dim_products`**: `product_id` (PK), `product_name`, `category`, `sub_category`, timestamps.
- **`dim_geography`**: `geo_id` (PK), `region`, `state`, `city` with unique key `(region, state, city)`.
- **`fact_sales`**: `sales_id` (PK), `order_id`, `order_date`, `customer_id` (FK), `product_id` (FK), `region`, `city`, `state`, `quantity`, `unit_price`, `discount`, `shipping_cost`, `gross_revenue`, `discount_amount`, `net_revenue`, `cogs`, `profit`, `profit_margin_pct`, `total_amount`, `payment_method`, `source_file`, `loaded_at`, plus unique constraint `uq_order_product (order_id, product_id, customer_id)` to prevent duplicate inserts.
- **`vw_retail_sales_analytics`**: Pre-joined analytical view with calendar attributes (`order_year`, `order_month`, `order_month_name`, `order_quarter`) optimized for Power BI.

Explore ready-to-run analytical SQL queries in [`database/sample_queries.sql`](database/sample_queries.sql).

---

## Power BI Integration

See [`database/POWER_BI_GUIDE.md`](database/POWER_BI_GUIDE.md) for the complete setup walkthrough, Star Schema relationship diagram, and DAX measures for:
- **Total Revenue**, **Total Profit**, **Profit Margin %**, **Total Orders**, and **Average Order Value (AOV)**
- **Monthly Sales & Profit Trends**
- **Product Performance & Category Analysis**
- **Regional Sales Performance & Customer Segment Share**

Quick connection path in **Power BI Desktop**:
1. **Get Data** → **MySQL database** → Server: `localhost:3306`, Database: `retail_analytics`.
2. Select `vw_retail_sales_analytics` (or load `fact_sales`, `dim_customers`, and `dim_products`).
3. Alternatively, connect directly to `data/processed/cleaned_retail_sales.csv` when running in offline mode.

---

## Monitoring Dashboards & Screenshots

This project includes two interactive monitoring interfaces:

1. **Web Control Center (`main.py` / Vercel)**
   - Dark-matte & sunset-orange UI featuring KPI summary cards, category Revenue vs. Profit chart, stage status cards, cleaned staging preview table, and **drag-and-drop CSV upload** with sample template download.
2. **Streamlit Monitoring Hub (`src/dashboard.py`)**
   - One-click ETL pipeline trigger button.
   - Stage latency bar charts, quarantine root-cause pie chart, rejected record inspector, category/region analytics preview, and live log tailing.

> *Tip for your GitHub portfolio: Run the Streamlit dashboard (`streamlit run src/dashboard.py`) and Power BI Desktop locally, save screenshots under a `docs/screenshots/` folder, and embed them here.*

---

## Testing Instructions

Run the automated `pytest` suite covering extraction, transformation, deduplication, metric math, schema validation, and domain rules:

```powershell
python -m pytest tests/ -v
```

Current test suite coverage (`tests/`):
- `tests/test_extract.py` — single CSV extraction, missing file exception handling, multi-file directory batching
- `tests/test_transform.py` — `snake_case` header standardization, duplicate rejection, gross/discount/net revenue and profit calculations
- `tests/test_validate.py` — schema completeness pass/fail checks, negative quantity/price and invalid date detection

---

## Future Enhancements

- [ ] Persist uploaded CSV batches from the Web Control Center (`main.py`) directly to cloud object storage (e.g., AWS S3 or Azure Blob) and trigger asynchronous worker runs.
- [ ] Add `tests/test_load.py` with an in-memory SQLite or mocked SQLAlchemy engine for automated CI database-loading verification.
- [ ] Integrate **dbt** or **Great Expectations** for declarative data contracts and lineage tracking.
- [ ] Add GitHub Actions CI workflow to automatically run `pytest` on every pull request.
