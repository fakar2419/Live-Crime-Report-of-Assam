import datetime
import streamlit as st


def render_sidebar(crime_types: list, districts: list, min_date, max_date):
    """
    Render all sidebar controls and return the user's selections.
    """
    st.sidebar.image(
        "https://img.icons8.com/color/96/police-badge.png", width=60
    )
    st.sidebar.title("🔍 CrimeScope")
    st.sidebar.markdown("*Assam Crime Analytics Dashboard*")
    st.sidebar.divider()

    # ── Date Range ────────────────────────────────────────────────────────────
    st.sidebar.subheader("📅 Date Range")
    date_range = st.sidebar.date_input(
        label="Select range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        label_visibility="collapsed",
    )
    if isinstance(date_range, datetime.date):
        date_range = (date_range, max_date)

    st.sidebar.divider()

    # ── Crime Types ───────────────────────────────────────────────────────────
    st.sidebar.subheader("🚨 Crime Types")
    select_all_types = st.sidebar.checkbox("Select All", value=True, key="all_types")
    if select_all_types:
        selected_types = crime_types
    else:
        selected_types = st.sidebar.multiselect(
            "Choose types", crime_types, default=crime_types[:3]
        )

    st.sidebar.divider()

    # ── Districts ─────────────────────────────────────────────────────────────
    st.sidebar.subheader("🗺️ Districts")
    select_all_dist = st.sidebar.checkbox("Select All", value=True, key="all_dist")
    if select_all_dist:
        selected_districts = districts
    else:
        selected_districts = st.sidebar.multiselect(
            "Choose districts", districts, default=districts[:5]
        )

    st.sidebar.divider()

    # ── Forecast Period ───────────────────────────────────────────────────────
    st.sidebar.subheader("🔮 Forecast Period")
    forecast_days = st.sidebar.select_slider(
        "Days to forecast",
        options=[30, 60, 90, 120, 180],
        value=90,
    )

    st.sidebar.divider()
    current_year = datetime.datetime.now().year
    st.sidebar.caption(f"Data: Live Simulated · Assam {current_year}")

    return {
        "selected_types":     selected_types,
        "selected_districts": selected_districts,
        "date_range":         date_range,
        "forecast_days":      forecast_days,
    }
