# Training and Prediction Script
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import warnings
warnings.filterwarnings("ignore")

class InventoryPredictor:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_columns = None
        
    def load_and_prepare_data(self, csv_path):
        """Load and prepare data for training"""
        print("📊 Loading and preparing data...")
        
        # Load data
        self.data = pd.read_csv(csv_path)
        self.data['Date'] = pd.to_datetime(self.data['Date'])
        
        # Create features
        self.data['month'] = self.data['Date'].dt.month
        self.data['day_of_week'] = self.data['Date'].dt.dayofweek
        self.data['is_weekend'] = (self.data['day_of_week'] >= 5).astype(int)
        self.data['is_holiday'] = self.data['Holiday/Promotion'].astype(int)
        
        # Price features
        self.data['price_category'] = pd.cut(self.data['Price'], 
                                           bins=[0, 25, 50, 100, float('inf')], 
                                           labels=[0, 1, 2, 3])
        self.data['price_category'] = self.data['price_category'].astype(int)
        
        # Discount features
        self.data['has_discount'] = (self.data['Discount'] > 0).astype(int)
        
        # Select features
        self.feature_columns = [
            'Price', 'Discount', 'is_holiday', 'Competitor Pricing',
            'month', 'day_of_week', 'is_weekend', 'price_category', 'has_discount'
        ]
        
        self.X = self.data[self.feature_columns].fillna(0)
        self.y = self.data['Units Sold']
        
        print(f"✅ Data prepared: {len(self.data)} records, {len(self.feature_columns)} features")
        
    def train_model(self):
        """Train the prediction model"""
        print("🧠 Training model...")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            self.X, self.y, test_size=0.2, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train Random Forest model
        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate model
        y_pred_train = self.model.predict(X_train_scaled)
        y_pred_test = self.model.predict(X_test_scaled)
        
        train_mse = mean_squared_error(y_train, y_pred_train)
        test_mse = mean_squared_error(y_test, y_pred_test)
        train_r2 = r2_score(y_train, y_pred_train)
        test_r2 = r2_score(y_test, y_pred_test)
        
        print(f"✅ Model trained successfully!")
        print(f"   Training MSE: {train_mse:.2f}, R²: {train_r2:.3f}")
        print(f"   Test MSE: {test_mse:.2f}, R²: {test_r2:.3f}")
        
        # Feature importance
        feature_importance = pd.DataFrame({
            'feature': self.feature_columns,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print("\n📈 Top 5 Most Important Features:")
        for _, row in feature_importance.head().iterrows():
            print(f"   {row['feature']}: {row['importance']:.3f}")
    
    def predict_demand(self, features_dict):
        """Predict demand for given features"""
        if self.model is None:
            print("❌ Model not trained yet!")
            return None
        
        try:
            # Convert features to array
            features = [features_dict.get(col, 0) for col in self.feature_columns]
            features_scaled = self.scaler.transform([features])
            
            prediction = self.model.predict(features_scaled)[0]
            return max(0, prediction)  # Ensure non-negative
            
        except Exception as e:
            print(f"❌ Error making prediction: {e}")
            return None
    
    def save_model(self, filepath):
        """Save trained model"""
        if self.model is not None:
            model_data = {
                'model': self.model,
                'scaler': self.scaler,
                'feature_columns': self.feature_columns
            }
            joblib.dump(model_data, filepath)
            print(f"💾 Model saved to {filepath}")
        else:
            print("❌ No trained model to save")
    
    def load_model(self, filepath):
        """Load trained model"""
        try:
            model_data = joblib.load(filepath)
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.feature_columns = model_data['feature_columns']
            print(f"📂 Model loaded from {filepath}")
            return True
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            return False

def main():
    """Main training and prediction function"""
    print("🤖 Inventory Demand Prediction System")
    print("=" * 50)
    
    # Initialize predictor
    predictor = InventoryPredictor()
    
    # Load and prepare data
    predictor.load_and_prepare_data('retail_store_inventory_10k.csv')
    
    # Train model
    predictor.train_model()
    
    # Save model
    predictor.save_model('inventory_demand_model.pkl')
    
    # Example predictions
    print("\n🔮 Example Predictions:")
    examples = [
        {
            'Price': 50.0, 'Discount': 10.0, 'is_holiday': 1, 'Competitor Pricing': 45.0,
            'month': 6, 'day_of_week': 2, 'is_weekend': 0, 'price_category': 2, 'has_discount': 1
        },
        {
            'Price': 30.0, 'Discount': 0.0, 'is_holiday': 0, 'Competitor Pricing': 32.0,
            'month': 12, 'day_of_week': 6, 'is_weekend': 1, 'price_category': 1, 'has_discount': 0
        },
        {
            'Price': 75.0, 'Discount': 15.0, 'is_holiday': 1, 'Competitor Pricing': 70.0,
            'month': 3, 'day_of_week': 1, 'is_weekend': 0, 'price_category': 3, 'has_discount': 1
        }
    ]
    
    for i, example in enumerate(examples, 1):
        prediction = predictor.predict_demand(example)
        print(f"   Example {i}: Predicted demand = {prediction:.1f} units")
    
    print("\n✅ Training and prediction completed successfully!")

if __name__ == "__main__":
    main()
