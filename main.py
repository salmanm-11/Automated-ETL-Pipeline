"""
Main Entry Point & Web/Serverless Interface for the Automated Retail Sales ETL Pipeline.
Provides:
1. CLI execution when invoked as `python main.py`
2. Serverless WSGI/ASGI/HTTP web entrypoint (`app`, `application`, `handler`) for cloud
   hosting platforms like Vercel, AWS Lambda, Render, or Railway.
"""

import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler
from src.pipeline import RetailETLPipeline


# ---------------------------------------------------------------------------
# CLI Pipeline Execution
# ---------------------------------------------------------------------------
def run_cli():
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


# ---------------------------------------------------------------------------
# Vercel / Cloud Serverless Entrypoint (WSGI / HTTP Handler)
# Fixes error: [PYTHON_ENTRYPOINT_NOT_FOUND]
# ---------------------------------------------------------------------------
def application(environ, start_response):
    """
    Standard WSGI callable exported as 'app' and 'application'.
    Serves a status and health check endpoint on web platforms like Vercel.
    """
    status = "200 OK"
    headers = [("Content-type", "application/json; charset=utf-8")]
    start_response(status, headers)

    response_payload = {
        "project": "Automated Retail Sales ETL Pipeline & Analytics System",
        "status": "online",
        "description": "Production ETL pipeline ingesting, cleaning, validating, and loading retail sales data into MySQL.",
        "endpoints": {
            "health": "/",
            "documentation": "https://github.com/salmanm-11/Automated-ETL-Pipeline#readme"
        }
    }
    return [json.dumps(response_payload, indent=2).encode("utf-8")]


# Alias WSGI callables for Vercel / Render / Gunicorn / uWSGI
app = application


class handler(BaseHTTPRequestHandler):
    """Vercel BaseHTTPRequestHandler fallback."""
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "application/json")
        self.end_headers()
        payload = {
            "project": "Automated Retail Sales ETL Pipeline & Analytics System",
            "status": "online",
            "message": "Retail Sales ETL Engine active."
        }
        self.wfile.write(json.dumps(payload).encode("utf-8"))


if __name__ == "__main__":
    run_cli()
