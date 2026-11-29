"""
Pipeline Orchestration Engine for Retail Sales ETL Pipeline.

Coordinates the complete data lifecycle:
1. Extraction: Ingests raw sales CSV files from data/raw/.
2. Transformation: Deduplicates, standardizes schemas, fixes dates, and computes metrics.
3. Validation: Conducts data quality checks and saves an audit report.
4. Loading: Ingests dimensions and facts into MySQL (with graceful offline fallback).
5. Audit Tracking: Records execution status, duration, and metrics in logs and reports.
"""

import time
from datetime import datetime
from typing import Any, Dict, Optional
import pandas as pd

from config.config import REPORTS_DIR
from src.extract import DataExtractor
from src.logger import setup_logger
from src.transform import DataTransformer
from src.validate import DataValidator
from src.load import DataLoader

logger = setup_logger("retail_etl.pipeline")


class RetailETLPipeline:
    """Master pipeline orchestrator executing Extract, Transform, Validate, and Load phases."""

    def __init__(self):
        self.extractor = DataExtractor()
        self.transformer = DataTransformer()
        self.validator = DataValidator()
        self.loader = DataLoader()

    def run(self, load_to_db: bool = True) -> Dict[str, Any]:
        """
        Runs the full retail ETL pipeline workflow.

        Args:
            load_to_db: If True, attempts loading transformed data into MySQL.

        Returns:
            Dict[str, Any]: Execution manifest containing status and performance metrics.
        """
        start_time = time.time()
        start_timestamp = datetime.now().isoformat()
        logger.info("=====================================================")
        logger.info("🚀 STARTING AUTOMATED RETAIL SALES ETL PIPELINE")
        logger.info("=====================================================")

        manifest: Dict[str, Any] = {
            "execution_id": f"RUN_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "start_time": start_timestamp,
            "status": "RUNNING",
            "stages": {}
        }

        try:
            # ----------------------------------------------------
            # STAGE 1: DATA EXTRACTION
            # ----------------------------------------------------
            logger.info(">>> STAGE 1: EXTRACTION")
            t0 = time.time()
            raw_df = self.extractor.extract_from_directory()
            manifest["stages"]["extraction"] = {
                "status": "SUCCESS",
                "records_extracted": len(raw_df),
                "duration_seconds": round(time.time() - t0, 3)
            }

            if raw_df.empty:
                logger.warning("Pipeline terminating: No records found during extraction.")
                manifest["status"] = "COMPLETED_EMPTY"
                return manifest

            # ----------------------------------------------------
            # STAGE 2: DATA TRANSFORMATION
            # ----------------------------------------------------
            logger.info(">>> STAGE 2: TRANSFORMATION")
            t0 = time.time()
            clean_df, rejected_df = self.transformer.transform(raw_df)
            manifest["stages"]["transformation"] = {
                "status": "SUCCESS",
                "clean_records": len(clean_df),
                "rejected_records": len(rejected_df),
                "duration_seconds": round(time.time() - t0, 3)
            }

            # ----------------------------------------------------
            # STAGE 3: DATA VALIDATION & QUALITY AUDIT
            # ----------------------------------------------------
            logger.info(">>> STAGE 3: VALIDATION & QUALITY AUDIT")
            t0 = time.time()
            audit_report = self.validator.run_quality_audit(raw_df, clean_df, rejected_df)
            manifest["stages"]["validation"] = {
                "status": audit_report.get("overall_status", "UNKNOWN"),
                "pass_rate_pct": audit_report["summary"]["data_pass_rate_pct"],
                "duration_seconds": round(time.time() - t0, 3)
            }

            # ----------------------------------------------------
            # STAGE 4: DATABASE LOADING (MYSQL)
            # ----------------------------------------------------
            logger.info(">>> STAGE 4: DATABASE LOADING")
            t0 = time.time()
            if load_to_db:
                if self.loader.test_connection():
                    load_results = self.loader.load(clean_df)
                    manifest["stages"]["load"] = {
                        "status": "SUCCESS",
                        "records_loaded": load_results.get("facts_loaded", 0),
                        "duration_seconds": round(time.time() - t0, 3)
                    }
                else:
                    logger.warning(
                        "MySQL database is unreachable or credentials are not configured in .env. "
                        "Transformed datasets remain safely persisted in data/processed/ for Power BI or offline ingestion."
                    )
                    manifest["stages"]["load"] = {
                        "status": "SKIPPED_DB_OFFLINE",
                        "note": "Clean CSV stored in data/processed/cleaned_retail_sales.csv",
                        "duration_seconds": round(time.time() - t0, 3)
                    }
            else:
                manifest["stages"]["load"] = {"status": "SKIPPED_BY_CONFIG"}

            # Overall Status
            manifest["status"] = "SUCCESS"
            manifest["end_time"] = datetime.now().isoformat()
            manifest["total_duration_seconds"] = round(time.time() - start_time, 3)

            logger.info("=====================================================")
            logger.info(f"✅ PIPELINE EXECUTED SUCCESSFULLY in {manifest['total_duration_seconds']}s")
            logger.info(f"Summary: Clean={len(clean_df)}, Rejected={len(rejected_df)}")
            logger.info("=====================================================")

        except Exception as e:
            manifest["status"] = "FAILED"
            manifest["error"] = str(e)
            manifest["end_time"] = datetime.now().isoformat()
            manifest["total_duration_seconds"] = round(time.time() - start_time, 3)
            logger.error(f"❌ PIPELINE EXECUTION FAILED: {e}", exc_info=True)
            raise

        finally:
            # Persist execution run manifest for auditing and dashboard
            manifest_path = REPORTS_DIR / "latest_pipeline_run.json"
            import json
            with open(manifest_path, "w", encoding="utf-8") as f:
                json.dump(manifest, f, indent=4)

        return manifest


if __name__ == "__main__":
    pipeline = RetailETLPipeline()
    result = pipeline.run(load_to_db=True)
    print("\n[Pipeline Run Result]")
    import json
    print(json.dumps(result, indent=2))
