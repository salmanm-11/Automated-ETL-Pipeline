"""
Unit Tests for Data Transformation Module (transform.py).
"""

import pandas as pd
import pytest
from src.transform import DataTransformer


def test_standardize_column_names():
    """Verify headers are converted to clean snake_case."""
    raw_df = pd.DataFrame(columns=["Order ID", "Customer-Name", "  Unit_Price  "])
    transformer = DataTransformer()
    cleaned = transformer.standardize_column_names(raw_df)
    assert list(cleaned.columns) == ["order_id", "customer_name", "unit_price"]


def test_deduplication():
    """Verify exact & key duplicates are flagged and rejected."""
    raw_df = pd.DataFrame({
        "order_id": ["ORD-1", "ORD-1", "ORD-2"],
        "product_id": ["P1", "P1", "P2"],
        "customer_id": ["C1", "C1", "C2"],
        "order_date": ["2024-01-01", "2024-01-01", "2024-01-02"],
        "quantity": [2, 2, 1],
        "unit_price": [10.0, 10.0, 20.0],
        "discount": [0.0, 0.0, 0.0],
        "shipping_cost": [5.0, 5.0, 5.0]
    })
    transformer = DataTransformer()
    clean_df, rejected_df = transformer.transform(raw_df)

    assert len(clean_df) == 2
    assert len(rejected_df) == 1
    assert "Duplicate business key" in rejected_df["rejection_reason"].iloc[0]


def test_revenue_and_profit_calculations():
    """Test metric calculations: gross, discount, net revenue, and profit."""
    raw_df = pd.DataFrame({
        "order_id": ["ORD-100"],
        "product_id": ["P100"],
        "customer_id": ["C100"],
        "order_date": ["2024-05-10"],
        "quantity": [5],
        "unit_price": [100.0],
        "discount": [0.10],      # 10% discount
        "shipping_cost": [20.0]
    })
    transformer = DataTransformer()
    clean_df, _ = transformer.transform(raw_df)

    row = clean_df.iloc[0]
    assert row["gross_revenue"] == 500.00
    assert row["discount_amount"] == 50.00
    assert row["net_revenue"] == 450.00
    assert row["total_amount"] == 470.00
    assert row["profit"] > 0


def test_mixed_date_formats_in_one_file():
    """Every supported format is kept, read correctly, and only bad dates are rejected."""
    dates = ["2024-11-23", "07/10/2024", "05-02-2024", "15-12-2024", "INVALID_DATE"]
    count = len(dates)
    raw_df = pd.DataFrame({
        "order_id": [f"ORD-{i}" for i in range(count)],
        "product_id": ["P1"] * count,
        "customer_id": ["C1"] * count,
        "order_date": dates,
        "quantity": [1] * count,
        "unit_price": [10.0] * count,
        "discount": [0.0] * count,
        "shipping_cost": [0.0] * count
    })
    clean_df, rejected_df = DataTransformer().transform(raw_df)

    assert clean_df["order_date"].tolist() == ["2024-11-23", "2024-07-10", "2024-02-05", "2024-12-15"]
    assert rejected_df["order_date"].tolist() == ["INVALID_DATE"]
