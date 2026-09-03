import duckdb
from src.config import GOLD_PATH

def inspect_gold():
    gold_dir = GOLD_PATH / "students"
    con = duckdb.connect(database=":memory:")
    
    print("🔍 Inspecting Gold Layer KPIs:\n")
    
    print(">>> KPI: School Demographics <<<")
    df_demo = con.sql(f"SELECT * FROM read_parquet('{gold_dir}/kpi_school_demographics.parquet')").df()
    print(df_demo)
    
    print("\n" + "="*60 + "\n")
    
    print(">>> KPI: Quadrant Summary <<<")
    df_sum = con.sql(f"SELECT * FROM read_parquet('{gold_dir}/kpi_quadrant_summary.parquet')").df()
    print(df_sum)

if __name__ == "__main__":
    inspect_gold()