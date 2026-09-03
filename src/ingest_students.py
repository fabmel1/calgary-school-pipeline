import polars as pl
from pathlib import Path

def save_students_to_bronze(student_data: list[dict], bronze_path: Path) -> Path:
    """Ingests student dictionaries into Polars and writes compressed Parquet to S3 Bronze."""
    # Explicit Polars schema for memory optimization
    schema = {
        "student_id": pl.Utf8,
        "first_name": pl.Utf8,
        "last_name": pl.Utf8,
        "birth_date": pl.Utf8,
        "grade": pl.Int8,
        "section": pl.Utf8,
        "quadrant": pl.Utf8,
        "guardian_contact": pl.Struct({
            "name": pl.Utf8,
            "phone": pl.Utf8,
            "email": pl.Utf8
        }),
        "city": pl.Utf8,
        "province": pl.Utf8,
        "enrollment_date": pl.Utf8
    }

    # Create Polars DataFrame
    df = (
        pl.DataFrame(student_data, schema=schema)
        .with_columns([
            pl.col("birth_date").str.to_date("%Y-%m-%d"),
            pl.col("enrollment_date").str.to_date("%Y-%m-%d")
        ])
    )

    # Define destination folder and parquet file path
    target_dir = bronze_path / "students"
    target_dir.mkdir(parents=True, exist_ok=True)  # Ensure the directory exists

    # Target directory in S3 Bronze layer
    output_file = target_dir / "students_raw.parquet"
    df.write_parquet(output_file, compression="snappy")  # Write Parquet with Snappy compression

    return output_file