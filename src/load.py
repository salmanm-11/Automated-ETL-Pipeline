"""
Database Loader Module for Retail Sales ETL Pipeline.

Features:
- Establishes resilient connections via SQLAlchemy and PyMySQL.
- Auto-initializes schema, tables, views, and indexes if they do not exist.
- Implements Star Schema loading:
    1. Populates/upserts Dimension tables (dim_customers, dim_products, dim_geography).
    2. Loads Fact table (fact_sales) with idempotent upsert/duplicate prevention.
- Safe chunking / batching for scalable enterprise data ingestion.
- Granular transaction management and fallback error handling.
"""

from typing import Dict, Optional, Any
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError

from config.config import (
    DB_HOST,
    DB_NAME,
    DB_PASSWORD,
    DB_PORT,
    DB_USER,
    DATABASE_URL,
    BATCH_SIZE
)
from src.logger import setup_logger

logger = setup_logger("retail_etl.load")


class DataLoader:
    """Manages relational database connection and idempotent data loading into MySQL."""

    def __init__(self, db_url: Optional[str] = None):
        self.db_url = db_url or DATABASE_URL
        self._engine: Optional[Engine] = None

    def get_engine(self) -> Engine:
        """Returns or creates an active SQLAlchemy Engine with connection pooling."""
        if self._engine is None:
            try:
                # Connection pool configuration for production stability
                self._engine = create_engine(
                    self.db_url,
                    pool_pre_ping=True,
                    pool_recycle=3600,
                    pool_size=5,
                    max_overflow=10
                )
                logger.info(f"Database engine created for host '{DB_HOST}:{DB_PORT}', database '{DB_NAME}'.")
            except Exception as e:
                logger.error(f"Failed to create database engine: {e}")
                raise
        return self._engine

    def test_connection(self) -> bool:
        """Tests whether connection to MySQL is active and responsive."""
        try:
            engine = self.get_engine()
            with engine.connect() as conn:
                result = conn.execute(text("SELECT 1")).scalar()
                if result == 1:
                    logger.info("Database connection test succeeded (SELECT 1).")
                    return True
        except Exception as e:
            logger.warning(f"Database connection test failed: {e}")
            return False
        return False

    def init_database(self, schema_file: Optional[str] = None):
        """Initializes database schema, dimensions, facts, and views."""
        engine = self.get_engine()
        schema_path = schema_file or "database/schema.sql"
        logger.info(f"Initializing database schema from {schema_path}...")

        try:
            with open(schema_path, "r", encoding="utf-8") as f:
                sql_script = f.read()

            # Split into individual statements separated by semicolon
            statements = [stmt.strip() for stmt in sql_script.split(";") if stmt.strip()]

            with engine.connect() as conn:
                for statement in statements:
                    conn.execute(text(statement))
                conn.commit()
            logger.info("Database schema and analytical views initialized successfully.")
        except Exception as e:
            logger.error(f"Error initializing schema: {e}", exc_info=True)
            raise

    def load_dimensions(self, df: pd.DataFrame) -> Dict[str, int]:
        """Loads and upserts Customers and Products into dimension tables."""
        engine = self.get_engine()
        counts = {"customers": 0, "products": 0}

        # 1. Upsert Customers
        customer_df = df[["customer_id", "customer_name", "customer_segment"]].drop_duplicates()
        with engine.begin() as conn:
            for _, row in customer_df.iterrows():
                query = text("""
                    INSERT INTO dim_customers (customer_id, customer_name, customer_segment)
                    VALUES (:cid, :cname, :cseg)
                    ON DUPLICATE KEY UPDATE 
                        customer_name = VALUES(customer_name),
                        customer_segment = VALUES(customer_segment);
                """)
                conn.execute(query, {
                    "cid": str(row["customer_id"]).strip(),
                    "cname": str(row["customer_name"]).strip(),
                    "cseg": str(row["customer_segment"]).strip(),
                })
                counts["customers"] += 1

        # 2. Upsert Products
        product_df = df[["product_id", "product_name", "category", "sub_category"]].drop_duplicates()
        with engine.begin() as conn:
            for _, row in product_df.iterrows():
                query = text("""
                    INSERT INTO dim_products (product_id, product_name, category, sub_category)
                    VALUES (:pid, :pname, :pcat, :psubcat)
                    ON DUPLICATE KEY UPDATE 
                        product_name = VALUES(product_name),
                        category = VALUES(category),
                        sub_category = VALUES(sub_category);
                """)
                conn.execute(query, {
                    "pid": str(row["product_id"]).strip(),
                    "pname": str(row["product_name"]).strip(),
                    "pcat": str(row["category"]).strip(),
                    "psubcat": str(row["sub_category"]).strip(),
                })
                counts["products"] += 1

        logger.info(f"Dimensions loaded: {counts['customers']} customers, {counts['products']} products.")
        return counts

    def load_facts(self, df: pd.DataFrame, batch_size: int = BATCH_SIZE) -> int:
        """
        Loads sales transactions into fact_sales table with duplicate prevention.
        Uses INSERT IGNORE / ON DUPLICATE KEY to ensure idempotence.
        """
        engine = self.get_engine()
        inserted_count = 0

        insert_sql = text("""
            INSERT INTO fact_sales (
                order_id, order_date, customer_id, product_id,
                region, city, state, quantity, unit_price,
                discount, shipping_cost, gross_revenue, discount_amount,
                net_revenue, cogs, profit, profit_margin_pct,
                total_amount, payment_method, source_file
            ) VALUES (
                :order_id, :order_date, :customer_id, :product_id,
                :region, :city, :state, :quantity, :unit_price,
                :discount, :shipping_cost, :gross_revenue, :discount_amount,
                :net_revenue, :cogs, :profit, :profit_margin_pct,
                :total_amount, :payment_method, :source_file
            )
            ON DUPLICATE KEY UPDATE
                quantity = VALUES(quantity),
                unit_price = VALUES(unit_price),
                discount = VALUES(discount),
                shipping_cost = VALUES(shipping_cost),
                gross_revenue = VALUES(gross_revenue),
                discount_amount = VALUES(discount_amount),
                net_revenue = VALUES(net_revenue),
                cogs = VALUES(cogs),
                profit = VALUES(profit),
                profit_margin_pct = VALUES(profit_margin_pct),
                total_amount = VALUES(total_amount),
                payment_method = VALUES(payment_method);
        """)

        records = df.to_dict(orient="records")
        total_records = len(records)
        logger.info(f"Loading {total_records} fact records in chunks of {batch_size}...")

        with engine.begin() as conn:
            for i in range(0, total_records, batch_size):
                batch = records[i:i + batch_size]
                # Format parameters safely
                params = []
                for r in batch:
                    params.append({
                        "order_id": str(r.get("order_id")),
                        "order_date": str(r.get("order_date")),
                        "customer_id": str(r.get("customer_id")),
                        "product_id": str(r.get("product_id")),
                        "region": str(r.get("region", "Unknown")),
                        "city": str(r.get("city", "Unknown")),
                        "state": str(r.get("state", "Unknown")),
                        "quantity": int(r.get("quantity", 0)),
                        "unit_price": float(r.get("unit_price", 0.0)),
                        "discount": float(r.get("discount", 0.0)),
                        "shipping_cost": float(r.get("shipping_cost", 0.0)),
                        "gross_revenue": float(r.get("gross_revenue", 0.0)),
                        "discount_amount": float(r.get("discount_amount", 0.0)),
                        "net_revenue": float(r.get("net_revenue", 0.0)),
                        "cogs": float(r.get("cogs", 0.0)),
                        "profit": float(r.get("profit", 0.0)),
                        "profit_margin_pct": float(r.get("profit_margin_pct", 0.0)),
                        "total_amount": float(r.get("total_amount", 0.0)),
                        "payment_method": str(r.get("payment_method", "Not Specified")),
                        "source_file": str(r.get("source_file", "unknown_source")),
                    })
                conn.execute(insert_sql, params)
                inserted_count += len(batch)
                logger.debug(f"Loaded batch {i // batch_size + 1}: {len(batch)} records.")

        logger.info(f"Successfully loaded {inserted_count} fact records into fact_sales.")
        return inserted_count

    def load(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Orchestrates end-to-end database loading process."""
        if df.empty:
            logger.warning("No records to load.")
            return {"status": "SKIPPED", "records_loaded": 0}

        try:
            self.init_database()
            dim_stats = self.load_dimensions(df)
            facts_loaded = self.load_facts(df)
            return {
                "status": "SUCCESS",
                "dimensions": dim_stats,
                "facts_loaded": facts_loaded
            }
        except Exception as e:
            logger.error(f"ETL Load phase encountered an error: {e}", exc_info=True)
            raise


if __name__ == "__main__":
    loader = DataLoader()
    is_live = loader.test_connection()
    print(f"\n[Database Load Test] MySQL connection status: {'CONNECTED' if is_live else 'OFFLINE / UNREACHABLE'}")
