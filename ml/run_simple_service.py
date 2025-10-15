#!/usr/bin/env python3
"""
Simple ML Service Runner
"""

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
import warnings
warnings.filterwarnings("ignore")

def simple_demand_prediction():
    """Simple demand prediction using linear regression"""
    print("🔮 Simple Demand Prediction Service")
    print("=" * 40)
    
    try:
        # Load data
        print("📊 Loading data...")
        data = pd.read_csv('retail_store_inventory_10k.csv')
        print(f"✅ Loaded {len(data)} records")
        
        # Prepare simple features
        data['month'] = pd.to_datetime(data['Date']).dt.month
        data['price_category'] = pd.cut(data['Price'], bins=3, labels=['Low', 'Medium', 'High'])
        data['price_numeric'] = data['price_category'].cat.codes
        
        # Simple features
        X = data[['Price', 'Discount', 'Holiday/Promotion', 'month', 'price_numeric']].fillna(0)
        y = data['Units Sold']
        
        # Train simple model
        print("🧠 Training simple model...")
        model = LinearRegression()
        model.fit(X, y)
        
        # Make predictions
        print("🔮 Making predictions...")
        predictions = model.predict(X)
        
        # Calculate accuracy
        mse = np.mean((y - predictions) ** 2)
        r2 = model.score(X, y)
        
        print(f"✅ Model trained successfully!")
        print(f"   Mean Squared Error: {mse:.2f}")
        print(f"   R² Score: {r2:.3f}")
        
        # Example predictions
        print("\n📈 Example Predictions:")
        sample_indices = np.random.choice(len(data), 5, replace=False)
        for i, idx in enumerate(sample_indices, 1):
            actual = y.iloc[idx]
            predicted = predictions[idx]
            error = abs(actual - predicted)
            print(f"   Sample {i}: Actual={actual:.1f}, Predicted={predicted:.1f}, Error={error:.1f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Main function"""
    success = simple_demand_prediction()
    
    if success:
        print("\n🎉 Simple ML Service completed successfully!")
    else:
        print("\n💥 Simple ML Service failed!")

if __name__ == "__main__":
    main()
