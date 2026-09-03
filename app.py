import streamlit as st
import duckdb
import altair as alt
from pathlib import Path
from src.config import SILVER_PATH, GOLD_PATH

# Main page settings
st.set_page_config(
    page_title="Calgary Board of Education - Analytics",
    page_icon="🏫",
    layout="wide"
)

st.title("🏫 Calgary Smart School - Medallion Lakehouse")
st.caption("Analytical Dashboard provided by Python, Polars, DuckDB and Parquet")

# In-memory DuckDB connection
con = duckdb.connect(database=":memory:")

# Data paths
silver_pattern = str(SILVER_PATH / "students" / "**" / "*.parquet")
gold_demographics = str(GOLD_PATH / "students" / "kpi_school_demographics.parquet")
gold_summary = str(GOLD_PATH / "students" / "kpi_quadrant_summary.parquet")

# ---------------------------------------------------------
# SIDE BAR FILTERS
# ---------------------------------------------------------
st.sidebar.header("🔍 Exploration Filters")

# Get available quadrants from Gold
quadrants = con.sql(f"SELECT DISTINCT quadrant FROM read_parquet('{gold_summary}') ORDER BY quadrant").df()["quadrant"].tolist()
selected_quadrants = st.sidebar.multiselect("Select Quadrant(s):", quadrants, default=quadrants)

if not selected_quadrants:
    st.warning("Please select at least one quadrant.")
    st.stop()

# Format list for SQL query
quadrant_filter_sql = "', '".join(selected_quadrants)

# ---------------------------------------------------------
# SECTION 1: GLOBAL KPIs (GOLD LAYER)
# ---------------------------------------------------------
st.subheader("📊 Global Key Performance Indicators (Gold Layer)")

# Filtered totals query
metrics_df = con.sql(f"""
    SELECT 
        SUM(total_students) AS total_students,
        ROUND(AVG(avg_age), 1) AS avg_age,
        SUM(unique_guardians) AS total_guardians
    FROM read_parquet('{gold_summary}')
    WHERE quadrant IN ('{quadrant_filter_sql}')
""").df()

col1, col2, col3 = st.columns(3)
col1.metric("Total Students", f"{int(metrics_df['total_students'].iloc[0]):,}")
col2.metric("Average Age", f"{metrics_df['avg_age'].iloc[0]} years")
col3.metric("Unique Guardians Contacts", f"{int(metrics_df['total_guardians'].iloc[0]):,}")

st.markdown("---")

# ---------------------------------------------------------
# SECTION 2: CHARTS AND DISTRIBUTIONS (GOLD LAYER)
# ---------------------------------------------------------
col_chart1, col_chart2 = st.columns(2)

with col_chart1:
    st.markdown("### Students by Quadrant and School Level")
    
    # 1. Clean query
    raw_df = con.sql(f"""
        SELECT 
            quadrant, 
            school_level, 
            CAST(total_students AS INT) AS total_students
        FROM read_parquet('{gold_demographics}')
        WHERE quadrant IN ('{quadrant_filter_sql}')
    """).df()

    # 2. Restructure the table (Pivot) so that the columns are the Levels and the index is the Quadrants
    pivot_df = raw_df.pivot(index="quadrant", columns="school_level", values="total_students").fillna(0)

    # 3. Graph directly with Streamlit
    st.bar_chart(pivot_df)

with col_chart2:
    st.markdown("### Distribution by School Level")

    # 1. Clean query
    level_df = con.sql(f"""
        SELECT 
            school_level, 
            CAST(SUM(total_students) AS INT) AS total
        FROM read_parquet('{gold_demographics}')
        WHERE quadrant IN ('{quadrant_filter_sql}')
        GROUP BY school_level
    """).df()
    
    # 2. Donut graph
    chart_pie = alt.Chart(level_df).mark_arc(innerRadius=40).encode(
        theta=alt.Theta(field="total", type="quantitative"),
        color=alt.Color(field="school_level", type="nominal", title="Level"),
        tooltip=["school_level", "total"]
    ).properties(height=320)
    
    st.altair_chart(chart_pie, use_container_width=True)

st.markdown("---")

# ---------------------------------------------------------
# SECTION 3: DETAILED DATA EXPLORER (SILVER - PARTITIONED)
# ---------------------------------------------------------
st.subheader("🔎 Detailed exploration (Silver Layer - Partitioned)")
st.caption("Direct query on Parquet files with Hive partitioning")

search_term = st.text_input("Search by First Name, Last Name, or Student ID:")

search_condition = ""
if search_term:
    search_condition = f"""
        AND (
            LOWER(first_name) LIKE LOWER('%{search_term}%') OR 
            LOWER(last_name) LIKE LOWER('%{search_term}%') OR 
            student_id LIKE '%{search_term}%'
        )
    """

silver_query = f"""
    SELECT 
        student_id AS "Student ID",
        first_name AS "First Name",
        last_name AS "Last Name",
        age AS "Age",
        school_level AS "School Level",
        quadrant AS "Quadrant",
        guardian_name AS "Guardian",
        guardian_phone AS "Phone",
        guardian_email AS "Email"
    FROM read_parquet('{silver_pattern}', hive_partitioning=True)
    WHERE quadrant IN ('{quadrant_filter_sql}') {search_condition}
    LIMIT 100
"""

silver_data = con.sql(silver_query).df()
st.dataframe(silver_data)

con.close()