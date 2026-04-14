#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
energy_ecosystem_final_2026.py
FINAL REFACTORED VERSION: 
- Traditional + Renewables + Macro Indicators
- Professional Terminal Table Output
- Automated Email with Embedded Charts (CID)
- PostgreSQL & Spark Integration
"""

import yfinance as yf
import pandas as pd
import numpy as np
import os
import smtplib
import logging
import sqlalchemy as sa
import warnings
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from sqlalchemy import text
from pyspark.sql import SparkSession
import plotly.express as px

# Silence logs for a cleaner terminal experience
warnings.filterwarnings("ignore", category=DeprecationWarning)
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-5s | %(message)s")

# ====================== 1. GLOBAL CONFIGURATION ======================
# --- Email Settings ---
RECIPIENT_LIST = ["90.karim@gmail.com", "karimali900@yahoo.ca"]
EMAIL_FROM = "90.karim@gmail.com"
# It is recommended to set this as an environment variable for security
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "werp ujkh ldjjlyn y zazr") 
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

# --- Assets & Categories ---
CATEGORIES = {
    "Traditional": ["CL=F", "BZ=F", "NG=F", "2222.SR", "XLE"],
    "Renewables": ["ICLN", "TAN", "FAN", "LIT", "QCLN"],
    "Macro/Nuclear": ["HG=F", "URA", "OVX"]
}

ALL_TICKERS = [t for cat in CATEGORIES.values() for t in cat]

TICKER_NAMES = {
    "CL=F": "WTI Crude Oil", 
    "BZ=F": "Brent Crude Oil", 
    "NG=F": "Natural Gas",
    "2222.SR": "Saudi Aramco", 
    "XLE": "Energy Sector ETF", 
    "ICLN": "Global Clean Energy",
    "TAN": "Solar ETF", 
    "FAN": "Wind Energy", 
    "LIT": "Lithium/Batteries",
    "QCLN": "Green Energy Tech", 
    "HG=F": "Copper (Doctor Copper)", 
    "URA": "Uranium/Nuclear", 
    "OVX": "Oil Volatility Index"
}

OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ====================== 2. DATABASE & DATA PROCESSING ======================
class DatabaseManager:
    def __init__(self):
        password = os.getenv("DB_PASSWORD", "karim")
        self.engine = sa.create_engine(f"postgresql://postgres:{password}@localhost:5432/stocks_2026")
        self._create_table()

    def _create_table(self):
        with self.engine.connect() as conn:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS energy_history (
                    ticker TEXT, datetime TIMESTAMP, open FLOAT, 
                    high FLOAT, low FLOAT, close FLOAT, volume BIGINT,
                    PRIMARY KEY (ticker, datetime)
                )"""))
            conn.commit()

    def load_to_db(self, df):
        try:
            df_db = df.copy()
            df_db.columns = [c.lower() for c in df_db.columns]
            df_db = df_db[['ticker', 'datetime', 'open', 'high', 'low', 'close', 'volume']]
            df_db["datetime"] = pd.to_datetime(df_db["datetime"]).dt.tz_localize(None)
            df_db.to_sql("energy_history", self.engine, if_exists="append", index=False, method="multi")
            logging.info(f"✅ Database updated with {len(df_db)} records.")
        except Exception as e: 
            logging.error(f"DB Load Error: {e}")

