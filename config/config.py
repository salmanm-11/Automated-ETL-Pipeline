"""
Configuration Manager for Retail Sales ETL Pipeline.
Loads settings from environment variables with sensible defaults.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Base Directory of Project
BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env if present
load_dotenv(BASE_DIR / ".env")

# Database Configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "retail_analytics")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

# SQLAlchemy Connection URL
DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# File Storage Paths
DATA_RAW_DIR = BASE_DIR / os.getenv("DATA_RAW_DIR", "data/raw")
DATA_PROCESSED_DIR = BASE_DIR / os.getenv("DATA_PROCESSED_DIR", "data/processed")
DATA_REJECTED_DIR = BASE_DIR / os.getenv("DATA_REJECTED_DIR", "data/rejected")
REPORTS_DIR = BASE_DIR / os.getenv("REPORTS_DIR", "reports")
LOGS_DIR = BASE_DIR / os.getenv("LOGS_DIR", "logs")

# Pipeline Parameters
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
BATCH_SIZE = int(os.getenv("BATCH_SIZE", "1000"))

# Expected Raw Data Schema & Required Columns
REQUIRED_COLUMNS = [
    "order_id",
    "order_date",
    "customer_id",
    "customer_name",
    "customer_segment",
    "product_id",
    "product_name",
    "category",
    "sub_category",
    "region",
    "city",
    "state",
    "quantity",
    "unit_price",
    "discount",
    "shipping_cost",
    "payment_method"
]
