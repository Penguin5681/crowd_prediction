import pandas as pd
import os
import sys
from datetime import timedelta

# Add the project root to the python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.forecasting.baseline_model import CrowdForecaster
from backend.forecasting.short_term_model import ShortTermForecaster
from backend.data_ingestion import load_synthetic_data

OUTPUT_FILE = "data/forecast_output.csv"

def generate_csv_forecast(days=7):
    print("Loading data and models...")
    df = load_synthetic_data()
    
    # Initialize models
    prophet_model = CrowdForecaster()
    prophet_model.load_models()
    
    lstm_model = ShortTermForecaster()
    lstm_model.load_models()
    
    # Get all unique site/node combinations
    combinations = df[['site_id', 'node_id']].drop_duplicates().values
    
    all_forecasts = []
    
    print(f"Generating forecasts for {days} days...")
    
    for site, node in combinations:
        # 1. Long-term forecast (Prophet)
        # We predict for 24 * days hours
        hours = days * 24
        try:
            pf_forecast = prophet_model.predict(site, node, hours=hours)
            
            # 2. Short-term adjustment (LSTM) - Optional/Advanced
            # For this CSV export, we will primarily use the Prophet baseline 
            # as it handles the future horizon better than the short-term LSTM 
            # which is designed for "next hour" given "last 24 hours".
            # To properly use LSTM for 7 days, we'd need auto-regressive prediction 
            # which accumulates error. For a clean CSV report, Prophet is safer.
            
            # However, let's add the LSTM prediction for the *first* hour just to show we can.
            # (In a real system, we would blend them).
            
            # Format output
            pf_forecast['site_id'] = site
            pf_forecast['node_id'] = node
            pf_forecast = pf_forecast.rename(columns={
                'ds': 'timestamp', 
                'yhat': 'predicted_count',
                'yhat_lower': 'predicted_min',
                'yhat_upper': 'predicted_max'
            })
            
            # Ensure non-negative
            pf_forecast['predicted_count'] = pf_forecast['predicted_count'].clip(lower=0).astype(int)
            pf_forecast['predicted_min'] = pf_forecast['predicted_min'].clip(lower=0).astype(int)
            pf_forecast['predicted_max'] = pf_forecast['predicted_max'].clip(lower=0).astype(int)
            
            all_forecasts.append(pf_forecast[['timestamp', 'site_id', 'node_id', 'predicted_count', 'predicted_min', 'predicted_max']])
            
        except Exception as e:
            print(f"Error forecasting for {site}-{node}: {e}")
            continue

    if all_forecasts:
        final_df = pd.concat(all_forecasts)
        final_df.to_csv(OUTPUT_FILE, index=False)
        print(f"Forecast saved to {OUTPUT_FILE}")
        print(final_df.head())
    else:
        print("No forecasts generated.")

if __name__ == "__main__":
    generate_csv_forecast(days=7)
