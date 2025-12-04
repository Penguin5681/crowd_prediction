from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
import sys
import os

# Add project root to path to ensure imports work
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.forecasting.baseline_model import CrowdForecaster

app = FastAPI(title="Crowd Prediction API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize and load model on startup
forecaster = CrowdForecaster()
try:
    forecaster.load_models()
    print("Models loaded successfully.")
except Exception as e:
    print(f"Warning: Could not load models. Make sure to train them first. Error: {e}")

@app.get("/")
def read_root():
    return {"message": "Crowd Prediction System API is running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/predict/slots")
def get_crowd_slots(site_id: str, node_id: str):
    """
    Returns crowd predictions for specific 2-hour time slots for the next 24 hours.
    """
    if not forecaster.models:
        try:
            forecaster.load_models()
        except:
            raise HTTPException(status_code=503, detail="Models not loaded or trained yet.")

    try:
        # Get hourly forecast for the next 24 hours
        # The predict method returns a DataFrame with 'ds' (timestamp) and 'yhat' (prediction)
        forecast_df = forecaster.predict(site_id, node_id, hours=24)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Define the requested time slots
    time_slots = [
        ("06:00 AM - 08:00 AM", 6, 8),
        ("08:00 AM - 10:00 AM", 8, 10),
        ("10:00 AM - 12:00 PM", 10, 12),
        ("12:00 PM - 02:00 PM", 12, 14),
        ("02:00 PM - 04:00 PM", 14, 16),
        ("04:00 PM - 06:00 PM", 16, 18)
    ]

    response = {
        "site_id": site_id,
        "node_id": node_id,
        "date": str(forecast_df['ds'].iloc[0].date()), # Date of the forecast
        "slots": {}
    }

    for label, start_hour, end_hour in time_slots:
        # Filter data for this specific hour range
        # We look at hours >= start and < end
        mask = (forecast_df['ds'].dt.hour >= start_hour) & (forecast_df['ds'].dt.hour < end_hour)
        slot_data = forecast_df[mask]

        if not slot_data.empty:
            # We take the average predicted count for the slot
            avg_count = int(slot_data['yhat'].mean())
            response["slots"][label] = avg_count
        else:
            response["slots"][label] = 0

    return response
