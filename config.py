
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Important directories
MODEL_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"
DATABASE_DIR = BASE_DIR / "database"

# Application settings
APP_NAME = "AgroVision AI"
APP_VERSION = "1.0.0"

# Image configuration
IMAGE_SIZE = (224, 224)

# Supported languages
SUPPORTED_LANGUAGES = ["English", "தமிழ்"]

# Database location
DATABASE_PATH = DATABASE_DIR / "agrovision.db"
