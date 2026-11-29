"""
Unit Tests for Data Validation Module (validate.py).
"""

import pandas as pd
from src.validate import DataValidator


def test_schema_validation_passes():
    """Verify schema check succeeds when all required columns are present."""
    required = ["order_id", "quantity", "unit_price"]
    df = pd.DataFrame(columns=["Order_ID", "Quantity", "Unit_Price"])
    validator = DataValidator(required_columns=required)
    valid, missing = validator.validate_schema(df)
    assert valid is True
    assert len(missing) == 0


def test_schema_validation_fails_on_missing():
    """Verify schema check fails when a required column is omitted."""
    required = ["order_id", "quantity", "non_existent_column"]
    df = pd.DataFrame(columns=["order_id", "quantity"])
    validator = DataValidator(required_columns=required)
    valid, missing = validator.validate_schema(df)
    assert valid is False
    assert "non_existent_column" in missing


def test_domain_rule_detection():
    """Check detection of invalid negative quantity and non-positive prices."""
    df = pd.DataFrame({
        "quantity": [5, -2, 0],
        "unit_price": [10.0, -5.0, 20.0],
        "order_date": ["2024-01-01", "INVALID_DATE", "2024-03-01"]
    })
    validator = DataValidator()
    issues = validator.check_domain_rules(df)

    assert issues["non_positive_quantity_count"] == 2  # -2 and 0
    assert issues["non_positive_unit_price_count"] == 1  # -5.0
    assert issues["invalid_date_format_count"] == 1  # INVALID_DATE
