"""
CrimeScope Assam — Crime Trend Forecasting Dashboard
=====================================================
Run with:  streamlit run app.py
"""

import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="CrimeScope Assam",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="expanded",
)

from data.fetcher     import fetch_crime_data, get_filter_options, apply_filters
from model.forecaster import prepare_prophet_df, train_and_forecast, get_forecast_metrics
from components.charts import (
    crime_trend_chart, forecast_chart, crime_type_chart,
    heatmap_chart, monthly_trend_chart, arrest_rate_chart,
    prophet_components_chart, district_chart,
)
from components.filters import render_sidebar

st.markdown("""
<style>
  .stApp { background-color: #0F172A; color: #F1F5F9; }
  .kpi-card {
    background: #1E293B;
    border-radius: 12px;
    padding: 20px 16px;
    text-align: center;
    border: 1px solid #334155;
  }
  .kpi-value { font-size: 2rem; font-weight: 700; color: #EF4444; }
  .kpi-label { font-size: 0.85rem; color: #94A3B8; margin-top: 4px; }
  .kpi-sub   { font-size: 0.78rem; color: #64748B; }
  h2, h3 { color: #F1F5F9 !important; }
  [data-testid="stSidebar"] { background-color: #1E293B !important; }
  .stTabs [data-baseweb="tab"] { color: #94A3B8; }
  .stTabs [aria-selected="true"] { color: #EF4444 !important; border-bottom-color: #EF4444 !important; }
  
  /* Hide Streamlit Deploy button */
  .stAppDeployButton { display: none !important; }
  [data-testid="stAppDeployButton"] { display: none !important; }
</style>
""", unsafe_allow_html=True)


def main():
    # ── 1. Generate data ──────────────────────────────────────────────────────
    from datetime import datetime
    current_year = datetime.now().year
    with st.spinner("🔄 Loading Assam crime data (Live)…"):
        raw_df = fetch_crime_data(year=current_year, limit=50000)

    if raw_df.empty:
        st.error("Could not generate data. Please restart the app.")
        st.stop()

    # ── 2. Sidebar ────────────────────────────────────────────────────────────
    opts     = get_filter_options(raw_df)
    min_date = raw_df["date"].min().date()
    max_date = raw_df["date"].max().date()

    selections = render_sidebar(
        crime_types=opts["crime_types"],
        districts=opts["districts"],
        min_date=min_date,
        max_date=max_date,
    )

    # ── 3. Apply filters ──────────────────────────────────────────────────────
    df = apply_filters(
        raw_df,
        selected_types=selections["selected_types"],
        selected_districts=selections["selected_districts"],
        date_range=selections["date_range"],
    )

    if df.empty:
        st.warning("⚠️ No data matches your filters. Try adjusting the sidebar selections.")
        st.stop()

    # ── 4. Header ─────────────────────────────────────────────────────────────
    st.markdown("## 🚨 CrimeScope — Assam Crime Analytics")
    st.caption(
        f"Showing **{len(df):,}** incidents · "
        f"{selections['date_range'][0]} → {selections['date_range'][1]} · "
        f"Source: Live Simulated Generation ({current_year})"
    )
    st.divider()

    # ── 5. KPI Cards ──────────────────────────────────────────────────────────
    total_crimes = len(df)
    arrest_rate  = round(df["arrest"].mean() * 100, 1) if "arrest" in df.columns else "N/A"
    top_crime    = df["primary_type"].value_counts().idxmax()
    top_district = df["district"].value_counts().idxmax()
    avg_daily    = round(df.groupby("date_only").size().mean(), 1)

    c1, c2, c3, c4, c5 = st.columns(5)

    def kpi(col, value, label, sub=""):
        col.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value">{value}</div>
            <div class="kpi-label">{label}</div>
            <div class="kpi-sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

    kpi(c1, f"{total_crimes:,}",  "Total Crimes",       "in selected range")
    kpi(c2, f"{arrest_rate}%",    "Arrest Rate",         "of all incidents")
    kpi(c3, f"{avg_daily}",       "Avg Daily Crimes",    "per day")
    kpi(c4, top_crime,            "Top Crime Type",      "most frequent")
    kpi(c5, top_district,         "Hotspot District",    "highest volume")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── 6. Tabs ───────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Trends", "🔮 Forecast", "🔎 Breakdown", "🗺️ Districts", "📊 Components"
    ])

    # Tab 1: Trends
    with tab1:
        st.plotly_chart(crime_trend_chart(df), use_container_width=True)
        col1, col2 = st.columns(2)
        with col1:
            st.plotly_chart(monthly_trend_chart(df), use_container_width=True)
        with col2:
            st.plotly_chart(heatmap_chart(df), use_container_width=True)

    # Tab 2: Forecast
    with tab2:
        with st.spinner("🤖 Training Prophet model…"):
            daily_df        = prepare_prophet_df(df)
            model, forecast = train_and_forecast(daily_df, periods=selections["forecast_days"])

        if forecast is not None:
            metrics = get_forecast_metrics(daily_df, forecast)
            fm1, fm2, fm3 = st.columns(3)
            kpi(fm1, int(metrics["last_actual"]),      "Yesterday's Crimes",   "actual count")
            kpi(fm2, metrics["avg_next_30"],            "Avg Next 30 Days",     "predicted daily avg")
            kpi(fm3, metrics["predicted_peak_date"],   "Predicted Peak Date",  f"{metrics['predicted_peak']:.0f} crimes")
            st.markdown("<br>", unsafe_allow_html=True)
            st.plotly_chart(forecast_chart(daily_df, forecast), use_container_width=True)

    # Tab 3: Breakdown
    with tab3:
        col1, col2 = st.columns([2, 1])
        with col1:
            st.plotly_chart(crime_type_chart(df), use_container_width=True)
        with col2:
            st.plotly_chart(arrest_rate_chart(df), use_container_width=True)
        with st.expander("📋 View Raw Data"):
            display_cols = ["date", "primary_type", "description",
                            "location_description", "arrest", "district"]
            available = [c for c in display_cols if c in df.columns]
            st.dataframe(df[available].head(500), use_container_width=True, hide_index=True)

    # Tab 4: Districts (new Assam-specific tab)
    with tab4:
        st.plotly_chart(district_chart(df), use_container_width=True)
        st.markdown("#### District-wise Summary")
        dist_summary = (
            df.groupby("district")
              .agg(
                  Total_Crimes=("primary_type", "count"),
                  Arrest_Rate=("arrest", lambda x: round(x.mean() * 100, 1)),
                  Top_Crime=("primary_type", lambda x: x.value_counts().idxmax()),
              )
              .sort_values("Total_Crimes", ascending=False)
              .reset_index()
        )
        dist_summary.columns = ["District", "Total Crimes", "Arrest Rate (%)", "Top Crime"]
        st.dataframe(dist_summary, use_container_width=True, hide_index=True)

    # Tab 5: Prophet Components
    with tab5:
        if "forecast" in dir() and forecast is not None:
            st.plotly_chart(prophet_components_chart(model, forecast), use_container_width=True)
            st.info(
                "**Trend** shows the overall direction of crime in Assam over time. "
                "**Weekly Seasonality** shows which days typically see more or fewer incidents."
            )
        else:
            st.warning("Run the Forecast tab first to see components.")


if __name__ == "__main__":
    main()
