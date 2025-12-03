import pandas as pd
import os

DATA_PATH = "data/synthetic_crowd_data.csv"

def load_synthetic_data():
    """Loads the synthetic crowd data from CSV."""
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"Data file not found at {DATA_PATH}")
    
    df = pd.read_csv(DATA_PATH)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

def get_latest_data(site_id: str = None):
    """Returns the latest data points, optionally filtered by site."""
    df = load_synthetic_data()
    if site_id:
        df = df[df['site_id'] == site_id]
    return df.tail(100).to_dict(orient="records")
