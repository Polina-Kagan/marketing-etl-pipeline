# Marketing ETL Pipeline

This portfolio project is a complete implementation of a classic ETL (Extract, Transform, Load) pipeline. It simulates collecting data from two common sources (Facebook Ads and Shopify), cleaning and transforming the data, and loading it into a final SQL Data Mart for business analysis and BI reporting.

**Tech Stack: Python | Pandas | SQLAlchemy | SQLite | ETL**

## *1. The Business Problem*

Marketing teams face a common problem: data in different, unconnected places. 
Ad Spend and Clicks are in one system (e.g., Facebook Ads).
Revenue and Orders are in another system (e.g., Shopify).

To calculate the most important metric, ROAS (Return on Ad Spend), analysts need a Single Source of Truth. This ETL pipeline solves this problem by creating one clean table: marketing_performance.

## *2. Data Flow & Architecture*

The pipeline follows the classic ETL (Extract - Transform - Load) model:

### **Extract:**

The script reads raw .csv files from the /data directory.

facebook_ads.csv: Daily ad spend and performance.

shopify_sales.csv: All sales transactions.

Data is loaded into pandas DataFrames.

### **Transform:**

This entire step happens in memory using pandas.

*Shopify Cleanup:*

Fix data types (e.g., text date -> datetime object).

Filter by status (keep only status == 'completed', remove refunded).

Filter by source (keep only utm_source == 'facebook').

Remove "junk" data (remove orders with null values in utm_campaign).

Shopify Aggregation: Group sales data by date + utm_campaign to calculate total_revenue and total_orders.

*Facebook Cleanup:*

Fix data types (text date -> datetime object and truncate to date).

Facebook Aggregation: Group ad data by date + campaign_name to calculate total_spend, total_clicks, and total_impressions.

Join: The two aggregated tables are joined (LEFT JOIN from Facebook's side) using date and campaign_name as the keys.

Final Cleanup: Any NaN (empty) values created by the LEFT JOIN are filled with 0.

### **Load:**

The final, clean DataFrame (the "Data Mart") is loaded into an SQLite database file (marketing_data.db).

The new table is named marketing_performance.

The load uses if_exists='replace'. This makes the pipeline idempotent (safe to run many times without duplicating data).

## *3. Tech Stack*

Python 3.10+: The language for the script.

Pandas: The main library for all Transform (T) and Extract (E) logic.

SQLAlchemy: The engine used to connect to the SQL database (L).

SQLite: A lightweight, serverless database used as the data warehouse.

Git: For version control.

venv: For managing and isolating project dependencies.

## *4. How to Run*

Clone the repository:

git clone [https://github.com/Polina-Kagan/marketing-etl-pipeline.git](https://github.com/Polina-Kagan/marketing-etl-pipeline.git)
```
cd marketing_etl_project
```

>> Create and activate the virtual environment:
```
# (For macOS / Linux)
python3 -m venv venv
source venv/bin/activate

# (For Windows)
# python -m venv venv
# .\venv\Scripts\activate
```

>> Install dependencies:
```
pip install -r requirements.txt
```

>>Run the ETL pipeline:
```
python3 main.py
```

>>Check the result:

A new file, marketing_data.db, will appear in the project folder.

You can open this file with a tool like DB Browser for SQLite or the SQLite extension in VS Code to see the final marketing_performance table.

## *5. Final Data Mart Schema*

Table: marketing_performance

Column| Data Type|Description
:--- | :--- | :--- |
`date` | `TEXT` | The date (YYYY-MM-DD) |
`campaign_name` | `TEXT` | The name of the ad campaign
`total_spend` | `REAL` | Total ad spend for that day & campaign
`total_clicks` | `INTEGER` | Total clicks for that day & campaign
`total_impressions` | `INTEGER` | Total impressions for that day & campaign
`total_revenue` | `REAL` | Total revenue for that day & campaign
`total_orders` | `INTEGER` | Total orders for that day & campaign

## *6. Key Engineering Decisions*

ETL vs. ELT: I chose ETL because (1) the data is small enough to fit in memory (pandas) and (2) the destination (SQLite) is not a powerful DWH built for T (Transform) operations. Transforming in pandas is the most efficient choice here.

Idempotency: The pipeline uses if_exists='replace' on load. This is a critical feature for a daily batch job, as it ensures that re-running the script replaces old data instead of duplicating it.

Portability: All file paths are built using os.path.join and os.path.dirname. This makes the script cross-platform (works on Windows, macOS, and Linux) and runnable from any directory.

## *7. Future Improvements* 

>>Orchestration: Add a tool like Airflow or Prefect to run this pipeline on a schedule (e.g., every night at 3 AM).

>> Use Real APIs: Change the Extract step from reading .csv files to pulling data directly from the Facebook Ads & Shopify APIs.

>>Scale: Replace pandas with Polars or Spark to handle "big data" (terabytes) that cannot fit in memory.

>>Containerize: Wrap the application in a Docker container for perfect isolation and deployment.

>>Cloud DWH: Change the Load step from SQLite to a cloud-native DWH like PostgreSQL on AWS RDS, BigQuery, or Snowflake.
