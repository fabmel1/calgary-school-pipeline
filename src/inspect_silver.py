import duckdb
from src.config import SILVER_PATH

def inspect_students_silver():
    silver_dir = SILVER_PATH / "students"
    
    print(f"🔍 Inspecting Partitioned Silver Layer at: {silver_dir}\n")
    
    con = duckdb.connect(database=":memory:")
    
    # 1. Querying across ALL partitioned Parquet files
    query = f"""
    SELECT 
        student_id,
        first_name,
        last_name,
        age,
        school_level,
        quadrant,
        guardian_name,
        guardian_phone,
        guardian_email,
        processed_at
    FROM read_parquet('{silver_dir}/**/*.parquet', hive_partitioning=True)
    LIMIT 10;
    """
    
    df = con.sql(query).df()
    print(">>> SILVER LAYER SAMPLE DATA <<<")
    print(df)
    
    # 2. Count records by School Level
    print("\n" + "="*50 + "\n")
    print(">>> STUDENTS BY SCHOOL LEVEL <<<")
    summary = con.sql(f"""
        SELECT school_level, COUNT(*) AS total
        FROM read_parquet('{silver_dir}/**/*.parquet', hive_partitioning=True)
        GROUP BY school_level
    """).df()
    print(summary)

if __name__ == "__main__":
    inspect_students_silver()