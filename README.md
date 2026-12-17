
# Retail Data Preparation & Analysis

## Project Overview

An end-to-end data engineering and analysis project focused on transforming raw retail transaction data into a reliable dataset and extracting meaningful business insights.

## Dataset

- Source: [UCI Online Retail Dataset](https://archive.ics.uci.edu/dataset/352/online-retail)
- Original records: 541,909
- Processed records: 536,641
- Period: December 2010 – December 2011

## Project Workflow

1. **Data Profiling** — Investigated data types, missing values, duplicates, outliers and transaction patterns.
2. **Data Cleaning** — Removed duplicates, standardized data types and country names, and enriched product descriptions.
3. **Data Transformation** — Classified transactions and created monetary and date-based columns.
4. **Data Validation** — Verified data consistency and performed financial reconciliation.
5. **Data Analysis** — Analyzed revenue, monthly trends, product performance, geographic markets and customer behavior.
6. **ETL Pipeline** — Automated data extraction, transformation, validation and storage.

## Key Business Findings

| KPI | Result |
|---|---:|
| Gross product sales | £10,255,121.13 |
| Net product revenue before discounts | £9,763,880.90 |
| Cancellation value percentage | 4.79% |
| Identified purchasing customers | 4,335 |
| Total sales orders | 19,787 |
| Average order value | £518.28 |
| Median order value | £302.25 |
| UK revenue share | 84.68% |
| Repeat purchase rate | 65.28% |

## Technologies

- Python
- Pandas
- NumPy
- Jupyter Notebook
- Matplotlib
- Openpyxl
- Git & GitHub

## How to Run

1. Clone the repository.
2. Install the dependencies:

   `python -m pip install pandas numpy openpyxl jupyter matplotlib ipykernel`

3. Download the original dataset and place `Online Retail.xlsx` inside `data/raw/`.
4. Execute the pipeline:

   `python src/pipeline.py`

## Limitations

- Approximately 25% of original records have missing customer IDs.
- Product names and transaction categories are inferred from available data.
- Duplicate removal follows an assumed business rule.
- Product profitability cannot be calculated without cost information.
- December 2011 is incomplete and is excluded from full-month comparisons.
