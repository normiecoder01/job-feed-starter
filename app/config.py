"""Application configuration."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = Path(os.getenv("JOBFEED_DATA_PATH", str(BASE_DIR / "data" / "jobs.json")))
APP_TITLE = "Job Feed API"
APP_VERSION = "1.0.0"
