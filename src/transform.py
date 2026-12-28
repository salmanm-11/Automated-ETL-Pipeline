"""
Data Transformation Module for Retail Sales ETL Pipeline.

Features:
- Standardizes inconsistent column headers (snake_case, trimmed).
- Deduplicates records based on business keys.
- Normalizes inconsistent date strings into ISO-8601 YYYY-MM-DD.
- Enforces proper numeric types (integers, floats) with coerce fallbacks.
- Calculates core analytics and business metrics:
    - Gross Revenue = Quantity * Unit_Price
    - Discount Amount = Gross Revenue * (Discount / 100 or raw rate)
    - Net Revenue = Gross Revenue - Discount Amount
    - Total Order Amount = Net Revenue + Shipping Cost
    - Estimated Profit Margin & Profit Calculation
- Flags and partitions invalid records for rejection.
"""

from pathlib import Path
from typing import Tuple
import numpy as np
import pandas as pd

from config.config import DATA_PROCESSED_DIR, DATA_REJECTED_DIR
from src.logger import setup_logger

logger = setup_logger("retail_etl.transform")

# Date formats used in the source files. Each value is matched exactly, so
# 07/10/2024 is read as 10 July and 05-02-2024 is read as 5 February.
DATE_FORMATS = ("%Y-%m-%d", "%m/%d/%Y", "%d-%m-%Y")


def parse_order_dates(values: pd.Series) -> pd.Series:
    """Parses dates in any of DATE_FORMATS. Values that match none become NaT."""
    text = values.astype("string").str.strip()
    parsed = pd.Series(pd.NaT, index=values.index, dtype="datetime64[ns]")
    for date_format in DATE_FORMATS:
        parsed = parsed.fillna(pd.to_datetime(text, format=date_format, errors="coerce"))
    return parsed


