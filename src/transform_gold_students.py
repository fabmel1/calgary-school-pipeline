from pathlib import Path
from datetime import datetime
import duckdb
import polars as pl
from src.config import SILVER_PATH, GOLD_PATH

def process_students_gold(silver_path: Path = SILVER_PATH, gold_path: Path = GOLD_PATH) -> Path:
    """
    Reads partitioned Parquet files from Silver layer using DuckDB,
    calculates aggregated business KPIs, and writes optimized Gold Parquet files.
    """
    silver_pattern = str(silver_path / "students" / "**" / "*.parquet")
    gold_dir = gold_path / "students"
    gold_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"📖 Reading Silver layer dataset from: {silver_pattern}")
    
    # Initialize DuckDB in-memory connection
    con = duckdb.connect(database=":memory:")
    
    # 1. Aggregation: School Demographics by Quadrant and Level
    print("📊 Calculating KPI: School Demographics...")
    query_demographics = f"""
        SELECT 
            quadrant,
            school_level,
            COUNT(student_id) AS total_students,
            ROUND(AVG(age), 1) AS avg_age,
            MIN(age) AS min_age,
            MAX(age) AS max_age,
            CURRENT_TIMESTAMP AS generated_at
        FROM read_parquet('{silver_pattern}', hive_partitioning=True)
        GROUP BY quadrant, school_level
        ORDER BY quadrant, school_level
    """
    
    # Execute query and fetch as Arrow/Polars DataFrame zero-copy
    df_demographics = con.sql(query_demographics).pl()
    
    # Save Demographics KPI to Gold
    demographics_file = gold_dir / "kpi_school_demographics.parquet"
    df_demographics.write_parquet(demographics_file, compression="snappy")
    print(f"  ✓ Saved: {demographics_file.name}")

    # 2. Aggregation: Overall Quadrant Summary
    print("📊 Calculating KPI: Quadrant Summary...")
    query_summary = f"""
        SELECT 
            quadrant,
            COUNT(student_id) AS total_students,
            COUNT(DISTINCT guardian_email) AS unique_guardians,
            ROUND(AVG(age), 1) AS avg_age,
            CURRENT_TIMESTAMP AS generated_at
        FROM read_parquet('{silver_pattern}', hive_partitioning=True)
        GROUP BY quadrant
        ORDER BY total_students DESC
    """
    
    df_summary = con.sql(query_summary).pl()
    summary_file = gold_dir / "kpi_quadrant_summary.parquet"
    df_summary.write_parquet(summary_file, compression="snappy")
    print(f"  ✓ Saved: {summary_file.name}")

    con.close()
    print(f"\n✅ Gold layer transformation complete! All KPIs saved at:\n   {gold_dir}")
    return gold_dir

if __name__ == "__main__":
    process_students_gold()