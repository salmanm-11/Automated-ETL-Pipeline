"""
Data Extraction Module for Retail Sales ETL Pipeline.

Features:
- Extracts sales records from one or multiple CSV files.
- Tracks source file origin for auditability.
- Read-only ingestion: never modifies raw source files.
- Extensible architecture with built-in API extraction template.
- Comprehensive exception handling and execution logging.
"""

from pathlib import Path
from typing import List, Optional, Union
import pandas as pd

from config.config import DATA_RAW_DIR
from src.logger import setup_logger

logger = setup_logger("retail_etl.extract")


class DataExtractor:
    """Handles extracting raw retail sales datasets from CSV files or external APIs."""

    def __init__(self, raw_dir: Optional[Union[str, Path]] = None):
        self.raw_dir = Path(raw_dir) if raw_dir else DATA_RAW_DIR

    def extract_from_csv(self, file_path: Union[str, Path]) -> pd.DataFrame:
        """
        Extracts sales data from a single CSV file.

        Args:
            file_path: Relative or absolute path to the CSV file.

        Returns:
            pd.DataFrame: Extracted dataset with source file metadata.
        """
        path = Path(file_path)
        logger.info(f"Extracting data from single CSV: {path.name}")

        if not path.exists():
            error_msg = f"Extraction target file not found: {path.resolve()}"
            logger.error(error_msg)
            raise FileNotFoundError(error_msg)

        try:
            # Read CSV safely with UTF-8 encoding
            df = pd.read_csv(path, encoding="utf-8")
            df["source_file"] = path.name
            logger.info(f"Successfully extracted {len(df)} rows from {path.name}")
            return df
        except Exception as e:
            logger.error(f"Failed to read CSV '{path.name}': {e}", exc_info=True)
            raise

    def extract_from_directory(self, pattern: str = "*.csv") -> pd.DataFrame:
        """
        Extracts and combines sales data from multiple CSV files in raw_dir.

        Args:
            pattern: Glob pattern to filter target files.

        Returns:
            pd.DataFrame: Consolidated raw DataFrame.
        """
        logger.info(f"Searching for raw CSV files matching '{pattern}' in {self.raw_dir.resolve()}")
        if not self.raw_dir.exists():
            self.raw_dir.mkdir(parents=True, exist_ok=True)
            logger.warning(f"Raw directory created as it did not exist: {self.raw_dir}")
            return pd.DataFrame()

        csv_files = sorted(list(self.raw_dir.glob(pattern)))
        if not csv_files:
            logger.warning(f"No CSV files found in {self.raw_dir} with pattern '{pattern}'.")
            return pd.DataFrame()

        dataframes: List[pd.DataFrame] = []
        for file in csv_files:
            try:
                df = self.extract_from_csv(file)
                dataframes.append(df)
            except Exception as e:
                logger.error(f"Skipping corrupt or unreadable file '{file.name}': {e}")

        if not dataframes:
            logger.warning("No valid dataframes were extracted from raw directory.")
            return pd.DataFrame()

        combined_df = pd.concat(dataframes, ignore_index=True)
        logger.info(f"Total extracted across {len(dataframes)} files: {len(combined_df)} records.")
        return combined_df

    def extract_from_api(self, endpoint_url: str, params: Optional[dict] = None) -> pd.DataFrame:
        """
        Optional future extension for extracting sales data from a REST API.
        
        Args:
            endpoint_url: The REST API URL endpoint.
            params: Query parameters.
            
        Returns:
            pd.DataFrame: Extracted records.
        """
        logger.info(f"Initiating API extraction from: {endpoint_url}")
        try:
            import requests
            response = requests.get(endpoint_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            records = data.get("data", data) if isinstance(data, dict) else data
            df = pd.DataFrame(records)
            df["source_file"] = f"api:{endpoint_url}"
            logger.info(f"Successfully retrieved {len(df)} records from API.")
            return df
        except Exception as e:
            logger.error(f"API extraction error from {endpoint_url}: {e}")
            raise


if __name__ == "__main__":
    extractor = DataExtractor()
    raw_data = extractor.extract_from_directory()
    print(f"\n[Extraction Demo] Total records retrieved: {len(raw_data)}")
    print(raw_data.head(2))
