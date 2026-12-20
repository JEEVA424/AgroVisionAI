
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

# Leaf / Whole-Plant vs Non-Plant screening model configuration
# Primary 3-class model (leaf_only / whole_plant / non_plant)
PLANT_SCREENING_MODEL_PATH = MODEL_DIR / "plant_screening_model.keras"
PLANT_SCREENING_CLASS_NAMES_PATH = MODEL_DIR / "plant_screening_class_names.json"

# Backup binary model (leaf / non_leaf) used automatically until 3-class model is trained
LEAF_SCREENING_MODEL_PATH = MODEL_DIR / "leaf_screening_model.keras"
LEAF_SCREENING_CLASS_NAMES_PATH = MODEL_DIR / "leaf_screening_class_names.json"

# Configurable screening thresholds (keep 0.80 default until independent test evaluation)
LEAF_ACCEPT_THRESHOLD = 0.80
WHOLE_PLANT_ACCEPT_THRESHOLD = 0.80
NON_LEAF_REJECT_THRESHOLD = 0.80
