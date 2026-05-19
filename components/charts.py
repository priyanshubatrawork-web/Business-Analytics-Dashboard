from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


COLORWAY = ["#2563eb", "#0f766e", "#db2777", "#f59e0b", "#7c3aed", "#475569"]


def _apply_business_layout(fig: go.Figure, title: str, height: int = 300) -> go.Figure:
    fig.update_layout(
        title={"text": title, "x": 0, "xanchor": "left", "font": {"size": 16, "color": "#0f172a", "weight": "bold"}},
        height=height,
        colorway=COLORWAY,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter, Segoe UI, sans-serif", "color": "#334155"},
        margin={"l": 0, "r": 0, "t": 40, "b": 10},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.05, "xanchor": "right", "x": 1},
        hovermode="x unified",
    )
    fig.update_xaxes(showgrid=False, zeroline=False, tickfont={"color": "#475569"})
    fig.update_yaxes(gridcolor="rgba(148, 163, 184, 0.4)", zeroline=False, tickfont={"color": "#475569"})
    return fig


def monthly_growth_chart(df: pd.DataFrame) -> go.Figure:
    monthly = (
        df.groupby("Month Start", as_index=False)
        .agg(Sales=("Sales", "sum"))
        .sort_values("Month Start")
    )

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=monthly["Month Start"],
            y=monthly["Sales"],
            mode="lines+markers",
            name="Revenue",
            line={"width": 3, "color": "#2563eb", "shape": "spline"},
            marker={"size": 6},
            hovertemplate="$%{y:,.0f}<extra></extra>",
        )
    )
    fig.update_layout(yaxis={"title": "Revenue"})
    return _apply_business_layout(fig, "Revenue Over Time", 300)


def profit_trend_chart(df: pd.DataFrame) -> go.Figure:
    monthly = (
        df.groupby("Month Start", as_index=False)
        .agg(Profit=("Profit", "sum"))
        .sort_values("Month Start")
    )

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=monthly["Month Start"],
            y=monthly["Profit"],
            mode="lines+markers",
            name="Profit",
            line={"width": 3, "color": "#0f766e", "shape": "spline"},
            marker={"size": 6},
            hovertemplate="$%{y:,.0f}<extra></extra>",
        )
    )
    fig.update_layout(yaxis={"title": "Profit"})
    return _apply_business_layout(fig, "Profit Over Time", 300)


def category_revenue_bar(df: pd.DataFrame) -> go.Figure:
    category = (
        df.groupby("Category", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .sort_values("Sales", ascending=True)
    )
    fig = px.bar(
        category,
        x="Sales",
        y="Category",
        color="Profit",
        orientation="h",
        color_continuous_scale=["#f97316", "#0f766e"],
        text=category["Sales"].map(lambda value: f"${value / 1_000_000:.1f}M"),
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    return _apply_business_layout(fig, "Category-Wise Revenue", 300)


def top_products_chart(df: pd.DataFrame) -> go.Figure:
    products = (
        df.groupby("Product Name", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Quantity=("Quantity", "sum"))
        .sort_values("Sales", ascending=False)
        .head(12)
        .sort_values("Sales")
    )
    fig = px.bar(
        products,
        x="Sales",
        y="Product Name",
        color="Profit",
        orientation="h",
        hover_data={"Quantity": ":,.0f", "Sales": ":$,.0f", "Profit": ":$,.0f"},
        color_continuous_scale=["#ef4444", "#2563eb"],
    )
    return _apply_business_layout(fig, "Best-Performing Products", 500)



def regional_sales_chart(df: pd.DataFrame) -> go.Figure:
    region = (
        df.groupby("Region", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Order ID", "nunique"))
        .sort_values("Sales", ascending=False)
    )
    fig = px.bar(
        region,
        x="Region",
        y="Sales",
        color="Profit",
        text=region["Sales"].map(lambda value: f"${value / 1_000_000:.1f}M"),
        hover_data={"Orders": ":,.0f", "Sales": ":$,.0f", "Profit": ":$,.0f"},
        color_continuous_scale=["#f97316", "#2563eb"],
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    return _apply_business_layout(fig, "Region-Wise Sales", 300)


def state_performance_chart(df: pd.DataFrame) -> go.Figure:
    state = (
        df.groupby(["State", "Region"], as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .sort_values("Sales", ascending=False)
        .head(15)
        .sort_values("Sales")
    )
    fig = px.bar(
        state,
        x="Sales",
        y="State",
        color="Region",
        orientation="h",
        hover_data={"Sales": ":$,.0f", "Profit": ":$,.0f"},
    )
    return _apply_business_layout(fig, "Top State Performance", 500)


def customer_segment_chart(df: pd.DataFrame) -> go.Figure:
    segment = (
        df.groupby("Segment", as_index=False)
        .agg(Sales=("Sales", "sum"), Customers=("Customer ID", "nunique"), Orders=("Order ID", "nunique"))
        .sort_values("Sales", ascending=False)
    )
    fig = px.pie(
        segment,
        names="Segment",
        values="Sales",
        hole=0.55,
        hover_data={"Customers": ":,.0f", "Orders": ":,.0f"},
        color_discrete_sequence=COLORWAY,
    )
    fig.update_traces(textposition="outside", textinfo="percent+label")
    return _apply_business_layout(fig, "Revenue by Customer Segment", 390)
