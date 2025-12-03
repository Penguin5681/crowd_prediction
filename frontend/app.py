import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import json
import time

# Configuration
API_URL = "http://localhost:8000"
SITES = ["Somnath", "Ambaji", "Dwarka"]
NODES = ["Main Gate", "North Gate", "Parking Lot A", "Precinct Center"]

st.set_page_config(page_title="Crowd Prediction System", layout="wide")

# Custom CSS for "Premium" look
st.markdown("""
<style>
    .reportview-container {
        background: #0e1117;
    }
    .main {
        background: #0e1117;
        color: white;
    }
    h1, h2, h3 {
        color: #f0f2f6;
    }
    .stMetric {
        background-color: #262730;
        padding: 15px;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)

st.title("Crowd Prediction & Resource Optimization")

# Sidebar
st.sidebar.header("Control Panel")
selected_site = st.sidebar.selectbox("Select Site", SITES)
selected_node = st.sidebar.selectbox("Select Node", NODES)

# Tabs
tab1, tab2, tab3 = st.tabs(["Operational Dashboard", "Resource Plan", "Alerts"])

# Mock Data for MVP (since backend API might not be fully connected in this script yet)
# In a real scenario, we would fetch from API
def get_forecast(site, node):
    # Simulating API call
    # response = requests.get(f"{API_URL}/forecast?site={site}&node={node}")
    # return response.json()
    
    # Return mock data for demo
    dates = pd.date_range(start=pd.Timestamp.now(), periods=24, freq='H')
    import numpy as np
    base = 1000 if site == "Somnath" else 800
    counts = [int(base * (1 + np.sin(i/4)) * np.random.uniform(0.8, 1.2)) for i in range(24)]
    
    return pd.DataFrame({"timestamp": dates, "predicted_count": counts})

with tab1:
    st.header(f"Real-time Status: {selected_site} - {selected_node}")
    
    col1, col2, col3 = st.columns(3)
    
    forecast_df = get_forecast(selected_site, selected_node)
    current_count = forecast_df.iloc[0]['predicted_count']
    peak_count = forecast_df['predicted_count'].max()
    
    with col1:
        st.metric("Current Crowd Count", f"{current_count}", "12% vs last hour")
    with col2:
        st.metric("Predicted Peak (24h)", f"{peak_count}", "at 18:00")
    with col3:
        risk = "High" if current_count > 1000 else "Low"
        st.metric("Risk Level", risk, delta_color="inverse")

    st.subheader("24-Hour Forecast")
    fig = px.line(forecast_df, x='timestamp', y='predicted_count', title='Predicted Footfall')
    fig.update_layout(template="plotly_dark")
    st.plotly_chart(fig, use_container_width=True)
    
    st.subheader("Top Drivers")
    st.write("- **Festival Season**: High impact (Shivaratri approaching)")
    st.write("- **Weekend**: Moderate impact")
    st.write("- **Weather**: Low impact (Clear skies)")

with tab2:
    st.header("Resource Allocation Plan")
    
    if st.button("Generate Optimization Plan"):
        with st.spinner("Calculating optimal resources..."):
            time.sleep(1) # Simulate processing
            
            # Mock plan
            st.success("Plan Generated Successfully")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Staff Deployment")
                st.dataframe(pd.DataFrame({
                    "Role": ["Security Guards", "Medical Staff", "Sanitation Crew", "Volunteers"],
                    "Count": [15, 4, 8, 20],
                    "Shift": ["08:00 - 16:00", "All Day", "Rolling", "Peak Hours"]
                }))
            
            with col2:
                st.subheader("Infrastructure Actions")
                st.info("🚧 Open Overflow Parking Lot B")
                st.warning("⚠️ Deploy Mobile Medical Unit to North Gate")
                st.info("📢 Broadcast 'Keep Moving' message on PA system")

with tab3:
    st.header("System Alerts")
    st.error("CRITICAL: Density at Main Gate approaching 2.5 pax/sqm. Dispatch QRT.")
    st.warning("WARNING: Traffic buildup on approach road. Notify traffic police.")
    st.info("INFO: VIP movement expected at 14:00.")

st.sidebar.markdown("---")
st.sidebar.info("System Status: Online")
st.sidebar.text(f"Last Updated: {pd.Timestamp.now().strftime('%H:%M:%S')}")
