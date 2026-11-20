"""
data/fetcher.py
---------------
Generates realistic Assam crime data based on NCRB 2022-2023 statistics.
No internet connection required — all data is generated locally.
"""

import pandas as pd
import numpy as np
import streamlit as st

# ── Assam's 35 districts ──────────────────────────────────────────────────────
ASSAM_DISTRICTS = [
    "Baksa", "Barpeta", "Biswanath", "Bongaigaon", "Cachar",
    "Charaideo", "Chirang", "Darrang", "Dhemaji", "Dhubri",
    "Dibrugarh", "Dima Hasao", "Goalpara", "Golaghat", "Hailakandi",
    "Hojai", "Jorhat", "Kamrup Metro", "Kamrup Rural", "Karbi Anglong",
    "Karbi Anglong West", "Karimganj", "Kokrajhar", "Lakhimpur", "Majuli",
    "Morigaon", "Nagaon", "Nalbari", "Sivasagar", "Sonitpur",
    "South Salmara", "Tinsukia", "Udalguri", "Bajali", "Tamulpur",
]

CRIME_TYPE_MAP = {
    "THEFT":          "Theft",
    "HURT/ASSAULT":   "Hurt / Assault",
    "BURGLARY":       "Burglary",
    "ROBBERY":        "Robbery",
    "DACOITY":        "Dacoity",
    "KIDNAPPING":     "Kidnapping",
    "MURDER":         "Murder",
    "DRUG OFFENCE":   "Drug Offence",
    "CYBER CRIME":    "Cyber Crime",
    "OTHER IPC":      "Other IPC",
}

CRIME_WEIGHTS = {
    "THEFT":          0.28,
    "HURT/ASSAULT":   0.22,
    "BURGLARY":       0.10,
    "ROBBERY":        0.06,
    "DACOITY":        0.02,
    "KIDNAPPING":     0.07,
    "MURDER":         0.03,
    "DRUG OFFENCE":   0.09,
    "CYBER CRIME":    0.05,
    "OTHER IPC":      0.08,
}

DISTRICT_WEIGHTS = {
    "Kamrup Metro":       0.14,
    "Nagaon":             0.07,
    "Sonitpur":           0.06,
    "Cachar":             0.06,
    "Dibrugarh":          0.05,
    "Barpeta":            0.05,
    "Dhubri":             0.05,
    "Tinsukia":           0.04,
    "Karbi Anglong":      0.04,
    "Jorhat":             0.04,
    "Goalpara":           0.03,
    "Lakhimpur":          0.03,
    "Sivasagar":          0.03,
    "Hojai":              0.03,
    "Nalbari":            0.02,
    "Morigaon":           0.02,
    "Karimganj":          0.02,
    "Hailakandi":         0.02,
    "Golaghat":           0.02,
    "Kamrup Rural":       0.02,
    "Darrang":            0.02,
    "Kokrajhar":          0.02,
    "Udalguri":           0.01,
    "Baksa":              0.01,
    "Bongaigaon":         0.01,
    "Dhemaji":            0.01,
    "Biswanath":          0.01,
    "Chirang":            0.01,
    "Dima Hasao":         0.01,
    "Charaideo":          0.01,
    "Majuli":             0.005,
    "South Salmara":      0.005,
    "Bajali":             0.005,
    "Tamulpur":           0.005,
    "Karbi Anglong West": 0.005,
}

LOCATION_DESCRIPTIONS = [
    "Road / Street", "Residence", "Market / Shop", "Forest Area",
    "Agricultural Land", "School / College", "Bank / ATM",
    "Bus Stand / Railway Station", "Public Place", "Other"
]

ARREST_RATES = {
    "THEFT":         0.22,
    "HURT/ASSAULT":  0.55,
    "BURGLARY":      0.18,
    "ROBBERY":       0.30,
    "DACOITY":       0.40,
    "KIDNAPPING":    0.50,
    "MURDER":        0.72,
    "DRUG OFFENCE":  0.68,
    "CYBER CRIME":   0.12,
    "OTHER IPC":     0.35,
}


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_crime_data(year: int = 2023, limit: int = 50000) -> pd.DataFrame:
    """
    Generate realistic Assam crime data for the given year.
    Based on NCRB 2022-2023 Assam statistics (~90,000 cognizable crimes/year).
    """
    rng = np.random.default_rng(seed=42)
    n_records = min(limit, 90_000)

    import datetime
    current_date = pd.Timestamp(datetime.datetime.now().date())
    
    start = pd.Timestamp(f"{year}-01-01")
    if pd.Timestamp(start) > current_date:
        start = pd.Timestamp(f"{current_date.year}-01-01")
        
    if year >= current_date.year:
        end = current_date
    else:
        end = pd.Timestamp(f"{year}-12-31")

    # Weekly + monthly seasonality weights
    day_weights   = [1.0, 1.05, 1.1, 1.1, 1.15, 0.95, 0.85]
    month_weights = [1.15, 0.90, 0.95, 1.00, 1.00, 0.95,
                     0.90, 0.90, 1.00, 1.10, 1.05, 1.10]

    dates = pd.date_range(start, end, freq="D")
    w = np.array([day_weights[d.weekday()] * month_weights[d.month - 1] for d in dates])
    w /= w.sum()
    chosen_days = rng.choice(len(dates), size=n_records, p=w)
    base_dates  = dates[chosen_days]
    hours   = rng.integers(0, 24, size=n_records)
    minutes = rng.integers(0, 60, size=n_records)
    timestamps = [
        pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=int(h), minute=int(m))
        for d, h, m in zip(base_dates, hours, minutes)
    ]

    crime_keys  = list(CRIME_WEIGHTS.keys())
    crime_probs = np.array([CRIME_WEIGHTS[c] for c in crime_keys])
    crime_probs /= crime_probs.sum()
    primary_types = rng.choice(crime_keys, size=n_records, p=crime_probs)

    dist_keys  = list(DISTRICT_WEIGHTS.keys())
    dist_probs = np.array([DISTRICT_WEIGHTS[d] for d in dist_keys])
    dist_probs /= dist_probs.sum()
    districts = rng.choice(dist_keys, size=n_records, p=dist_probs)

    arrest_probs = np.array([ARREST_RATES[c] for c in primary_types])
    arrests = rng.random(size=n_records) < arrest_probs

    locations = rng.choice(LOCATION_DESCRIPTIONS, size=n_records)

    df = pd.DataFrame({
        "date":                 timestamps,
        "primary_type":         primary_types,
        "description":          primary_types,
        "location_description": locations,
        "arrest":               arrests,
        "district":             districts,
    })

    df["date_only"]   = df["date"].dt.date
    df["hour"]        = df["date"].dt.hour
    df["day_of_week"] = df["date"].dt.day_name()
    df["month"]       = df["date"].dt.to_period("M").astype(str)
    df["primary_type"] = df["primary_type"].map(CRIME_TYPE_MAP)

    return df.sort_values("date", ascending=False).reset_index(drop=True)


def get_filter_options(df: pd.DataFrame) -> dict:
    return {
        "crime_types": sorted(df["primary_type"].dropna().unique().tolist()),
        "districts":   sorted(df["district"].dropna().unique().tolist()),
    }


def apply_filters(df, selected_types, selected_districts, date_range):
    start = pd.Timestamp(date_range[0])
    end   = pd.Timestamp(date_range[1])
    mask = (
        (df["date"] >= start) &
        (df["date"] <= end) &
        (df["primary_type"].isin(selected_types)) &
        (df["district"].isin(selected_districts))
    )
    return df[mask].reset_index(drop=True)
