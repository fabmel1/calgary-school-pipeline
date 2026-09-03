# Paths for s3 and settings for the application
from pathlib import Path

# Base project directory
BASE_DIR = Path(__file__).resolve().parent.parent
S3_BUCKET_PATH = BASE_DIR / "storage_s3"

# Medallion Architecture S3 Paths
BRONZE_PATH = S3_BUCKET_PATH / "bronze"
SILVER_PATH = S3_BUCKET_PATH / "silver"
GOLD_PATH = S3_BUCKET_PATH / "gold"

# School System Metadata
CITY_LOCATION = "Calgary, AB"
SCHOOL_DISTRICT = "Calgary Board of Education"

# Ensure directories exist
BRONZE_PATH.mkdir(parents=True, exist_ok=True)
SILVER_PATH.mkdir(parents=True, exist_ok=True)
GOLD_PATH.mkdir(parents=True, exist_ok=True)
