# InsightPilot Business Analytics

InsightPilot is an AI-assisted business analytics platform built with Python, Streamlit, Pandas, and Plotly. Users can upload sales or business data, map their columns, and instantly receive personalized KPIs, trend analysis, automated observations, and practical recommendations.

The project is designed as a user-centered analytics product, not a static dashboard template.

## Product Vision

Upload your business data and receive intelligent business insights instantly.

The app helps users:

- Understand revenue, profit, order, and customer performance
- Analyze sales and profit trends over time
- Identify top categories, products, regions, and customer segments
- Interpret what the numbers mean
- Receive recommended next steps based on the uploaded data

## Core Features

- CSV and Excel upload flow
- Manual metrics entry for users without a file
- Demo dataset mode for quick exploration
- Automatic column detection and editable field mapping
- Dynamic KPI cards based on user-provided data
- Automated executive summary
- Insight cards for top category, product, region, growth, best month, and profit trend
- Recommendation generation for margins, growth, category concentration, and regional focus
- Sales, profit, category, product, regional, and customer visualizations
- Normalized data preview so users can see how their file was interpreted

## Tech Stack

- Python
- Streamlit
- Pandas
- Plotly
- CSV / Excel data

## Project Structure

```text
business-analytics-dashboard/
|-- app.py
|-- requirements.txt
|-- README.md
|-- generate_dataset.py
|-- data/
|   |-- ecommerce_sales.csv
|-- assets/
|   |-- style.css
|-- components/
|   |-- charts.py
|   |-- data_loader.py
|   |-- insights.py
|   |-- ui_components.py
```

## Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Supported Upload Fields

The app can detect common column names for:

- Date
- Sales or revenue
- Profit
- Order ID
- Customer ID
- Customer segment
- Region, state, or city
- Category and sub-category
- Product name
- Quantity
- Discount

If a field is not detected, users can manually map it before analysis.

## Regenerate Demo Dataset

```bash
python generate_dataset.py
```

## Resume Summary

Built an AI-assisted business analytics platform that lets users upload CSV/Excel sales data or enter business metrics manually, then generates dynamic KPIs, trend visualizations, automated insights, and recommendation summaries using Python, Streamlit, Pandas, and Plotly.

## Interview Talking Points

- Designed the product around user-provided data rather than a static sample dashboard
- Built a flexible column-mapping layer to normalize uploaded business files
- Created dynamic KPI, trend, category, regional, and customer analytics
- Added rule-based insight and recommendation generation to interpret the data
- Focused the UX on fast business understanding and practical decision support
