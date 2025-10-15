# Simple Prediction Service
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings("ignore")

class SimplePredictionService:
    def __init__(self):
        self.data = None
        self.predictions = {}
        
    def load_data(self, csv_path):
        """Load retail store data"""
        try:
            self.data = pd.read_csv(csv_path)
            self.data['Date'] = pd.to_datetime(self.data['Date'])
            print(f"✅ Data loaded: {len(self.data)} records")
            return True
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return False
    
    def get_product_list(self):
        """Get list of available products"""
        if self.data is None:
            return []
        
        products = self.data.groupby('Product ID').agg({
            'Category': 'first',
            'Inventory Level': 'last',
            'Units Sold': 'mean',
            'Price': 'mean'
        }).reset_index()
        
        return products.to_dict('records')
    
    def predict_demand(self, product_id, days=7):
        """Simple demand prediction using moving average"""
        if self.data is None:
            return None
            
        try:
            # Get product data
            product_data = self.data[self.data['Product ID'] == product_id]
            
            if len(product_data) < 7:
                return [10] * days  # Default prediction
            
            # Use last 7 days average
            recent_sales = product_data['Units Sold'].tail(7).mean()
            
            # Add some seasonality
            current_month = datetime.now().month
            seasonal_factor = 1 + 0.2 * np.sin(2 * np.pi * current_month / 12)
            
            # Generate predictions
            predictions = [recent_sales * seasonal_factor] * days
            
            return predictions
            
        except Exception as e:
            print(f"Error predicting demand for {product_id}: {e}")
            return [10] * days
    
    def predict_stock_depletion(self, product_id):
        """Predict when stock will be depleted"""
        if self.data is None:
            return None
            
        try:
            # Get current stock
            product_data = self.data[self.data['Product ID'] == product_id]
            if product_data.empty:
                return None
                
            current_stock = product_data['Inventory Level'].iloc[-1]
            
            # Get demand prediction
            demand_forecast = self.predict_demand(product_id, 30)
            daily_demand = np.mean(demand_forecast)
            
            # Calculate depletion
            if daily_demand > 0:
                depletion_days = int(current_stock / daily_demand)
                depletion_date = datetime.now() + timedelta(days=depletion_days)
            else:
                depletion_days = 999
                depletion_date = None
            
            return {
                'product_id': product_id,
                'current_stock': int(current_stock),
                'depletion_days': depletion_days,
                'depletion_date': depletion_date.strftime('%B %d, %Y') if depletion_date else 'Never',
                'daily_demand': round(daily_demand, 2),
                'confidence': 75.0
            }
            
        except Exception as e:
            print(f"Error predicting depletion for {product_id}: {e}")
            return None
    
    def suggest_reorder_quantity(self, product_id):
        """Suggest reorder quantity"""
        if self.data is None:
            return None
            
        try:
            # Get demand prediction
            demand_forecast = self.predict_demand(product_id, 30)
            daily_demand = np.mean(demand_forecast)
            
            # Simple reorder logic: 30 days of demand + 20% safety stock
            lead_time_days = 7
            safety_stock_days = 14
            
            reorder_qty = int(daily_demand * (lead_time_days + safety_stock_days) * 1.2)
            
            return {
                'suggested_quantity': reorder_qty,
                'daily_demand': round(daily_demand, 2),
                'lead_time_days': lead_time_days,
                'safety_stock_days': safety_stock_days,
                'confidence': 70.0
            }
            
        except Exception as e:
            print(f"Error calculating reorder for {product_id}: {e}")
            return None

# Flask API
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Initialize service
service = SimplePredictionService()

@app.route('/api/products', methods=['GET'])
def get_products():
    """Get list of products"""
    try:
        products = service.get_product_list()
        return jsonify({'success': True, 'data': products})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/predict/<product_id>', methods=['GET'])
def get_prediction(product_id):
    """Get prediction for a product"""
    try:
        depletion = service.predict_stock_depletion(product_id)
        reorder = service.suggest_reorder_quantity(product_id)
        
        if depletion and reorder:
            result = {
                'product_id': product_id,
                'depletion_prediction': depletion,
                'reorder_suggestion': reorder
            }
            return jsonify({'success': True, 'data': result})
        else:
            return jsonify({'success': False, 'error': 'Product not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    # Load data
    if service.load_data('retail_store_inventory_10k.csv'):
        print("🚀 Starting Simple Prediction Service...")
        print("Available at: http://localhost:5002")
        app.run(debug=True, port=5002)
    else:
        print("❌ Failed to load data")
