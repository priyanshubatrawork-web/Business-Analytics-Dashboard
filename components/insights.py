from __future__ import annotations

import pandas as pd


def _currency(value: float) -> str:
    return f"${value:,.0f}"


def _top_value(df: pd.DataFrame, group_col: str, metric: str = "Sales") -> tuple[str, float]:
    grouped = df.groupby(group_col)[metric].sum().sort_values(ascending=False)
    if grouped.empty:
        return "N/A", 0
    return str(grouped.index[0]), float(grouped.iloc[0])


def build_primary_insight(df: pd.DataFrame) -> str:
    total_sales = df["Sales"].sum()
    if not total_sales:
        return "No revenue data available to analyze."

    top_cat = None
    if "Category" in df:
        top_cat, _ = _top_value(df, "Category")

    if "Month Start" in df:
        monthly_sales = df.groupby("Month Start")["Sales"].sum().sort_index()
        if len(monthly_sales) >= 4:
            prev = monthly_sales.iloc[-2]
            curr = monthly_sales.iloc[-1]
            month_name = monthly_sales.index[-1].strftime("%B")
            if prev > 0:
                change = ((curr - prev) / prev) * 100
                direction = "grew" if change >= 0 else "declined"
                
                if top_cat:
                    return f"{top_cat} products drove most revenue while {month_name} sales {direction} by {abs(change):.0f}%."
                else:
                    return f"Revenue {direction} by {abs(change):.0f}% in {month_name}."

    if top_cat:
        cat_sales = df[df["Category"] == top_cat]["Sales"].sum()
        pct = (cat_sales / total_sales) * 100
        if pct > 40:
            return f"{top_cat} dominates sales, generating {pct:.0f}% of total revenue."
        return f"{top_cat} is the highest-grossing category at {_currency(cat_sales)}."

    if "Region" in df:
        best_region, region_sales = _top_value(df, "Region")
        pct = (region_sales / total_sales) * 100
        if pct > 40:
            return f"The {best_region} region dominates sales, generating {pct:.0f}% of total revenue."
        return f"The {best_region} region is the highest-grossing area at {_currency(region_sales)}."

    return f"The analyzed data generated {_currency(total_sales)} in total revenue."


def build_secondary_insights(df: pd.DataFrame) -> list[str]:
    insights = []
    total_sales = df["Sales"].sum()
    if not total_sales:
        return insights
        
    if "Category" in df:
        top_cat, cat_sales = _top_value(df, "Category")
        pct = (cat_sales / total_sales) * 100
        if pct > 40:
            insights.append(f"{top_cat} shows strong dominance, generating {pct:.0f}% of total revenue.")
        
    if "Region" in df:
        best_region, region_sales = _top_value(df, "Region")
        pct = (region_sales / total_sales) * 100
        if pct > 40:
            insights.append(f"Regional concentration is high, with {best_region} contributing {pct:.0f}% of sales.")

    if "Month Start" in df:
        months = df["Month Start"].nunique()
        if months < 4:
            insights.append("Not enough historical data for reliable trend analysis.")

    if not insights:
        insights.append("Data variance is too low to generate high-confidence insights.")

    return insights[:4]
