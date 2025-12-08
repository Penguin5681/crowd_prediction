import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Configuration for the sites
SITES = {
    "somnath-temple": {
        "base_daily_visitors": 18000,
        "weekend_multiplier": 1.6,
        "peak_season_months": [11, 12, 1, 2], # Winter + Holidays
        "peak_multiplier": 1.4,
        "nodes": ["Main Gate (Digvijay Dwar)", "Sea View Walkway", "Parking Lot A", "Temple Plaza", "Cloak Room Queue"],
        "node_weights": [0.4, 0.2, 0.15, 0.15, 0.1],
        "events": {
            "Maha Shivaratri": {"date": "2025-02-26", "multiplier": 5.0, "duration_days": 2},
            "Shravan Month": {"start": "2025-07-26", "end": "2025-08-23", "multiplier": 2.5},
            "Kartik Purnima": {"date": "2025-11-05", "multiplier": 3.0, "duration_days": 3}
        }
    },
    "dwarkadhish-temple": {
        "base_daily_visitors": 15000,
        "weekend_multiplier": 1.5,
        "peak_season_months": [5, 10, 11], # Vacation + Diwali
        "peak_multiplier": 1.5,
        "nodes": ["Moksha Dwar (Entry)", "Swarga Dwar (Exit)", "Gomti Ghat", "Sudama Setu", "Parking Area"],
        "node_weights": [0.35, 0.3, 0.15, 0.1, 0.1],
        "events": {
            "Janmashtami": {"date": "2025-08-16", "multiplier": 6.0, "duration_days": 2},
            "Diwali": {"date": "2025-10-20", "multiplier": 2.5, "duration_days": 5},
            "Holi": {"date": "2025-03-14", "multiplier": 2.0, "duration_days": 1}
        }
    },
    "nageshwar-jyotirlinga": {
        "base_daily_visitors": 8000,
        "weekend_multiplier": 1.4,
        "peak_season_months": [11, 12, 1, 2],
        "peak_multiplier": 1.3,
        "nodes": ["Main Entrance", "Darshan Queue", "Parking", "Shiv Statue View Point"],
        "node_weights": [0.4, 0.3, 0.1, 0.2],
        "events": {
            "Maha Shivaratri": {"date": "2025-02-26", "multiplier": 4.0, "duration_days": 1},
            "Shravan Mondays": {"start": "2025-07-26", "end": "2025-08-23", "multiplier": 2.0}
        }
    },
    "ambaji-temple": {
        "base_daily_visitors": 14000,
        "weekend_multiplier": 1.8,
        "peak_season_months": [9, 10], # Bhadarvi
        "peak_multiplier": 1.4,
        "nodes": ["Shakti Dwar", "Gabbar Parvat Entry", "Parking Complex", "Temple Square"],
        "node_weights": [0.35, 0.25, 0.15, 0.15, 0.1],
        "events": {
            "Bhadarvi Purnima": {"date": "2025-09-07", "multiplier": 8.0, "duration_days": 5},
            "Navratri": {"start": "2025-09-22", "end": "2025-10-02", "multiplier": 3.0}
        }
    },
    "sun-temple": {
        "base_daily_visitors": 3000,
        "weekend_multiplier": 2.5, # High tourist spot on weekends
        "peak_season_months": [12, 1], # Modhera Dance Festival time
        "peak_multiplier": 2.0,
        "nodes": ["Surya Kund", "Main Hall (Sabha Mandap)", "Museum Entry", "Parking", "Ticket Counter"],
        "node_weights": [0.3, 0.3, 0.1, 0.1, 0.2],
        "events": {
            "Modhera Dance Festival": {"date": "2025-01-19", "multiplier": 4.0, "duration_days": 3},
            "Solar Eclipse": {"date": "2025-03-29", "multiplier": 3.0, "duration_days": 1}
        }
    },
    "akshardham-temple": {
        "base_daily_visitors": 20000,
        "weekend_multiplier": 2.2,
        "peak_season_months": [5, 6, 11, 12], # Vacations
        "peak_multiplier": 1.5,
        "nodes": ["Main Monument Entry", "Exhibition Hall 1", "Exhibition Hall 2", "Water Show Arena", "Parking", "Food Court"],
        "node_weights": [0.25, 0.15, 0.15, 0.25, 0.1, 0.1],
        "events": {
            "Diwali": {"date": "2025-10-20", "multiplier": 2.0, "duration_days": 5},
            "Summer Vacation": {"start": "2025-05-01", "end": "2025-06-10", "multiplier": 1.5}
        }
    },
    "rukmini-devi-temple": {
        "base_daily_visitors": 4000,
        "weekend_multiplier": 1.3,
        "peak_season_months": [11, 12],
        "peak_multiplier": 1.2,
        "nodes": ["Main Entrance", "Sanctum Sanctorum", "Parking"],
        "node_weights": [0.5, 0.4, 0.1],
        "events": {
            "Tulsi Vivah": {"date": "2025-11-05", "multiplier": 2.5, "duration_days": 1}
        }
    },
    "bhadkeshwar-mahadev-temple": {
        "base_daily_visitors": 2500,
        "weekend_multiplier": 1.5,
        "peak_season_months": [5, 6], # Evening spot
        "peak_multiplier": 1.3,
        "nodes": ["Causeway Entry", "Temple Platform", "Sunset Point"],
        "node_weights": [0.4, 0.3, 0.3],
        "events": {
            "Maha Shivaratri": {"date": "2025-02-26", "multiplier": 3.0, "duration_days": 1}
        }
    },
    "shri-swaminarayan-mandir": {
        "base_daily_visitors": 6000,
        "weekend_multiplier": 1.4,
        "peak_season_months": [11, 12],
        "peak_multiplier": 1.2,
        "nodes": ["Main Gate", "Heritage Walkway", "Haveli Entry", "Shoe House"],
        "node_weights": [0.4, 0.3, 0.2, 0.1],
        "events": {
            "Diwali": {"date": "2025-10-20", "multiplier": 2.0, "duration_days": 3}
        }
    },
    "hathee-singh-jain-temple": {
        "base_daily_visitors": 2000,
        "weekend_multiplier": 1.3,
        "peak_season_months": [11, 12],
        "peak_multiplier": 1.2,
        "nodes": ["Main Entrance", "Dharamshala Gate", "Parking", "Main Shrine"],
        "node_weights": [0.4, 0.1, 0.1, 0.4],
        "events": {
            "Mahavir Jayanti": {"date": "2025-04-10", "multiplier": 3.0, "duration_days": 1},
            "Paryushan": {"start": "2025-08-20", "end": "2025-08-27", "multiplier": 2.0}
        }
    }
}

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
                nodes = config["nodes"]
                weights = config["node_weights"]
                
                # Normalize weights just in case
                total_weight = sum(weights)
                normalized_weights = [w/total_weight for w in weights]
                
                for i, node in enumerate(nodes):
                    node_factor = normalized_weights[i]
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
    df = generate_synthetic_data("2025-01-01", days=365)
    output_path = "synthetic_crowd_data.csv"
    df.to_csv(output_path, index=False)
    print(f"Data generated at {output_path}. Total rows: {len(df)}")
    print(df.head())
