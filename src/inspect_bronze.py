import duckdb
from src.config import BRONZE_PATH

def inspect_students_bronze():
    """Inspect the students_raw.parquet file in the Bronze layer using DuckDB."""
    parquet_file = BRONZE_PATH / "students" / "students_raw.parquet"
    
    # Connect to DuckDB in-memory
    con = duckdb.connect(database=':memory:')
    
    # Query the Parquet file
    query = f"""
    SELECT *
    FROM read_parquet('{parquet_file}')
    LIMIT 10;
    """
    
    result = con.execute(query).fetchdf()
    
    print(">>> Inspecting Bronze Layer Students Data <<<")
    print(result)
    
    # Close the connection
    con.close()

if __name__ == "__main__":
    inspect_students_bronze()