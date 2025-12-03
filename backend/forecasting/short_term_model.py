import torch
import torch.nn as nn
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
import joblib
import os

MODEL_DIR = "backend/models"
os.makedirs(MODEL_DIR, exist_ok=True)

class LSTMModel(nn.Module):
    def __init__(self, input_size=1, hidden_size=50, num_layers=2, output_size=1):
        super(LSTMModel, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_size, output_size)

    def forward(self, x):
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        out, _ = self.lstm(x, (h0, c0))
        out = self.fc(out[:, -1, :])
        return out

class ShortTermForecaster:
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.seq_length = 24 # Use past 24 hours to predict next hour

    def create_sequences(self, data, seq_length):
        xs, ys = [], []
        for i in range(len(data) - seq_length):
            x = data[i:(i+seq_length)]
            y = data[i+seq_length]
            xs.append(x)
            ys.append(y)
        return np.array(xs), np.array(ys)

    def train(self, df: pd.DataFrame):
        """
        Trains an LSTM model for each site and node.
        """
        groups = df.groupby(['site_id', 'node_id'])
        
        for (site, node), group in groups:
            print(f"Training LSTM for {site} - {node}...")
            
            # Prepare data
            data = group['count'].values.reshape(-1, 1)
            scaler = MinMaxScaler()
            data_normalized = scaler.fit_transform(data)
            
            X, y = self.create_sequences(data_normalized, self.seq_length)
            
            X_train = torch.from_numpy(X).float()
            y_train = torch.from_numpy(y).float()
            
            # Model
            model = LSTMModel()
            criterion = nn.MSELoss()
            optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
            
            # Training loop
            epochs = 10 # Keep it small for MVP
            for epoch in range(epochs):
                outputs = model(X_train)
                loss = criterion(outputs, y_train)
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
            model_key = f"{site}_{node}"
            self.models[model_key] = model
            self.scalers[model_key] = scaler
            
        self.save_models()

    def predict(self, site_id, node_id, recent_data):
        """
        Predicts the next hour count based on recent data (last 24 hours).
        """
        model_key = f"{site_id}_{node_id}"
        if model_key not in self.models:
            raise ValueError(f"No model found for {model_key}")
        
        model = self.models[model_key]
        scaler = self.scalers[model_key]
        
        # Preprocess input
        if len(recent_data) < self.seq_length:
             raise ValueError(f"Need at least {self.seq_length} data points")
             
        input_seq = np.array(recent_data[-self.seq_length:]).reshape(-1, 1)
        input_scaled = scaler.transform(input_seq)
        input_tensor = torch.from_numpy(input_scaled).float().unsqueeze(0) # Batch size 1
        
        with torch.no_grad():
            prediction_scaled = model(input_tensor)
            
        prediction = scaler.inverse_transform(prediction_scaled.numpy())
        return prediction[0][0]

    def save_models(self):
        # Saving PyTorch models is a bit more complex with joblib, usually save state_dict
        # For simplicity in MVP, we'll save the whole object but it's not recommended for prod
        # Better to save state_dict per model.
        checkpoint = {
            'models': {k: v.state_dict() for k, v in self.models.items()},
            'scalers': self.scalers
        }
        torch.save(checkpoint, os.path.join(MODEL_DIR, "lstm_models.pth"))

    def load_models(self):
        path = os.path.join(MODEL_DIR, "lstm_models.pth")
        if os.path.exists(path):
            checkpoint = torch.load(path)
            self.scalers = checkpoint['scalers']
            for k, state_dict in checkpoint['models'].items():
                model = LSTMModel()
                model.load_state_dict(state_dict)
                self.models[k] = model
        else:
            print("No trained LSTM models found.")

if __name__ == "__main__":
    from backend.data_ingestion import load_synthetic_data
    df = load_synthetic_data()
    forecaster = ShortTermForecaster()
    forecaster.train(df)
    print("LSTM Training complete.")
