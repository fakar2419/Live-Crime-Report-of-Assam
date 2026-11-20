import pandas as pd
import streamlit as st
from prophet import Prophet


@st.cache_data(ttl=3600, show_spinner=False)
def prepare_prophet_df(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate filtered data into daily crime counts for Prophet."""
    daily = (
        df.groupby("date_only")
          .size()
          .reset_index(name="y")
    )
    daily.columns = ["ds", "y"]
    daily["ds"] = pd.to_datetime(daily["ds"])
    return daily.sort_values("ds").reset_index(drop=True)


def train_and_forecast(daily_df: pd.DataFrame, periods: int = 90):
    """
    Train a Prophet model and return (model, forecast_df).

    Parameters
    ----------
    daily_df : pd.DataFrame  — columns: ds, y
    periods  : int           — days to forecast into the future
    """
    if len(daily_df) < 30:
        st.warning("⚠️ Not enough data points for forecasting (need at least 30 days).")
        return None, None

    model = Prophet(
        yearly_seasonality=True,
        weekly_seasonality=True,
        daily_seasonality=False,
        changepoint_prior_scale=0.05,   # controls flexibility of trend
        seasonality_prior_scale=10,
    )

    model.fit(daily_df)

    future   = model.make_future_dataframe(periods=periods, freq="D")
    forecast = model.predict(future)

    return model, forecast


def get_forecast_metrics(daily_df: pd.DataFrame, forecast: pd.DataFrame) -> dict:
    """Extract key numbers to display as KPI cards."""
    last_actual = daily_df["y"].iloc[-1]

    # Predicted value for last actual date
    last_ds       = daily_df["ds"].iloc[-1]
    future_rows   = forecast[forecast["ds"] > last_ds].head(30)
    avg_next_30   = round(future_rows["yhat"].mean(), 1)
    predicted_peak = forecast[forecast["ds"] > last_ds]["yhat"].max()
    predicted_peak_date = forecast.loc[
        forecast["ds"] > last_ds, ["ds", "yhat"]
    ].sort_values("yhat", ascending=False).iloc[0]["ds"].strftime("%b %d, %Y")

    return {
        "last_actual":        int(last_actual),
        "avg_next_30":        avg_next_30,
        "predicted_peak":     round(predicted_peak, 1),
        "predicted_peak_date": predicted_peak_date,
    }
