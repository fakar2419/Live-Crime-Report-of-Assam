# CrimeScope Assam 🚨

CrimeScope Assam is an interactive, real-time analytics dashboard designed to monitor and forecast crime patterns across all 35 districts of Assam, India. Built with Python, Streamlit, and Prophet, it processes and visualizes data mimicking National Crime Records Bureau (NCRB) statistical patterns (~90,000 IPC cognizable crimes/year). The application provides deep-dive analytical breakdowns of crime types, geographic hotspots, and arrest rates, along with a built-in time-series forecasting model predicting crime volumes 30 to 180 days into the future.

## Features

- 📈 **Daily Crime Trend Chart**: Historical daily trend tracking.
- 🔮 **Prophet-based Forecasting**: 30–180 day predictive crime modeling.
- 🗺️ **District Breakdown**: All 35 Assam districts covered with tabular and chart views.
- 🔎 **Crime Type Breakdown**: Theft, Assault, Burglary, Robbery, Dacoity, Kidnapping, Murder, Drug Offence, Cyber Crime.
- 📊 **Analytics**: Hour × Day heatmap, monthly volume analysis, and arrest rate tracking.
- 🌙 **Dark Theme UI**: Clean, high-contrast dark dashboard.

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Data Source

Synthetic data generated from NCRB (National Crime Records Bureau) 2022-2023 Assam statistics. No internet connection required.

## Districts Covered

All 35 districts of Assam including Kamrup Metro, Nagaon, Sonitpur, Cachar, Dibrugarh, Barpeta, Dhubri, Tinsukia, Jorhat, and 26 more.
