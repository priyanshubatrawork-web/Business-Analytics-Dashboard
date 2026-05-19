from __future__ import annotations

import time
import pandas as pd
import streamlit as st

from components.charts import (
    category_revenue_bar,
    monthly_growth_chart,
    regional_sales_chart,
)
from components.data_loader import (
    prepare_business_data,
    read_uploaded_file,
    suggest_column_mapping,
)
from components.insights import (
    build_primary_insight,
    build_secondary_insights,
)
from components.ui_components import (
    load_css,
    render_dashboard_header,
    render_kpi_cards,
    render_primary_insight,
    render_secondary_insights,
)


st.set_page_config(
    page_title="InsightPilot Business Analytics",
    page_icon=":bar_chart:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

load_css("assets/style.css")


def calculate_kpis(filtered_df: pd.DataFrame) -> list[dict[str, object]]:
    kpis = []
    
    total_revenue = filtered_df["Sales"].sum()
    total_profit = filtered_df["Profit"].sum()
    profit_margin = (total_profit / total_revenue * 100) if total_revenue else 0
    
    kpis.append({
        "label": "Total Revenue",
        "value": f"${total_revenue:,.0f}",
        "tone": "positive" if total_profit >= 0 else "negative",
    })
    
    kpis.append({
        "label": "Profit Margin",
        "value": f"{profit_margin:.1f}%",
        "tone": "positive" if profit_margin >= 0 else "negative",
    })

    if "Category" in filtered_df:
        top_cat = filtered_df.groupby("Category")["Sales"].sum().idxmax()
        kpis.append({
            "label": "Top Category",
            "value": str(top_cat),
            "tone": "neutral",
        })

    if "Region" in filtered_df:
        top_region = filtered_df.groupby("Region")["Sales"].sum().idxmax()
        kpis.append({
            "label": "Best Region",
            "value": str(top_region),
            "tone": "neutral",
        })
    elif "Order ID" in filtered_df and len(kpis) < 4:
        total_orders = filtered_df["Order ID"].nunique()
        kpis.append({
            "label": "Orders",
            "value": f"{total_orders:,}",
            "tone": "neutral",
        })

    return kpis[:4]


def show_custom_spinner():
    return """
    <style>
    .fullscreen-loader {
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        background: rgba(255, 255, 255, 0.95);
        z-index: 99999;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        animation: fadeIn 0.3s ease-in;
    }
    .spinner-wheel {
        width: 80px;
        height: 80px;
        border: 6px solid #e2e8f0;
        border-top: 6px solid #3b82f6;
        border-radius: 50%;
        animation: spin 1s linear infinite;
        margin-bottom: 25px;
    }
    .spinner-title {
        font-size: 2rem;
        color: #0f172a;
        font-weight: 800;
        font-family: Inter, sans-serif;
        margin: 0 0 10px 0;
    }
    .spinner-subtitle {
        font-size: 1.1rem;
        color: #64748b;
        font-weight: 500;
        font-family: Inter, sans-serif;
        margin: 0;
    }
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    </style>
    <div class="fullscreen-loader">
        <div class="spinner-wheel"></div>
        <h2 class="spinner-title">Analyzing your data...</h2>
        <p class="spinner-subtitle">Extracting high-confidence insights</p>
    </div>
    """



import io

def get_user_data() -> tuple[pd.DataFrame, dict[str, str | None] | None, str, list[str]]:
    if "uploaded_data" not in st.session_state:
        st.session_state.uploaded_data = None
        st.session_state.file_name = None

    if st.session_state.uploaded_data is None:
        st.write("")
        st.write("")
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            uploaded_file = st.file_uploader(
                "Upload business or sales data",
                type=["csv", "xlsx", "xls"],
            )
            if uploaded_file is not None:
                st.session_state.uploaded_data = uploaded_file.getvalue()
                st.session_state.file_name = uploaded_file.name
                st.rerun()

        return pd.DataFrame(), None, "Uploaded business data", []
    else:
        class BytesIOWrapper(io.BytesIO):
            def __init__(self, content, name):
                super().__init__(content)
                self.name = name

        dummy_file = BytesIOWrapper(st.session_state.uploaded_data, st.session_state.file_name)
        raw_df = read_uploaded_file(dummy_file)
        mapping = suggest_column_mapping(raw_df)
        return raw_df, mapping, dummy_file.name, []


render_dashboard_header(
    title="Upload Your Business Data. Get Instant Insights.",
    subtitle=(
        "InsightPilot analyzes your business data to extract the most important takeaways instantly."
    ),
)

# Only show the dashboard header if we haven't uploaded yet, to keep the UI ultra clean
if st.session_state.get("uploaded_data") is not None:
    st.markdown("<style>.dashboard-header { display: none; }</style>", unsafe_allow_html=True)

raw_df, mapping, source_name, source_notes = get_user_data()

if raw_df.empty:
    st.stop()


# --- BEAUTIFUL LOADING ANIMATION ---
loading_placeholder = st.empty()
loading_placeholder.markdown(show_custom_spinner(), unsafe_allow_html=True)

time.sleep(0.8)

prepared = prepare_business_data(raw_df, mapping, source_name=source_name)
df = prepared.frame
all_notes = [*source_notes, *prepared.notes]

time.sleep(0.8)

if df.empty:
    loading_placeholder.empty()
    for note in prepared.notes:
        st.error(note)
    st.stop()

filtered_df = df
time.sleep(0.8)

primary_insight = build_primary_insight(filtered_df)
kpis = calculate_kpis(filtered_df)
secondary = build_secondary_insights(filtered_df)

loading_placeholder.empty()


# --- TOP HIERARCHY ---
render_primary_insight(primary_insight, all_notes)
render_kpi_cards(kpis)

# --- MAIN CHART ---
st.markdown("---")

has_trend = "Month Start" in filtered_df and filtered_df["Month Start"].nunique() >= 4
has_cat = "Category" in filtered_df
has_reg = "Region" in filtered_df

cat_dominance = 0
if has_cat:
    cat_sales = filtered_df.groupby("Category")["Sales"].sum()
    cat_dominance = cat_sales.max() / cat_sales.sum() if not cat_sales.empty else 0

reg_dominance = 0
if has_reg:
    reg_sales = filtered_df.groupby("Region")["Sales"].sum()
    reg_dominance = reg_sales.max() / reg_sales.sum() if not reg_sales.empty else 0

if has_trend:
    st.plotly_chart(monthly_growth_chart(filtered_df), width="stretch", key="main_chart_growth", config={'displayModeBar': False})
elif has_cat and cat_dominance > 0.4:
    st.plotly_chart(category_revenue_bar(filtered_df), width="stretch", key="main_chart_category", config={'displayModeBar': False})
elif has_reg and reg_dominance > 0.4:
    st.plotly_chart(regional_sales_chart(filtered_df), width="stretch", key="main_chart_region", config={'displayModeBar': False})
elif has_cat:
    st.plotly_chart(category_revenue_bar(filtered_df), width="stretch", key="main_chart_category_fallback", config={'displayModeBar': False})
elif has_reg:
    st.plotly_chart(regional_sales_chart(filtered_df), width="stretch", key="main_chart_region_fallback", config={'displayModeBar': False})
else:
    st.info("Not enough data elements (dates, categories, or regions) to generate a primary chart.")

# --- SECONDARY INSIGHTS ---
render_secondary_insights(secondary)

