# AutoVista — Automotive Sales Intelligence

[![Open the live app](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://autovista.streamlit.app/)

AutoVista is a portfolio project that explores automotive sales data through an interactive Streamlit dashboard. It demonstrates a practical analytics workflow: loading CSV data, cleaning and transforming records, applying filters, calculating business KPIs, visualising trends, and exporting filtered data.

## Live application

**Live demo:** [https://autovista.streamlit.app/](https://autovista.streamlit.app/)

To deploy your own copy, use Streamlit Community Cloud with **`aap.py`** as the main file (see *Deployment on Streamlit Community Cloud* below).

## Dashboard features

- Executive overview with net revenue, vehicles sold, unique orders and average vehicle value.
- Monthly revenue trends and vehicle mix by body style.
- Brand performance and fuel preference analysis.
- Vehicle insights covering pricing, engine capacity, mileage and model comparisons.
- Data Explorer with filtered and full-dataset CSV exports.
- Four-tab navigation: Sales performance, Vehicle intelligence, Models & catalogue, Data explorer.
- Sidebar filters for date range, brand, body type, city, fuel type and more, with Apply and Reset controls.
- CSV upload support for datasets following the included schema.

## Technology stack

- Python
- Streamlit
- Pandas
- Plotly
- CSV data

## Repository structure

```text
AUTOVISTA/
├── aap.py
├── requirements.txt
├── data/
│   ├── automotive_sales.csv
│   └── retail_sales.csv
├── src/
│   └── analyze.py
├── notebooks/
├── sql/
└── README.md
```

## Run locally

```bash
git clone https://github.com/btechshubh2025/AUTOVISTA.git
cd AUTOVISTA
python -m venv .venv
```

Activate the environment, then install dependencies and launch:

```bash
pip install -r requirements.txt
streamlit run aap.py
```

## Dataset

The dashboard's default data source is `data/automotive_sales.csv`. It contains 1,800 synthetic vehicle-sale records with fields for date, order ID, city, brand, model, body type, model year, fuel, transmission, engine capacity, horsepower, mileage, colour, seating, variant, price and discount.

**Data transparency:** the included sales records are synthetic and are intended for demonstration and portfolio use. Vehicle specifications are illustrative and should not be represented as verified manufacturer specifications. Revenue is calculated from the included unit price, quantity and discount fields. Profit is not calculated because product cost data is not included.

## Deployment on Streamlit Community Cloud

1. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/).
2. Select **Create app** and choose this repository.
3. Select branch `main`.
4. Set the main file path to `aap.py`.
5. Deploy the app.

## Learning outcomes demonstrated

This project showcases data ingestion, data validation, data cleaning, feature engineering, KPI calculation, exploratory data analysis, interactive visualisation, filter-driven reporting, and deployment of a Python data application.
