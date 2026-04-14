# 🌍 Global Energy Ecosystem Intelligence Report

An automated Python-based data pipeline that tracks, analyzes, and reports on the global energy market. This tool bridges the gap between traditional energy (Oil/Gas) and the evolving renewable sector (Solar/Wind/Nuclear).

## 🚀 Key Features
* **Multi-Sector Tracking:** Monitors WTI/Brent Crude, Natural Gas, and Saudi Aramco alongside Clean Energy ETFs (ICLN, TAN, FAN).
* **Automated Reporting:** Generates professional terminal tables and sends HTML-formatted emails with embedded trend charts.
* **Scalable Architecture:** Built with **PostgreSQL** for historical data storage and **PySpark** for large-scale data processing.
* **Visual Analytics:** Automatically generates 30-day trend line charts using **Plotly**.

## 🛠️ Tech Stack
* **Language:** Python 3.8+
* **Data Source:** Yahoo Finance API (`yfinance`)
* **Database:** PostgreSQL (via SQLAlchemy)
* **Engine:** Apache Spark (PySpark)
* **Visuals:** Plotly

## 📦 Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/your-username/energy-ecosystem.git](https://github.com/your-username/energy-ecosystem.git)
   cd energy-ecosystem
   pip install -r requirements.txt
   python energy_full_best1_interactive_v2026.py
