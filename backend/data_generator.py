import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Configuration for the three towns
SITES = {
    "Somnath": {
        "base_daily_visitors": 15000,
        "weekend_multiplier": 1.5,
        "peak_season_months": [11, 12, 1, 2], # Nov-Feb
        "peak_multiplier": 1.3,
        "events": {
            "Maha Shivaratri": {"date": "2024-03-08", "multiplier": 5.0, "duration_days": 2},
            "Shravan Month": {"start": "2024-08-05", "end": "2024-09-03", "multiplier": 2.0}
        }
    },
    "Ambaji": {
        "base_daily_visitors": 12000,
        "weekend_multiplier": 1.8,
        "peak_season_months": [9, 10], # Around Navratri/Bhadarvi
        "peak_multiplier": 1.4,
        "events": {
            "Bhadarvi Purnima": {"date": "2024-09-17", "multiplier": 8.0, "duration_days": 5},
            "Navratri": {"start": "2024-10-03", "end": "2024-10-12", "multiplier": 3.0}
        }
    },
    "Dwarka": {
        "base_daily_visitors": 10000,
        "weekend_multiplier": 1.4,
        "peak_season_months": [5, 10, 11], # May (Vacation) + Diwali
        "peak_multiplier": 1.5,
        "events": {
            "Janmashtami": {"date": "2024-08-26", "multiplier": 6.0, "duration_days": 2},
            "Diwali": {"date": "2024-11-01", "multiplier": 2.5, "duration_days": 5}
        }
    }
}

NODES = ["Main Gate", "North Gate", "Parking Lot A", "Precinct Center"]

def generate_synthetic_data(start_date, days=365):
    data = []
    start = datetime.strptime(start_date, "%Y-%m-%d")
    
    for day_offset in range(days):
        current_date = start + timedelta(days=day_offset)
        day_of_week = current_date.weekday() # 0=Mon, 6=Sun
        month = current_date.month
        is_weekend = day_of_week >= 5
        
        for site, config in SITES.items():
            # Base calculation
            daily_volume = config["base_daily_visitors"]
            
            # Seasonality
            if month in config["peak_season_months"]:
                daily_volume *= config["peak_multiplier"]
            
            if is_weekend:
                daily_volume *= config["weekend_multiplier"]
                
            # Event injection
            event_multiplier = 1.0
            event_name = "None"
            
            for evt_name, evt_data in config["events"].items():
                if "date" in evt_data:
                    evt_date = datetime.strptime(evt_data["date"], "%Y-%m-%d")
                    duration = evt_data.get("duration_days", 1)
                    if 0 <= (current_date - evt_date).days < duration:
                        event_multiplier = max(event_multiplier, evt_data["multiplier"])
                        event_name = evt_name
                elif "start" in evt_data:
                    s = datetime.strptime(evt_data["start"], "%Y-%m-%d")
                    e = datetime.strptime(evt_data["end"], "%Y-%m-%d")
                    if s <= current_date <= e:
                        event_multiplier = max(event_multiplier, evt_data["multiplier"])
                        event_name = evt_name
            
            daily_volume *= event_multiplier
            
            # Add some random noise
            daily_volume = int(daily_volume * random.uniform(0.9, 1.1))
            
            # Distribute across hours (simple bell curve approximation for day, lower at night)
            for hour in range(24):
                # Hourly profile: Peak around 10am-12pm and 5pm-8pm
                if 6 <= hour <= 22:
                    if 9 <= hour <= 12 or 17 <= hour <= 20:
                        hourly_factor = 0.08 # Peak hours
                    else:
                        hourly_factor = 0.05 # Normal day hours
                else:
                    hourly_factor = 0.01 # Night hours
                
                hourly_count = int(daily_volume * hourly_factor * random.uniform(0.8, 1.2))
                
                # Distribute across nodes
                for node in NODES:
                    # Main gate gets most traffic
                    if node == "Main Gate":
                        node_factor = 0.5
                    elif node == "Precinct Center":
                        node_factor = 0.3
                    else:
                        node_factor = 0.1
                    
                    count = int(hourly_count * node_factor * random.uniform(0.9, 1.1))
                    
                    data.append({
                        "timestamp": current_date.replace(hour=hour, minute=0, second=0).isoformat(),
                        "site_id": site,
                        "node_id": node,
                        "count": count,
                        "event_name": event_name,
                        "is_weekend": is_weekend,
                        "temperature": random.uniform(25, 35) if 9 <= hour <= 18 else random.uniform(20, 25)
                    })
                    
    return pd.DataFrame(data)

if __name__ == "__main__":
    print("Generating synthetic data...")
    df = generate_synthetic_data("2024-01-01", days=365)
    output_path = "data/synthetic_crowd_data.csv"
    df.to_csv(output_path, index=False)
    print(f"Data generated at {output_path}. Total rows: {len(df)}")
    print(df.head())
