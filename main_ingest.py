print(">>> EXECUTING MAIN_INGEST.PY <<<")  # Test line

from src.config import BRONZE_PATH, SCHOOL_DISTRICT, CITY_LOCATION
from src.mock_generator import generate_calgary_students
from src.ingest_students import save_students_to_bronze

def run_ingestion():
    print(f"Starting ingestion for {SCHOOL_DISTRICT} in {CITY_LOCATION}...")

    # 1. Generate 500 synthetic student records
    print("Generating 500 synthetic student records...")
    raw_students = generate_calgary_students(count=500)

    # 2. Save to S3 Bronze layer using Polars
    print("Writing raw student records to Bronze layer...")
    saved_path = save_students_to_bronze(raw_students, BRONZE_PATH)

    print(f"Finished ingestion for {SCHOOL_DISTRICT} in {CITY_LOCATION}.")
    print(f"Raw student records saved to: {saved_path}")

if __name__ == "__main__":
    print(">>> EXECUTING MAIN_INGEST.PY <<<")  # Test line
    run_ingestion()
