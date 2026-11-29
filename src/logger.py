"""
Centralized logging configuration for Retail Sales ETL Pipeline.
Provides dual logging:
- Console output (clean, formatted for development and debugging)
- Timestamped log files in logs/ directory (audit trail for production)
"""

import logging
import sys
from datetime import datetime
from pathlib import Path
from config.config import LOGS_DIR, LOG_LEVEL

def setup_logger(name: str = "retail_etl") -> logging.Logger:
    """Configures and returns a thread-safe logger instance."""
    logger = logging.getLogger(name)
    
    # Avoid duplicate handlers if already configured
    if logger.hasHandlers():
        return logger
        
    level = getattr(logging, LOG_LEVEL.upper(), logging.INFO)
    logger.setLevel(level)
    
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    today_str = datetime.now().strftime("%Y-%m-%d")
    log_file = LOGS_DIR / f"etl_pipeline_{today_str}.log"
    
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | [%(name)s:%(funcName)s:%(lineno)d] - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # File Handler
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger
