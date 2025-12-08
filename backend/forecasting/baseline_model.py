import pandas as pd
from prophet import Prophet
import joblib
import os

MODEL_DIR = "backend/models"
os.makedirs(MODEL_DIR, exist_ok=True)

class CrowdForecaster:
    def __init__(self):
        self.models = {}

    def train(self, df: pd.DataFrame):
        """
        Trains a Prophet model for each site and node.
        df expected columns: timestamp, site_id, node_id, count, event_name
        """
        # Group by site and node
        groups = df.groupby(['site_id', 'node_id'])
        
        for (site, node), group in groups:
            print(f"Training model for {site} - {node}...")
            
            # Prepare data for Prophet
            # Prophet expects 'ds' and 'y'
            train_df = group[['timestamp', 'count', 'event_name']].rename(columns={'timestamp': 'ds', 'count': 'y'})
            
            # Initialize Prophet with seasonality
            m = Prophet(daily_seasonality=True, weekly_seasonality=True, yearly_seasonality=True)
            
            # Add holidays/events
            # We treat any non-None event as a holiday
            events = train_df[train_df['event_name'] != 'None'][['ds', 'event_name']].rename(columns={'event_name': 'holiday'})
            if not events.empty:
                m.add_country_holidays(country_name='IN') # Add Indian holidays
                # For custom events, we can pass them as a dataframe
                # But Prophet's holiday interface is a bit specific. 
                # For MVP, let's just rely on the built-in seasonality and maybe add regressors later if needed.
                # Actually, let's add the custom events as a regressor or holiday df
                pass 

            m.fit(train_df)
            
            model_key = f"{site}_{node}"
            self.models[model_key] = m
            
        self.save_models()

    def predict(self, site_id, node_id, date=None, hours=24):
        model_key = f"{site_id}_{node_id}"
        if model_key not in self.models:
            raise ValueError(f"No model found for {model_key}")
        
        m = self.models[model_key]
        
        if date:
            # Predict for a specific date (00:00 to 23:00)
            # Ensure date is in datetime format
            start_dt = pd.to_datetime(date).replace(hour=0, minute=0, second=0, microsecond=0)
            future_dates = pd.date_range(start=start_dt, periods=24, freq='H')
            future = pd.DataFrame({'ds': future_dates})
            forecast = m.predict(future)
            return forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]
        else:
            future = m.make_future_dataframe(periods=hours, freq='H')
            forecast = m.predict(future)
            
            # Return relevant columns
            return forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].tail(hours)

    def save_models(self):
        joblib.dump(self.models, os.path.join(MODEL_DIR, "prophet_models.pkl"))

    def load_models(self):
        path = os.path.join(MODEL_DIR, "prophet_models.pkl")
        if os.path.exists(path):
            self.models = joblib.load(path)
        else:
            print("No trained models found.")

if __name__ == "__main__":
    # Test training
    from backend.data_ingestion import load_synthetic_data
    df = load_synthetic_data()
    forecaster = CrowdForecaster()
    forecaster.train(df)
    print("Training complete.")
