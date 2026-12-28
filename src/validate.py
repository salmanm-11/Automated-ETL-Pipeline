"""
Data Validation and Quality Assurance Module for Retail Sales ETL Pipeline.

Features:
- Validates missing values across required and critical columns.
- Detects exact and business-key duplicates.
- Validates data types, schema completeness, and date formats.
- Performs domain checks (non-negative quantity, non-negative unit price).
- Generates structured, exportable Data Quality Audit reports (JSON & CSV).
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple
import pandas as pd

from config.config import REPORTS_DIR, REQUIRED_COLUMNS
from src.logger import setup_logger
from src.transform import parse_order_dates

logger = setup_logger("retail_etl.validate")


class DataValidator:
    """Automates data quality verification and compliance reporting."""

    def __init__(self, required_columns: List[str] = None):
        self.required_columns = required_columns or REQUIRED_COLUMNS
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    def validate_schema(self, df: pd.DataFrame) -> Tuple[bool, List[str]]:
        """Verifies all mandatory columns are present in the DataFrame."""
        clean_cols = [
            str(col).strip().lower().replace(" ", "_").replace("-", "_")
            for col in df.columns
        ]
        missing = [col for col in self.required_columns if col not in clean_cols]
        if missing:
            logger.warning(f"Schema check failed. Missing columns: {missing}")
            return False, missing
        return True, []

    def check_missing_values(self, df: pd.DataFrame) -> Dict[str, int]:
        """Calculates null and whitespace-only missing counts per column."""
        null_counts = {}
        for col in df.columns:
            # Count standard NaNs + empty strings if string series
            count = int(df[col].isna().sum())
            if pd.api.types.is_string_dtype(df[col]):
                count += int((df[col].astype(str).str.strip() == "").sum())
            null_counts[col] = count
        return null_counts

    def check_duplicates(self, df: pd.DataFrame) -> Dict[str, int]:
        """Checks total duplicate rows and natural key duplicates."""
        exact_dups = int(df.duplicated().sum())
        key_dups = 0
        if {"order_id", "product_id"}.issubset(set(df.columns)):
            key_dups = int(df.duplicated(subset=["order_id", "product_id"]).sum())
        return {
            "exact_duplicate_rows": exact_dups,
            "business_key_duplicates": key_dups
        }

    def check_domain_rules(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Validates business domain constraints (price, quantity, date)."""
        issues = {}
        
        # Quantity checks
        if "quantity" in df.columns:
            qty_numeric = pd.to_numeric(df["quantity"], errors="coerce")
            non_positive_qty = int(((qty_numeric <= 0) | qty_numeric.isna()).sum())
            issues["non_positive_quantity_count"] = non_positive_qty

        # Unit price checks
        if "unit_price" in df.columns:
            price_numeric = pd.to_numeric(df["unit_price"], errors="coerce")
            non_positive_price = int(((price_numeric <= 0) | price_numeric.isna()).sum())
            issues["non_positive_unit_price_count"] = non_positive_price

        # Date format validity
        if "order_date" in df.columns:
            parsed_dates = parse_order_dates(df["order_date"])
            invalid_dates = int(parsed_dates.isna().sum())
            issues["invalid_date_format_count"] = invalid_dates

        return issues

    def run_quality_audit(
        self,
        raw_df: pd.DataFrame,
        cleaned_df: pd.DataFrame,
        rejected_df: pd.DataFrame
    ) -> Dict[str, Any]:
        """
        Executes full validation suite and generates a structured audit report.
        """
        logger.info("Running automated Data Quality Audit...")

        timestamp = datetime.now().isoformat()
        total_raw = len(raw_df)
        total_valid = len(cleaned_df)
        total_invalid = len(rejected_df)

        schema_valid, missing_cols = self.validate_schema(raw_df)
        raw_missing_values = self.check_missing_values(raw_df)
        clean_missing_values = self.check_missing_values(cleaned_df) if not cleaned_df.empty else {}
        duplicate_stats = self.check_duplicates(raw_df)
        domain_issues = self.check_domain_rules(raw_df)

        pass_rate = round((total_valid / total_raw * 100), 2) if total_raw > 0 else 0.0
        status = "PASSED" if (schema_valid and total_valid > 0 and pass_rate >= 50.0) else "FAILED"

        report = {
            "audit_timestamp": timestamp,
            "overall_status": status,
            "summary": {
                "total_records_processed": total_raw,
                "valid_records_retained": total_valid,
                "invalid_records_rejected": total_invalid,
                "data_pass_rate_pct": pass_rate,
            },
            "schema_check": {
                "schema_compliant": schema_valid,
                "missing_required_columns": missing_cols,
            },
            "duplicates": duplicate_stats,
            "domain_rule_violations": domain_issues,
            "missing_values_raw": raw_missing_values,
            "missing_values_cleaned": clean_missing_values,
        }

        # Persist report as JSON and summary CSV
        today_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_path = REPORTS_DIR / f"data_quality_report_{today_str}.json"
        summary_csv_path = REPORTS_DIR / "latest_quality_summary.csv"

        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=4)

        summary_row = pd.DataFrame([{
            "timestamp": timestamp,
            "status": status,
            "total_processed": total_raw,
            "valid_records": total_valid,
            "rejected_records": total_invalid,
            "pass_rate_pct": pass_rate,
            "duplicate_rows": duplicate_stats["exact_duplicate_rows"],
            "business_key_dups": duplicate_stats["business_key_duplicates"]
        }])
        summary_row.to_csv(summary_csv_path, index=False, encoding="utf-8")

        logger.info(
            f"Quality audit finished with status '{status}'. Pass Rate: {pass_rate}%. Report saved: {json_path.name}"
        )
        return report


if __name__ == "__main__":
    from src.extract import DataExtractor
    from src.transform import DataTransformer

    ext = DataExtractor()
    raw = ext.extract_from_directory()
    transformer = DataTransformer()
    clean, rejected = transformer.transform(raw)

    validator = DataValidator()
    audit_report = validator.run_quality_audit(raw, clean, rejected)
    print("\n[Data Quality Audit Summary]")
    print(json.dumps(audit_report["summary"], indent=2))
