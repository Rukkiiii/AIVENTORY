# ML Service for Inventory Management
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib
import os

class MLInventoryService:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        
    def load_data(self, csv_path):
        """Load inventory data from CSV"""
        try:
            self.data = pd.read_csv(csv_path)
            print(f"Data loaded: {len(self.data)} records")
            return True
        except Exception as e:
            print(f"Error loading data: {e}")
            return False
    
    def prepare_features(self):
        """Prepare features for ML model"""
        if self.data is None:
            return False
            
        # Create features
        self.data['month'] = pd.to_datetime(self.data['Date']).dt.month
        self.data['day_of_week'] = pd.to_datetime(self.data['Date']).dt.dayofweek
        self.data['is_weekend'] = (self.data['day_of_week'] >= 5).astype(int)
        
        # Select features
        feature_columns = ['Price', 'Discount', 'Holiday/Promotion', 'Competitor Pricing', 
                          'month', 'day_of_week', 'is_weekend']
        
        self.X = self.data[feature_columns]
        self.y = self.data['Units Sold']
        
        return True
    
    def train_model(self):
        """Train the ML model"""
        try:
            # Prepare features
            if not self.prepare_features():
                return False
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                self.X, self.y, test_size=0.2, random_state=42
            )
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Train model
            self.model = RandomForestRegressor(n_estimators=100, random_state=42)
            self.model.fit(X_train_scaled, y_train)
            
            # Evaluate
            train_score = self.model.score(X_train_scaled, y_train)
            test_score = self.model.score(X_test_scaled, y_test)
            
            print(f"Model trained successfully!")
            print(f"Training score: {train_score:.3f}")
            print(f"Test score: {test_score:.3f}")
            
            self.is_trained = True
            return True
            
        except Exception as e:
            print(f"Error training model: {e}")
            return False
    
    def predict_demand(self, features):
        """Predict demand for given features"""
        if not self.is_trained:
            print("Model not trained yet!")
            return None
            
        try:
            # Scale features
            features_scaled = self.scaler.transform([features])
            
            # Predict
            prediction = self.model.predict(features_scaled)[0]
            return max(0, prediction)  # Ensure non-negative
            
        except Exception as e:
            print(f"Error making prediction: {e}")
            return None
    
    def save_model(self, filepath):
        """Save trained model"""
        if self.is_trained:
            joblib.dump({
                'model': self.model,
                'scaler': self.scaler
            }, filepath)
            print(f"Model saved to {filepath}")
        else:
            print("No trained model to save")
    
    def load_model(self, filepath):
        """Load trained model"""
        try:
            model_data = joblib.load(filepath)
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.is_trained = True
            print(f"Model loaded from {filepath}")
            return True
        except Exception as e:
            print(f"Error loading model: {e}")
            return False

# Example usage
if __name__ == "__main__":
    ml_service = MLInventoryService()
    
    # Load data
    if ml_service.load_data('retail_store_inventory_10k.csv'):
        # Train model
        if ml_service.train_model():
            # Save model
            ml_service.save_model('inventory_model.pkl')
            
            # Example prediction
            features = [50.0, 10.0, 1.0, 45.0, 6, 2, 0]  # Price, Discount, Holiday, Competitor, Month, Day, Weekend
            prediction = ml_service.predict_demand(features)
            print(f"Predicted demand: {prediction}")
