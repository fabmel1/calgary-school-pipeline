# 🏫 Calgary Board of Education — Local-First Data Lakehouse

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Polars](https://img.shields.io/badge/Polars-ETL-CDC500?style=for-the-badge&logo=polars&logoColor=black)](https://pola.rs/)
[![DuckDB](https://img.shields.io/badge/DuckDB-OLAP-FFF000?style=for-the-badge&logo=duckdb&logoColor=black)](https://duckdb.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Apache Parquet](https://img.shields.io/badge/Storage-Parquet-50B4DB?style=for-the-badge)](https://parquet.apache.org/)

An end-to-end, high-performance data engineering pipeline and interactive analytics dashboard built with a local-first **Medallion Architecture** (Bronze, Silver, Gold). Designed to process and aggregate public school demographics using modern column-oriented tools.

---

## 📐 Architecture Overview

The system processes synthetic raw ingestion data through three structured layers:
## 🏛️ Architecture & Data Flow

The project mimics an enterprise AWS S3 lakehouse structure locally using Parquet files on the filesystem `(storage_s3/)`.

```Plaintext
    [ Synthetic Generator ] ---> [ Bronze Layer ] ---> [ Silver Layer ] ---> [ Gold Layer ] ---> [ Analytics & App ]
   (Faker + Calgary)        (Raw Parquet)       (Polars Cleaned)     (DuckDB Aggs)       (Streamlit Dashboard)
```

1. **Bronze Layer (Raw):** Stores raw ingested payload files directly from source systems in append-only Parquet format.

2. **Silver Layer (Transformed):** Cleaned, typed, deduplicated, and validated data driven by Polars.

3. **Gold Layer (Aggregated):** Analytical models, business KPIs, and star-schema metrics ready for querying via DuckDB.

## 🛠️ Tech Stack & Tooling Selection ##

---
|Tool|Role in Architecture|Key Technical Advantage
|----|--------------------|----------------|
|Python 3.12 `(venv)`|Core Runtime|Native environment isolation without third-party platform overhead.|
|Polars|Data Processing Engine|Multi-threaded columnar engine designed for memory efficiency and fast Parquet execution.|
|DuckDB|In-Process OLAP Engine|Fast SQL analytics query engine directly scanning Parquet files without external servers.|
|PyArrow|Storage Interop|Underpins high-performance Arrow/Parquet memory sharing between Polars and DuckDB.|
|Faker `(en_CA)`|Synthetic Data Provider|Generates realistic, locale-aware datasets tied to Calgary geography and metadata.|
|Streamlit|Data UI / Operations|Visualizes real-time metrics and operational status directly from DuckDB queries.|

## 📊 Why Synthetic Data Generation? ## 

Simulating data using `Faker` with a localized Calgary context `(en_CA)` offers several distinct engineering advantages:

- **FOIP / Privacy Compliance:** Calgary Board of Education student records contain personally identifiable information (PII) protected by Alberta’s Freedom of Information and Protection of Privacy Act (FOIP). Synthetic generation circumvents data privacy and regulatory constraints.
  
- **Controlled Edge Cases:** Enables deterministic generation of irregular events, missing values, duplicated records, and peak load scenarios to thoroughly test pipeline boundary conditions.
  
- **Domain Realism:** Uses authentic local geographic attributes—such as Calgary quadrant identifiers `(NW, NE, SW, SE)` and regional telephone area codes `(403, 587)`—ensuring downstream visual reports remain contextually accurate.
  
## 🚀 Quickstart Guide ## 
1. ### Environment Setup ###
   
```Bash
    # Clone the repository and navigate to the root
    git clone [https://github.com/fabmel1/calgary-school-pipeline.git](https://github.com/fabmel1/calgary-school-pipeline.git)
    cd calgary-school-pipeline

    # Create virtual environment
    python -m venv .venv

    # Activating
    # On Windows:
    .venv\Scripts\activate

    # On macOS/Linux:
    source .venv/bin/activate

    # Install dependencies
    pip install -r requirements.txt
```

2. ### Execute Ingestion Pipeline ###

```bash
    # Generate Bronze layer
    python -m src.main_ingest

    # Transform and partition Silver layer
    python -m src.transform_silver

    # Compute Gold aggregations
    python -m src.transform_gold
```
The script populates `storage_s3/bronze/students/students_raw.parquet` with the initial batch of synthetic Calgary student records.

3. ### Launch the Dashboard ###

```bash
    streamlit run app.py
```

## 📊 Dashboard Preview ## 

The analytical interface provides:

 - **Global KPIs:** Real-time student counts, average age, and unique guardian contacts.

- **Interactive Visualizations:** Native Altair & Streamlit charts rendering exact demographic distributions across quadrants without row-count fallbacks.

- **Partition-Aware Explorer:** Direct querying on partitioned Parquet data via DuckDB SQL engine.