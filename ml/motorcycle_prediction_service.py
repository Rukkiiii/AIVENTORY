# Motorcycle Inventory Prediction Service
import pandas as pd
import numpy as np
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings("ignore")

class MotorcycleInventoryPredictor:
    def __init__(self):
        # Sample motorcycle parts data based on the notebook
        self.sample_data = self._create_sample_data()
        
    def _create_sample_data(self):
        """Create sample motorcycle parts inventory data"""
        dates = pd.date_range(start='2023-01-01', end='2024-12-31', freq='D')
        
        # Motorcycle parts with different demand patterns
        products = {
            'BAT-YTX-001': {  # Motorcycle Batteries
                'name': 'Motorcycle Batteries',
                'base_demand': 15,
                'seasonality': 0.3,
                'current_stock': 45,
                'threshold': 50,
                'category': 'Electrical'
            },
            'OIL-10W40-002': {  # Engine Oil
                'name': 'Engine Oil (10W-40)',
                'base_demand': 8,
                'seasonality': 0.2,
                'current_stock': 32,
                'threshold': 30,
                'category': 'Lubricants'
            },
            'BRK-PAD-004': {  # Brake Pads
                'name': 'Brake Pads',
                'base_demand': 12,
                'seasonality': 0.4,
                'current_stock': 15,
                'threshold': 20,
                'category': 'Safety'
            },
            'FIL-AIR-003': {  # Air Filter
                'name': 'Air Filter',
                'base_demand': 6,
                'seasonality': 0.1,
                'current_stock': 28,
                'threshold': 25,
                'category': 'Maintenance'
            },
            'SPK-NGK-005': {  # Spark Plugs
                'name': 'Spark Plugs',
                'base_demand': 10,
                'seasonality': 0.25,
                'current_stock': 38,
                'threshold': 35,
                'category': 'Ignition'
            }
        }
        
        data = []
        for product_id, info in products.items():
            for date in dates:
                # Add seasonality (higher demand in summer)
                month = date.month
                seasonal_factor = 1 + info['seasonality'] * np.sin(2 * np.pi * month / 12)
                
                # Add some random variation
                noise = np.random.normal(1, 0.2)
                daily_demand = max(0, int(info['base_demand'] * seasonal_factor * noise))
                
                data.append({
                    'date': date,
                    'product_id': product_id,
                    'product_name': info['name'],
                    'units_sold': daily_demand,
                    'current_stock': info['current_stock'],
                    'threshold': info['threshold'],
                    'category': info['category']
                })
        
        return pd.DataFrame(data)
    
    def prepare_timeseries(self, product_id):
        """Prepare time series data for a specific product"""
        product_data = self.sample_data[self.sample_data['product_id'] == product_id].copy()
        product_data = product_data.set_index('date')['units_sold'].sort_index()
        
        # Ensure daily frequency
        full_range = pd.date_range(start=product_data.index.min(), 
                                 end=product_data.index.max(), freq='D')
        product_data = product_data.reindex(full_range, fill_value=0)
        
        return product_data
    
    def check_stationarity(self, ts):
        """Check if time series is stationary"""
        adf_result = adfuller(ts.dropna())
        return adf_result[1] < 0.05
    
    def train_arima_model(self, ts, order=(1,1,1)):
        """Train ARIMA model"""
        try:
            model = ARIMA(ts, order=order)
            fitted_model = model.fit()
            return fitted_model
        except:
            # Fallback to simpler model if complex one fails
            model = ARIMA(ts, order=(0,1,1))
            return model.fit()
    
    def predict_stock_depletion(self, product_id, forecast_days=30):
        """Predict when stock will be depleted for a product"""
        # Get product info
        product_info = self.sample_data[self.sample_data['product_id'] == product_id].iloc[0]
        current_stock = product_info['current_stock']
        
        # Prepare time series
        ts = self.prepare_timeseries(product_id)
        
        # Use recent data for training (last 180 days)
        recent_ts = ts.tail(180)
        
        # Check stationarity and choose order
        is_stationary = self.check_stationarity(recent_ts)
        order = (1,0,1) if is_stationary else (1,1,1)
        
        # Train model
        model = self.train_arima_model(recent_ts, order)
        
        # Generate forecast
        forecast = model.get_forecast(steps=forecast_days)
        forecast_values = forecast.predicted_mean
        confidence_intervals = forecast.conf_int()
        
        # Calculate cumulative demand
        cumulative_demand = forecast_values.cumsum()
        
        # Find depletion date
        depletion_days = None
        depletion_date = None
        
        for i, cum_demand in enumerate(cumulative_demand):
            if current_stock - cum_demand <= 0:
                depletion_days = i + 1
                depletion_date = datetime.now() + timedelta(days=depletion_days)
                break
        
        # Calculate confidence level based on model fit
        residuals = model.resid
        confidence = max(70, min(99, 100 - abs(residuals.std()) * 2))
        
        return {
            'product_id': product_id,
            'product_name': product_info['product_name'],
            'current_stock': current_stock,
            'threshold': product_info['threshold'],
            'category': product_info['category'],
            'depletion_days': depletion_days,
            'depletion_date': depletion_date.strftime('%B %d, %Y') if depletion_date else None,
            'confidence': round(confidence, 1),
            'forecast_demand': forecast_values.tolist(),
            'recommended_reorder_qty': max(current_stock, 100),  # Simple reorder logic
            'status': self._get_status(current_stock, product_info['threshold'], depletion_days)
        }
    
    def _get_status(self, current_stock, threshold, depletion_days):
        """Determine alert status"""
        if current_stock <= threshold:
            return 'critical'
        elif depletion_days and depletion_days <= 7:
            return 'urgent'
        elif depletion_days and depletion_days <= 14:
            return 'warning'
        else:
            return 'normal'
    
    def get_all_predictions(self):
        """Get predictions for all products"""
        products = self.sample_data['product_id'].unique()
        predictions = []
        
        for product_id in products:
            try:
                prediction = self.predict_stock_depletion(product_id)
                predictions.append(prediction)
            except Exception as e:
                print(f"Error predicting for {product_id}: {e}")
                continue
        
        return sorted(predictions, key=lambda x: x['depletion_days'] or 999)
    
    def get_dashboard_summary(self):
        """Get summary statistics for dashboard"""
        predictions = self.get_all_predictions()
        
        total_items = len(predictions)
        low_stock_alerts = len([p for p in predictions if p['current_stock'] <= p['threshold']])
        critical_items = len([p for p in predictions if p['status'] in ['critical', 'urgent']])
        
        return {
            'total_items': total_items,
            'low_stock_alerts': low_stock_alerts,
            'critical_items': critical_items,
            'predictions': predictions[:3]  # Top 3 most urgent
        }

# Flask API endpoints
from flask import Flask, jsonify
import json

app = Flask(__name__)
predictor = MotorcycleInventoryPredictor()

@app.route('/api/predictions', methods=['GET'])
def get_predictions():
    """Get all predictions"""
    try:
        predictions = predictor.get_all_predictions()
        return jsonify({'success': True, 'data': predictions})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/predictions/<product_id>', methods=['GET'])
def get_prediction(product_id):
    """Get prediction for specific product"""
    try:
        prediction = predictor.predict_stock_depletion(product_id)
        return jsonify({'success': True, 'data': prediction})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/dashboard', methods=['GET'])
def get_dashboard():
    """Get dashboard summary"""
    try:
        summary = predictor.get_dashboard_summary()
        return jsonify({'success': True, 'data': summary})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
