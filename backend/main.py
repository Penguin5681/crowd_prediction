from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
import sys
import os
from typing import Optional, List, Dict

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

@app.get("/locations")
def get_locations():
    """
    Returns a list of available sites and nodes that have trained models.
    """
    if not forecaster.models:
        try:
            forecaster.load_models()
        except:
             return {"locations": []}
    
    locations = []
    for key in forecaster.models.keys():
        # Keys are stored as "{site}_{node}"
        # We attempt to split them. 
        # Known sites: Somnath, Dwarka, Ambaji (no underscores)
        parts = key.split('_', 1)
        if len(parts) == 2:
            locations.append({"site_id": parts[0], "node_id": parts[1]})
        else:
            locations.append({"id": key})
            
    return {"count": len(locations), "locations": locations}

@app.get("/predict/slots")
def get_crowd_slots(
    site_id: str, 
    node_id: str, 
    date: Optional[str] = Query(None, description="Date in YYYY-MM-DD format. If not provided, predicts for the next 24 hours.")
):
    """
    Returns crowd predictions aggregated into specific 2-hour time slots.
    """
    if not forecaster.models:
        try:
            forecaster.load_models()
        except:
            raise HTTPException(status_code=503, detail="Models not loaded or trained yet.")

    try:
        # Get hourly forecast
        forecast_df = forecaster.predict(site_id, node_id, date=date, hours=24)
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

    # Determine the date of the forecast for the response
    if not forecast_df.empty:
        forecast_date = str(forecast_df['ds'].iloc[0].date())
    else:
        forecast_date = date if date else "Unknown"

    response = {
        "site_id": site_id,
        "node_id": node_id,
        "date": forecast_date,
        "slots": {}
    }

    for label, start_hour, end_hour in time_slots:
        # Filter data for this specific hour range
        mask = (forecast_df['ds'].dt.hour >= start_hour) & (forecast_df['ds'].dt.hour < end_hour)
        slot_data = forecast_df[mask]

        if not slot_data.empty:
            avg_count = int(slot_data['yhat'].mean())
            response["slots"][label] = avg_count
        else:
            response["slots"][label] = 0

    return response

@app.get("/predict/hourly")
def get_hourly_forecast(
    site_id: str, 
    node_id: str, 
    date: Optional[str] = Query(None, description="Date in YYYY-MM-DD format. If not provided, predicts for the next 24 hours.")
):
    """
    Returns raw hourly crowd predictions.
    """
    if not forecaster.models:
        try:
            forecaster.load_models()
        except:
            raise HTTPException(status_code=503, detail="Models not loaded or trained yet.")

    try:
        forecast_df = forecaster.predict(site_id, node_id, date=date, hours=24)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    results = []
    for _, row in forecast_df.iterrows():
        results.append({
            "timestamp": str(row['ds']),
            "predicted_count": int(row['yhat']),
            "lower_bound": int(row['yhat_lower']),
            "upper_bound": int(row['yhat_upper'])
        })

    return {
        "site_id": site_id,
        "node_id": node_id,
        "count": len(results),
        "predictions": results
    }
