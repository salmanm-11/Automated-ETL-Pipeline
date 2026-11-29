"""
Main Entry Point for the Automated Retail Sales ETL Pipeline.
Provides command-line arguments to run extraction, transformation, or full pipeline.
"""

import argparse
import json
import sys
from src.pipeline import RetailETLPipeline


def main():
    parser = argparse.ArgumentParser(
        description="Automated Retail Sales ETL Pipeline CLI",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument(
        "--skip-db",
        action="store_true",
        help="Skip MySQL database loading step and only generate cleaned files."
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Regenerate sample data before running the pipeline."
    )

    args = parser.parse_args()

    if args.demo:
        print("[CLI] Regenerating sample data...")
        from src.generate_sample_data import generate_dataset_batch
        from pathlib import Path
        raw_dir = Path("data/raw")
        generate_dataset_batch("batch_1", 250, raw_dir / "retail_sales_2024_part1.csv")
        generate_dataset_batch("batch_2", 250, raw_dir / "retail_sales_2024_part2.csv")

    pipeline = RetailETLPipeline()
    result = pipeline.run(load_to_db=not args.skip_db)

    print("\n" + "=" * 50)
    print("ETL PIPELINE RUN COMPLETED")
    print("=" * 50)
    print(f"Status: {result['status']}")
    print(f"Total Execution Time: {result['total_duration_seconds']}s")
    print(json.dumps(result["stages"], indent=2))

    if result["status"] == "SUCCESS":
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
