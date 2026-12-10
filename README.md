# Retail Sales Data Analysis

A reproducible starter project for exploring retail transactions with Python, SQL and Excel.

## Project structure
- `data/retail_sales.csv` — clearly labelled synthetic demo dataset
- `notebooks/retail_sales_analysis.ipynb` — exploratory analysis notebook
- `sql/analysis_queries.sql` — reusable business questions
- `src/analyze.py` — command-line analysis and chart export
- `reports/` — generated charts and summary outputs

## Run
```bash
python -m pip install -r requirements.txt
python src/analyze.py
```
The script saves a sales-by-month chart and a category summary CSV in `reports/`.

## Dataset note
The included records are synthetic sample data for demonstrating the workflow. Replace them with a properly licensed real dataset before presenting findings as real business results.

## Suggested next steps
1. Import the CSV into Excel and build a PivotTable dashboard.
2. Run the SQL queries in SQLite, PostgreSQL or MySQL after adapting date syntax if needed.
3. Expand the notebook with customer segmentation, cohort analysis and forecasting.
