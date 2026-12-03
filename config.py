
import os
from pathlib import Path
from dotenv import load_dotenv

# Project root directory
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# Database location
DATABASE_PATH = BASE_DIR / "app" / "database" / "network_monitor.db"


class Config:

    SECRET_KEY = os.getenv("SECRET_KEY")

    DATABASE = str(DATABASE_PATH)

    DEBUG = True
