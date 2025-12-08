# Crowd Prediction API Documentation

This API provides crowd forecasting services for religious heritage sites. It uses machine learning models (Prophet) to predict visitor numbers based on historical data, seasonality, and events.

## Base URL
`http://localhost:3002`

## Endpoints

### 1. Health Check
**GET** `/health`
- **Description**: Checks if the API is running.
- **Response**:
  ```json
  {
    "status": "healthy"
  }
  ```

### 2. Get Available Locations
**GET** `/locations`
- **Description**: Returns a list of all sites and nodes (locations) that have trained models available.
- **Response**:
  ```json
  {
    "count": 10,
    "locations": [
      {
        "site_id": "somnath-temple",
        "node_id": "Main Gate (Digvijay Dwar)"
      },
      {
        "site_id": "dwarkadhish-temple",
        "node_id": "Moksha Dwar (Entry)"
      },
      ...
    ]
  }
  ```

### 3. Get Crowd Predictions (Time Slots)
**GET** `/predict/slots`
- **Description**: Returns crowd predictions aggregated into specific 2-hour time slots (e.g., 06:00 AM - 08:00 AM).
- **Parameters**:
  - `site_id` (required): The ID of the site (e.g., `somnath-temple`).
  - `node_id` (required): The specific location node (e.g., `Main Gate (Digvijay Dwar)`).
  - `date` (optional): The date to predict for in `YYYY-MM-DD` format. If omitted, predicts for the next 24 hours.
- **Example Request**:
  `GET /predict/slots?site_id=somnath-temple&node_id=Main%20Gate%20(Digvijay%20Dwar)&date=2025-12-25`
- **Response**:
  ```json
  {
    "site_id": "somnath-temple",
    "node_id": "Main Gate (Digvijay Dwar)",
    "date": "2025-12-25",
    "slots": {
      "06:00 AM - 08:00 AM": 450,
      "08:00 AM - 10:00 AM": 1200,
      "10:00 AM - 12:00 PM": 2500,
      "12:00 PM - 02:00 PM": 1800,
      "02:00 PM - 04:00 PM": 1500,
      "04:00 PM - 06:00 PM": 2100
    }
  }
  ```

### 4. Get Hourly Forecast (Raw)
**GET** `/predict/hourly`
- **Description**: Returns raw hourly crowd predictions with confidence intervals.
- **Parameters**:
  - `site_id` (required): The ID of the site.
  - `node_id` (required): The specific location node.
  - `date` (optional): The date to predict for in `YYYY-MM-DD` format.
- **Example Request**:
  `GET /predict/hourly?site_id=somnath-temple&node_id=Main%20Gate%20(Digvijay%20Dwar)`
- **Response**:
  ```json
  {
    "site_id": "somnath-temple",
    "node_id": "Main Gate (Digvijay Dwar)",
    "count": 24,
    "predictions": [
      {
        "timestamp": "2025-12-08 00:00:00",
        "predicted_count": 120,
        "lower_bound": 100,
        "upper_bound": 140
      },
      ...
    ]
  }
  ```

## Error Handling
- **404 Not Found**: If the specified `site_id` or `node_id` does not exist (no model found).
- **503 Service Unavailable**: If the models have not been trained or loaded yet.