# ====================== 3. REPORTING & COMMUNICATION ======================
class EnergyReporter:
    def __init__(self, df):
        self.df = df
        self.chart_paths = []
        self.summary_html = ""

    def process_terminal_output(self):
        """Prints a professional table to the console."""
        print("\n" + "═"*95)
        print(f" 📊 GLOBAL ENERGY ECOSYSTEM SNAPSHOT - {datetime.now():%Y-%m-%d %H:%M}")
        print("═"*95)
        
        latest = self.df.sort_values('Datetime').groupby('Ticker').last().reset_index()
        latest['Name'] = latest['Ticker'].map(TICKER_NAMES)
        
        display_df = latest[['Name', 'Ticker', 'Close', 'Volume']]
        print(display_df.to_string(index=False, justify='left'))
        print("═"*95 + "\n")
        
        # Store HTML version for the email
        self.summary_html = display_df.to_html(index=False, border=0, classes='table')

    def generate_visuals(self):
        """Generates line charts for every ticker."""
        for ticker in sorted(self.df["Ticker"].unique()):
            df_t = self.df[self.df["Ticker"] == ticker].copy().sort_values("Datetime")
            
            fig = px.line(
                df_t, x="Datetime", y="Close", 
                title=f"{TICKER_NAMES.get(ticker, ticker)} ({ticker}) - 30 Day Trend",
                template="plotly_dark", 
                color_discrete_sequence=['#f39c12']
            )
            fig.update_layout(hovermode="x unified")
            
            path = os.path.join(OUTPUT_DIR, f"{ticker}_chart.png")
            fig.write_image(path)
            self.chart_paths.append((ticker, path))

    def send_email_report(self):
        if not EMAIL_PASSWORD:
            logging.warning("Skipping email: No password provided.")
            return

        # Use "related" for embedding images directly in the body
        msg = MIMEMultipart("related")
        msg["Subject"] = f"🌍 Market Report: {datetime.now():%Y-%m-%d %H:%M}"
        msg["From"] = EMAIL_FROM
        msg["To"] = ", ".join(RECIPIENT_LIST)

        # Create HTML Body
        charts_section = ""
        for ticker, _ in self.chart_paths:
            charts_section += f"""
            <div style="margin-bottom: 40px;">
                <h3 style="color: #2962ff; border-bottom: 1px solid #ddd;">{TICKER_NAMES.get(ticker, ticker)}</h3>
                <img src="cid:{ticker}" style="max-width: 100%; height: auto; border-radius: 8px;">
            </div>"""

        html_content = f"""
        <html>
        <body style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; color: #333;">
            <h1 style="color: #f39c12;">Energy Ecosystem Intelligence Report</h1>
            <p>Below is the latest market data snapshot and trend analysis.</p>
            <div style="background: #f9f9f9; padding: 15px; border-radius: 10px;">
                {self.summary_html}
            </div>
            <hr style="border: 0; border-top: 1px solid #eee; margin: 20px 0;">
            {charts_section}
            <p style="font-size: 0.8em; color: #888;">Automated Report System 2026</p>
        </body>
        </html>
        """
        msg.attach(MIMEText(html_content, "html"))

        # Attach image files and link them to CIDs
        for ticker, path in self.chart_paths:
            if os.path.exists(path):
                with open(path, "rb") as f:
                    img = MIMEImage(f.read())
                    img.add_header("Content-ID", f"<{ticker}>")
                    img.add_header("Content-Disposition", "inline", filename=os.path.basename(path))
                    msg.attach(img)

        try:
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls()
                server.login(EMAIL_FROM, EMAIL_PASSWORD)
                server.send_message(msg)
            logging.info(f"✅ Report successfully dispatched to {len(RECIPIENT_LIST)} recipients.")
        except Exception as e:
            logging.error(f"Critical Email Error: {e}")

# ====================== 4. MAIN PIPELINE EXECUTION ======================
def run_energy_ecosystem():
    # Initialize Spark for potential large-scale processing
    spark = SparkSession.builder.appName("EnergyEcosystem").master("local[*]").getOrCreate()
    db = DatabaseManager()
    
    logging.info("📥 Fetching Market Data from Yahoo Finance...")
    dfs = []
    for ticker in ALL_TICKERS:
        try:
            data = yf.download(ticker, period="1mo", interval="1h", progress=False)
            if not data.empty:
                data = data.reset_index()
                # Handle Multi-Index columns if present
                if isinstance(data.columns, pd.MultiIndex):
                    data.columns = [c[0] for c in data.columns]
                
                data = data.rename(columns={'Date': 'Datetime'})
                data["Ticker"] = ticker
                dfs.append(data)
        except Exception as e:
            logging.error(f"Failed to fetch {ticker}: {e}")

    if not dfs:
        logging.error("No data collected. Exiting.")
        return

    full_df = pd.concat(dfs, ignore_index=True)
    
    # 1. Save to Database
    db.load_to_db(full_df)
    
    # 2. Generate Reports
    reporter = EnergyReporter(full_df)
    reporter.process_terminal_output()
    
    logging.info("🎨 Generating visual trend charts...")
    reporter.generate_visuals()
    
    # 3. Dispatch Email
    reporter.send_email_report()
    
    logging.info("🏁 Pipeline Execution Complete.")

if __name__ == "__main__":
    run_energy_ecosystem()
