import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

PRIMARY   = "#EF4444"
SECONDARY = "#3B82F6"
BG        = "#0F172A"
CARD_BG   = "#1E293B"
TEXT      = "#F1F5F9"
GRID      = "#334155"

CHART_LAYOUT = dict(
    paper_bgcolor=BG,
    plot_bgcolor=BG,
    font=dict(color=TEXT, family="Inter, sans-serif"),
    margin=dict(l=10, r=10, t=40, b=10),
    xaxis=dict(gridcolor=GRID, zeroline=False),
    yaxis=dict(gridcolor=GRID, zeroline=False),
)


def crime_trend_chart(df: pd.DataFrame) -> go.Figure:
    daily = df.groupby("date_only").size().reset_index(name="Crimes")
    daily["date_only"] = pd.to_datetime(daily["date_only"])
    fig = px.line(
        daily, x="date_only", y="Crimes",
        title="📈 Daily Crime Trend — Assam",
        labels={"date_only": "Date", "Crimes": "Number of Crimes"},
        color_discrete_sequence=[PRIMARY],
    )
    fig.update_traces(line=dict(width=2))
    fig.update_layout(**CHART_LAYOUT)
    return fig


def forecast_chart(daily_df: pd.DataFrame, forecast: pd.DataFrame) -> go.Figure:
    cutoff = daily_df["ds"].max().isoformat()
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=pd.concat([forecast["ds"], forecast["ds"][::-1]]),
        y=pd.concat([forecast["yhat_upper"], forecast["yhat_lower"][::-1]]),
        fill="toself",
        fillcolor="rgba(59,130,246,0.15)",
        line=dict(color="rgba(0,0,0,0)"),
        name="Confidence Band",
        hoverinfo="skip",
    ))
    fig.add_trace(go.Scatter(
        x=forecast["ds"], y=forecast["yhat"],
        mode="lines", name="Forecast",
        line=dict(color=SECONDARY, width=2, dash="dot"),
    ))
    fig.add_trace(go.Scatter(
        x=daily_df["ds"], y=daily_df["y"],
        mode="lines", name="Actual",
        line=dict(color=PRIMARY, width=2),
    ))
    fig.add_shape(
        type="line", x0=cutoff, x1=cutoff, y0=0, y1=1,
        xref="x", yref="paper",
        line=dict(color="#94A3B8", width=1, dash="dash"),
    )
    fig.add_annotation(
        x=cutoff, y=1, xref="x", yref="paper",
        text="Forecast Start", showarrow=False,
        font=dict(color="#94A3B8"), yanchor="bottom",
    )
    fig.update_layout(
        title="🔮 Prophet Forecast — Assam Crime Trend",
        xaxis_title="Date", yaxis_title="Daily Crimes",
        legend=dict(orientation="h", y=1.1),
        **CHART_LAYOUT,
    )
    return fig


def crime_type_chart(df: pd.DataFrame) -> go.Figure:
    counts = df["primary_type"].value_counts().reset_index()
    counts.columns = ["Crime Type", "Count"]
    fig = px.bar(
        counts, x="Count", y="Crime Type",
        orientation="h",
        title="🔎 Crimes by Type — Assam",
        color="Count",
        color_continuous_scale=["#1E3A5F", PRIMARY],
        labels={"Count": "Number of Incidents"},
    )
    fig.update_layout(**CHART_LAYOUT)
    fig.update_layout(coloraxis_showscale=False,
                      yaxis=dict(autorange="reversed", gridcolor=GRID))
    return fig


def heatmap_chart(df: pd.DataFrame) -> go.Figure:
    DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    pivot = (
        df.groupby(["day_of_week", "hour"])
          .size()
          .reset_index(name="count")
          .pivot(index="day_of_week", columns="hour", values="count")
          .reindex(DAY_ORDER)
          .fillna(0)
    )
    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=[f"{h:02d}:00" for h in pivot.columns],
        y=pivot.index.tolist(),
        colorscale=[[0, CARD_BG], [0.5, "#7F1D1D"], [1, PRIMARY]],
        hovertemplate="Day: %{y}<br>Hour: %{x}<br>Crimes: %{z}<extra></extra>",
    ))
    fig.update_layout(
        title="🕐 Crime Heatmap — Hour of Day vs Day of Week",
        xaxis_title="Hour", yaxis_title="",
        **CHART_LAYOUT,
    )
    return fig


def monthly_trend_chart(df: pd.DataFrame) -> go.Figure:
    monthly = df.groupby("month").size().reset_index(name="Crimes")
    fig = px.bar(
        monthly, x="month", y="Crimes",
        title="📅 Monthly Crime Volume — Assam",
        color="Crimes",
        color_continuous_scale=["#1E3A5F", PRIMARY],
    )
    fig.update_layout(**CHART_LAYOUT, coloraxis_showscale=False,
                      xaxis_tickangle=-45)
    return fig


def arrest_rate_chart(df: pd.DataFrame) -> go.Figure:
    if "arrest" not in df.columns:
        return go.Figure()
    counts = df["arrest"].value_counts().reset_index()
    counts.columns = ["Arrested", "Count"]
    counts["Arrested"] = counts["Arrested"].map({True: "Arrested", False: "Not Arrested"})
    fig = px.pie(
        counts, names="Arrested", values="Count",
        title="⚖️ Arrest Rate",
        color_discrete_sequence=[PRIMARY, SECONDARY],
        hole=0.5,
    )
    fig.update_layout(paper_bgcolor=BG, font=dict(color=TEXT),
                      margin=dict(l=10, r=10, t=40, b=10))
    return fig


def district_chart(df: pd.DataFrame) -> go.Figure:
    """Top 15 districts by crime volume — Assam specific chart."""
    counts = (
        df["district"].value_counts()
          .head(15)
          .reset_index()
    )
    counts.columns = ["District", "Count"]
    fig = px.bar(
        counts, x="Count", y="District",
        orientation="h",
        title="🗺️ Top 15 Districts by Crime Volume",
        color="Count",
        color_continuous_scale=["#1E3A5F", PRIMARY],
        labels={"Count": "Number of Incidents"},
    )
    fig.update_layout(**CHART_LAYOUT)
    fig.update_layout(coloraxis_showscale=False,
                      yaxis=dict(autorange="reversed", gridcolor=GRID))
    return fig


def prophet_components_chart(model, forecast: pd.DataFrame) -> go.Figure:
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=("Overall Trend", "Weekly Seasonality"),
    )
    fig.add_trace(
        go.Scatter(x=forecast["ds"], y=forecast["trend"],
                   mode="lines", line=dict(color=PRIMARY, width=2), name="Trend"),
        row=1, col=1,
    )
    weekly = forecast[["ds", "weekly"]].copy()
    weekly["dow"] = weekly["ds"].dt.day_name()
    avg_weekly = weekly.groupby("dow")["weekly"].mean().reindex(
        ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    )
    fig.add_trace(
        go.Bar(x=avg_weekly.index, y=avg_weekly.values,
               marker_color=SECONDARY, name="Weekly Effect"),
        row=1, col=2,
    )
    fig.update_layout(
        title="📊 Prophet Model Components — Assam",
        showlegend=False,
        **CHART_LAYOUT,
    )
    fig.update_xaxes(gridcolor=GRID)
    fig.update_yaxes(gridcolor=GRID)
    return fig
