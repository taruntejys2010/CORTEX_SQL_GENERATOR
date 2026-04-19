# Cortex — Data Intelligence Platform

AI-powered data analytics platform built on Snowflake Cortex. Ask questions in plain English, get SQL + insights automatically, and detect anomalies in real time.

## Architecture

```
User Question (Natural Language)
        │
        ▼
┌─────────────────────────┐
│  NL_TO_SQL Procedure    │──▶ SNOWFLAKE.CORTEX.COMPLETE (LLM)
│  (Text → SQL)           │
└─────────────────────────┘
        │
        ▼
┌─────────────────────────┐      ┌──────────────────────┐
│  SALES_ORDERS           │◄────▶│  ANOMALY_DETECTION   │
│  PRODUCTS               │      │  (Z-Score View)      │
│  CUSTOMERS              │      └──────────────────────┘
└─────────────────────────┘
        │
        ▼
┌─────────────────────────┐
│  GENERATE_SUMMARY UDF   │──▶ SNOWFLAKE.CORTEX.COMPLETE (LLM)
│  (Data → English)       │
└─────────────────────────┘
        │
        ▼
   Streamlit Dashboard
```

## Project Structure

| File | Description |
|------|-------------|
| `CORTEX_DB.sql` | Database, schema, warehouse, tables setup & sample data |
| `CORTEX_PROC.sql` | NL_TO_SQL procedure & GENERATE_SUMMARY UDF (Cortex LLM) |
| `CORTEX_ANOMOLY.sql` | Anomaly detection view using Z-Score analysis |

## Setup (Run in Order)

```sql
-- 1. Infrastructure & sample data
Run: CORTEX_DB.sql

-- 2. AI procedures & functions
Run: CORTEX_PROC.sql

-- 3. Anomaly detection view
Run: CORTEX_ANOMOLY.sql
```

## Features

### 1. Natural Language to SQL
Ask questions in plain English — Cortex LLM generates and executes the SQL.

```sql
CALL NL_TO_SQL('Show top 3 products by total sales');
```

### 2. AI-Powered Summaries
Automatically generates business insight summaries from query results.

```sql
SELECT GENERATE_SUMMARY('{"Electronics": 11304, "Furniture": 1398}');
```

### 3. Anomaly Detection
Z-Score based anomaly detection on order amounts:

| Z-Score | Flag |
|---------|------|
| > 2.0 | 🔴 ANOMALY |
| > 1.0 | 🟡 WATCH |
| ≤ 1.0 | 🟢 NORMAL |

```sql
SELECT * FROM ANOMALY_DETECTION;
```

### 4. Streamlit Dashboard
Three-tab interactive dashboard:
- **Ask Data** — Type a question, get SQL + results + AI summary
- **Dashboard** — Revenue, orders, avg order value, category breakdown
- **Anomalies** — Flagged anomalous orders with Z-scores

## Data Model

### SALES_ORDERS
| Column | Type | Description |
|--------|------|-------------|
| order_id | STRING | Unique order ID |
| cust_id | STRING | Customer reference |
| product_name | STRING | Product name |
| category | STRING | Electronics / Furniture |
| amount | NUMBER | Order amount |
| order_date | DATE | Date of order |
| status | STRING | Completed / Pending / Returned |
| region | STRING | North / South / East / West |

### PRODUCTS
| Column | Type | Description |
|--------|------|-------------|
| product_id | STRING | Unique product ID |
| product_name | STRING | Product name |
| category | STRING | Product category |
| cost | NUMBER | Cost price |
| price | NUMBER | Selling price |
| stock | INT | Units in stock |
| supplier | STRING | Supplier name |

### CUSTOMERS
| Column | Type | Description |
|--------|------|-------------|
| cust_id | STRING | Unique customer ID |
| cust_name | STRING | Customer name |
| email | STRING | Email address |
| city | STRING | City |
| segment | STRING | Corporate / SMB / Retail |
| join_date | DATE | Registration date |
| tier | STRING | Gold / Silver / Bronze |

## Cost Control

- Warehouse: `CORTEX_WH` (X-Small, auto-suspend 60s)
- Cortex LLM calls consume credits per token — keep prompts concise

## Tech Stack

- **Snowflake Cortex** — LLM functions (COMPLETE)
- **Snowflake SQL** — Stored procedures, UDFs, views
- **Streamlit in Snowflake** — Interactive dashboard
- **Z-Score Analysis** — Statistical anomaly detection

## Author

Built with Snowflake Cortex
