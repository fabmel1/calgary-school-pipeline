from pathlib import Path
from datetime import date, datetime
import polars as pl
import pyarrow.parquet as pq
from src.config import BRONZE_PATH, SILVER_PATH

def process_students_silver(bronze_path: Path = BRONZE_PATH, silver_path: Path = SILVER_PATH) -> Path:
    """
    Reads raw student Parquet data from Bronze layer, flattens nested structs (guardian_contact),
    cleanses, enriches, and writes partitioned Parquet files to Silver layer.
    """
    bronze_file = bronze_path / "students" / "students_raw.parquet"
    target_dir = silver_path / "students"
    
    print(f"📖 Reading raw data from Bronze: {bronze_file}")
    
    # 1. Scan Bronze Parquet file
    df_raw = pl.scan_parquet(bronze_file)
    today = date.today()
    
    # 2. Pipeline: Flatten nested structs + Cleansing + Business Logic
    df_silver = df_raw.with_columns([
        # Text standardization
        pl.col("first_name").str.strip_chars().str.to_titlecase(),
        pl.col("last_name").str.strip_chars().str.to_titlecase(),
        pl.col("quadrant").str.strip_chars().str.to_uppercase(),
        
        # Flattening guardian_contact (Struct fields extraction)
        pl.col("guardian_contact").struct["name"].alias("guardian_name"),
        pl.col("guardian_contact").struct["phone"].alias("guardian_phone"),
        pl.col("guardian_contact").struct["email"].alias("guardian_email"),
        
        # Derived Business Logic: Age Calculation
        ((pl.lit(today) - pl.col("birth_date")).dt.total_days() / 365.25).floor().cast(pl.Int8).alias("age"),
        
        # Derived Business Logic: School Division Level
        pl.when(pl.col("grade") <= 6)
          .then(pl.lit("Elementary"))
          .when(pl.col("grade") <= 9)
          .then(pl.lit("Junior High"))
          .otherwise(pl.lit("High School"))
          .alias("school_level"),
          
        # Audit metadata
        pl.lit(datetime.now()).alias("processed_at")
    ]).drop("guardian_contact")  # Drop nested struct after extraction
    
    # 3. Deduplication check
    df_silver = df_silver.unique(subset=["student_id"])
    
    # 4. Materialize and write partitioned dataset using PyArrow
    target_dir.mkdir(parents=True, exist_ok=True)
    print("🧹 Unnesting structs, transforming schema, and partitioning Silver layer...")
    
    # Convert Polars DataFrame to PyArrow Table
    arrow_table = df_silver.collect().to_arrow()
    
    # Write partitioned Parquet dataset
    pq.write_to_dataset(
        table=arrow_table,
        root_path=str(target_dir),
        partition_cols=["quadrant"],
        compression="snappy"
    )
    
    print(f"✅ Silver transformation complete! Partitioned dataset saved at:\n   {target_dir}")
    return target_dir

if __name__ == "__main__":
    process_students_silver()