"""
Unit Tests for Data Extraction Module (extract.py).
"""

import pytest
import pandas as pd
from pathlib import Path
from src.extract import DataExtractor


def test_extract_from_csv(tmp_path):
    """Test reading a single valid CSV file with metadata tag."""
    test_csv = tmp_path / "sample_sales.csv"
    data = "Order_ID,Customer_ID,Quantity,Unit_Price\nORD-101,CUST-1,2,50.0\nORD-102,CUST-2,1,100.0\n"
    test_csv.write_text(data, encoding="utf-8")

    extractor = DataExtractor(raw_dir=tmp_path)
    df = extractor.extract_from_csv(test_csv)

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert "source_file" in df.columns
    assert df["source_file"].iloc[0] == "sample_sales.csv"


def test_extract_missing_file():
    """Test exception raising when extraction file does not exist."""
    extractor = DataExtractor()
    with pytest.raises(FileNotFoundError):
        extractor.extract_from_csv("non_existent_file.csv")


def test_extract_from_directory(tmp_path):
    """Test batch extraction across multiple CSV files."""
    (tmp_path / "batch1.csv").write_text("Order_ID,Total\n1,10\n2,20\n", encoding="utf-8")
    (tmp_path / "batch2.csv").write_text("Order_ID,Total\n3,30\n", encoding="utf-8")

    extractor = DataExtractor(raw_dir=tmp_path)
    combined_df = extractor.extract_from_directory("*.csv")

    assert len(combined_df) == 3
    assert set(combined_df["source_file"].unique()) == {"batch1.csv", "batch2.csv"}