class DataTransformer:
    """Transforms raw retail sales data into clean, analytics-ready datasets."""

    def __init__(self):
        DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        DATA_REJECTED_DIR.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
        """Standardizes column names to lowercase snake_case without extra spaces."""
        df = df.copy()
        df.columns = (
            df.columns.astype(str)
            .str.strip()
            .str.lower()
            .str.replace(" ", "_")
            .str.replace("-", "_")
        )
        return df

    def transform(self, raw_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Executes end-to-end data transformation and cleans invalid records.

        Args:
            raw_df: Raw extracted DataFrame.

        Returns:
            Tuple[pd.DataFrame, pd.DataFrame]: (Cleaned DataFrame, Rejected DataFrame)
        """
        if raw_df.empty:
            logger.warning("Empty DataFrame passed to transform pipeline.")
            return pd.DataFrame(), pd.DataFrame()

        logger.info(f"Starting transformation pipeline on {len(raw_df)} input records.")
        df = self.standardize_column_names(raw_df)

        rejection_reasons = []

        # 1. Deduplication
        initial_count = len(df)
        df["is_duplicate"] = df.duplicated(
            subset=["order_id", "product_id", "customer_id"], keep="first"
        )
        duplicate_count = df["is_duplicate"].sum()
        logger.info(f"Detected {duplicate_count} duplicate records across natural business keys.")

        # 2. Date Formatting and Validation
        # Parses each supported format: YYYY-MM-DD, MM/DD/YYYY and DD-MM-YYYY
        df["order_date_parsed"] = parse_order_dates(df["order_date"])
        df["invalid_date"] = df["order_date_parsed"].isna()

        # 3. Numeric conversions & validation
        df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
        df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
        df["discount"] = pd.to_numeric(df["discount"], errors="coerce").fillna(0.0)
        df["shipping_cost"] = pd.to_numeric(df["shipping_cost"], errors="coerce").fillna(0.0)

        # Rejection Conditions:
        # - Duplicate rows
        # - Invalid or unparseable order_date
        # - Non-positive quantity (quantity <= 0 or NaN)
        # - Non-positive unit_price (unit_price <= 0 or NaN)
        # - Blank or missing customer_id or product_id
        is_rejected = (
            df["is_duplicate"]
            | df["invalid_date"]
            | (df["quantity"].isna())
            | (df["quantity"] <= 0)
            | (df["unit_price"].isna())
            | (df["unit_price"] <= 0)
            | (df["customer_id"].isna())
            | (df["customer_id"].astype(str).str.strip() == "")
            | (df["product_id"].isna())
            | (df["product_id"].astype(str).str.strip() == "")
        )

        # Capture specific rejection reasons for the rejected records log
        def get_rejection_reason(row):
            reasons = []
            if row["is_duplicate"]:
                reasons.append("Duplicate business key (order_id, product_id, customer_id)")
            if row["invalid_date"]:
                reasons.append(f"Invalid date value '{row.get('order_date')}'")
            if pd.isna(row["quantity"]) or row["quantity"] <= 0:
                reasons.append(f"Invalid quantity '{row.get('quantity')}'")
            if pd.isna(row["unit_price"]) or row["unit_price"] <= 0:
                reasons.append(f"Invalid unit price '{row.get('unit_price')}'")
            if pd.isna(row["customer_id"]) or str(row["customer_id"]).strip() == "":
                reasons.append("Missing customer_id")
            if pd.isna(row["product_id"]) or str(row["product_id"]).strip() == "":
                reasons.append("Missing product_id")
            return "; ".join(reasons) if reasons else "Unknown"

        rejected_df = df[is_rejected].copy()
        rejected_df["rejection_reason"] = rejected_df.apply(get_rejection_reason, axis=1)

        # Cleaned dataset
        clean_df = df[~is_rejected].copy()

        # Finalize clean fields
        clean_df["order_date"] = clean_df["order_date_parsed"].dt.strftime("%Y-%m-%d")
        clean_df["quantity"] = clean_df["quantity"].astype(int)
        clean_df["unit_price"] = clean_df["unit_price"].astype(float).round(2)
        clean_df["discount"] = clean_df["discount"].astype(float).round(2)
        clean_df["shipping_cost"] = clean_df["shipping_cost"].astype(float).round(2)

        # 4. Fill optional text missing values with safe standards if column exists
        text_fill_defaults = {
            "customer_name": "Unknown Customer",
            "customer_segment": "Standard",
            "payment_method": "Not Specified",
            "city": "Unknown",
            "state": "Unknown",
            "region": "Unknown",
            "product_name": "Unknown Product",
            "category": "General",
            "sub_category": "General"
        }
        for col, default_val in text_fill_defaults.items():
            if col in clean_df.columns:
                clean_df[col] = clean_df[col].fillna(default_val).astype(str).str.strip()
            else:
                clean_df[col] = default_val

        # 5. Business Metric Calculations
        # Gross Revenue
        clean_df["gross_revenue"] = (clean_df["quantity"] * clean_df["unit_price"]).round(2)

        # Handle discount (if specified as percentage > 1 vs decimal <= 1.0)
        # e.g., 0.15 = 15% discount, 15 = 15% discount
        discount_rate = np.where(clean_df["discount"] > 1.0, clean_df["discount"] / 100.0, clean_df["discount"])
        clean_df["discount_amount"] = (clean_df["gross_revenue"] * discount_rate).round(2)
        clean_df["net_revenue"] = (clean_df["gross_revenue"] - clean_df["discount_amount"]).round(2)
        clean_df["total_amount"] = (clean_df["net_revenue"] + clean_df["shipping_cost"]).round(2)

        # Estimated Cost of Goods Sold (approx 68% of unit price based on industry baseline)
        estimated_unit_cost = (clean_df["unit_price"] * 0.68).round(2)
        clean_df["cogs"] = (clean_df["quantity"] * estimated_unit_cost).round(2)
        clean_df["profit"] = (clean_df["net_revenue"] - clean_df["cogs"]).round(2)
        clean_df["profit_margin_pct"] = np.where(
            clean_df["net_revenue"] > 0,
            ((clean_df["profit"] / clean_df["net_revenue"]) * 100).round(2),
            0.0
        )

        # Drop temporary audit columns from cleaned dataset
        clean_df = clean_df.drop(columns=["is_duplicate", "order_date_parsed", "invalid_date"])

        logger.info(
            f"Transformation complete. Input: {initial_count} | Cleaned: {len(clean_df)} | Rejected: {len(rejected_df)}"
        )

        # Persist cleaned and rejected datasets
        clean_output_path = DATA_PROCESSED_DIR / "cleaned_retail_sales.csv"
        rejected_output_path = DATA_REJECTED_DIR / "rejected_records.csv"

        clean_df.to_csv(clean_output_path, index=False, encoding="utf-8")
        rejected_df.to_csv(rejected_output_path, index=False, encoding="utf-8")
        logger.info(f"Cleaned records saved to: {clean_output_path}")
        logger.info(f"Rejected records saved to: {rejected_output_path}")

        return clean_df, rejected_df


if __name__ == "__main__":
    from src.extract import DataExtractor
    ext = DataExtractor()
    raw = ext.extract_from_directory()
    transformer = DataTransformer()
    clean, rejected = transformer.transform(raw)
    print(f"\n[Transformation Demo] Clean records: {len(clean)}, Rejected records: {len(rejected)}")
    print(clean[["order_id", "order_date", "gross_revenue", "net_revenue", "profit"]].head(3))
