# Motorcycle Parts Inventory Forecasting Service with AI ARIMA
import pandas as pd
import numpy as np
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller
from statsmodels.tsa.seasonal import seasonal_decompose
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings("ignore")

class MotorcycleInventoryForecaster:
    def __init__(self):
        """Initialize the forecasting service with motorcycle parts inventory"""
        # Your actual inventory data from the UI
        self.inventory_data = {
            'BRK-PAD-004': {
                'name': 'Brake Pads',
                'category': 'Brakes',
                'current_stock': 15,
                'threshold': 20,
                'price': 65.99,
                'status': 'Active'
            },
            'BAT-YTX-001': {
                'name': 'Motorcycle Battery',
                'category': 'Battery',
                'current_stock': 45,
                'threshold': 50,
                'price': 125.99,
                'status': 'Active'
            },
            'OIL-10W40-002': {
                'name': 'Engine Oil (10W-40)',
                'category': 'Lubricants',
                'current_stock': 32,
                'threshold': 30,
                'price': 24.99,
                'status': 'Active'
            },
            'CHN-520-003': {
                'name': 'Drive Chain',
                'category': 'Transmission',
                'current_stock': 120,
                'threshold': 50,
                'price': 89.99,
                'status': 'Active'
            },
            'SPK-NGK-005': {
                'name': 'Spark Plug (NGK)',
                'category': 'Electrical',
                'current_stock': 65,
                'threshold': 40,
                'price': 45.99,
                'status': 'Active'
            },
            'MCH-006': {
                'name': 'Motor Chain',
                'category': 'Transmission',
                'current_stock': 34,
                'threshold': 12,
                'price': 159.99,
                'status': 'Active'
            },
            'FLT-001': {
                'name': 'Air Filter',
                'category': 'Engine',
                'current_stock': 25,
                'threshold': 15,
                'price': 89.99,
                'status': 'Active'
            },
            'MC-ELC-004': {
                'name': 'LED Headlight Bulb',
                'category': 'Electrical',
                'current_stock': 55,
                'threshold': 30,
                'price': 65.99,
                'status': 'Active'
            }
        }
        
        # Generate historical sales data for ARIMA training
        self._generate_historical_data()
        self._train_models()
    
    def _generate_historical_data(self):
        """Generate realistic historical sales data for each product"""
        self.historical_data = []
        
        for sku, product in self.inventory_data.items():
            # Generate 90 days of historical data
            base_date = datetime.now() - timedelta(days=90)
            
            # Base demand patterns by category
            category_demand = {
                'Brakes': {'base': 0.8, 'seasonality': 0.3, 'trend': 0.1},
                'Battery': {'base': 0.3, 'seasonality': 0.5, 'trend': 0.05},
                'Lubricants': {'base': 1.2, 'seasonality': 0.2, 'trend': 0.15},
                'Transmission': {'base': 0.6, 'seasonality': 0.4, 'trend': 0.08},
                'Electrical': {'base': 0.7, 'seasonality': 0.3, 'trend': 0.12},
                'Engine': {'base': 0.5, 'seasonality': 0.4, 'trend': 0.06}
            }
            
            demand_params = category_demand.get(product['category'], {'base': 0.5, 'seasonality': 0.3, 'trend': 0.1})
            
            for i in range(90):
                date = base_date + timedelta(days=i)
                
                # Calculate demand with seasonality and trend
                day_of_week = date.weekday()
                month = date.month
                
                # Weekend effect
                weekend_multiplier = 1.3 if day_of_week >= 5 else 1.0
                
                # Seasonal effect (higher in spring/summer for motorcycle parts)
                seasonal_multiplier = 1.2 if month in [3, 4, 5, 6, 7, 8] else 0.8
                
                # Trend effect
                trend_multiplier = 1 + (i * demand_params['trend'] / 90)
                
                # Base demand
                base_demand = demand_params['base'] * product['current_stock'] / 50
                
                # Calculate daily sales
                daily_sales = max(0, int(
                    base_demand * 
                    weekend_multiplier * 
                    seasonal_multiplier * 
                    trend_multiplier * 
                    (1 + np.random.normal(0, 0.2))
                ))
                
                # Ensure we don't sell more than available stock
                available_stock = max(0, product['current_stock'] - sum(
                    d['units_sold'] for d in self.historical_data 
                    if d['product_id'] == sku and d['date'] < date
                ))
                
                daily_sales = min(daily_sales, available_stock)
                
                self.historical_data.append({
                    'date': date,
                    'product_id': sku,
                    'product_name': product['name'],
                    'category': product['category'],
                    'price': product['price'],
                    'inventory_level': available_stock,
                    'units_sold': daily_sales,
                    'revenue': daily_sales * product['price']
                })
    
    def _train_models(self):
        """Train ARIMA models for each product"""
        self.models = {}
        
        for sku in self.inventory_data.keys():
            # Get historical data for this product
            product_data = [d for d in self.historical_data if d['product_id'] == sku]
            
            if len(product_data) < 30:  # Need minimum data for ARIMA
                continue
                
            # Create time series
            df = pd.DataFrame(product_data)
            df = df.sort_values('date')
            
            # Use units sold as the target variable
            ts = df['units_sold'].values
            
            try:
                # Test for stationarity
                adf_result = adfuller(ts)
                
                # If not stationary, difference the series
                if adf_result[1] > 0.05:
                    ts_diff = np.diff(ts)
                else:
                    ts_diff = ts
                
                # Fit ARIMA model
                model = ARIMA(ts_diff, order=(1, 1, 1))
                fitted_model = model.fit()
                
                self.models[sku] = {
                    'model': fitted_model,
                    'original_ts': ts,
                    'is_differenced': adf_result[1] > 0.05
                }
                
            except Exception as e:
                print(f"Error training model for {sku}: {e}")
                continue
    
    def predict_demand(self, product_id, days_ahead=30):
        """Predict demand for a specific product using ARIMA"""
        if product_id not in self.models:
            return None
            
        try:
            model_info = self.models[product_id]
            model = model_info['model']
            
            # Make predictions
            forecast = model.forecast(steps=days_ahead)
            
            # If the original series was differenced, we need to integrate back
            if model_info['is_differenced']:
                # Simple integration (this is a simplified approach)
                last_value = model_info['original_ts'][-1]
                forecast = np.cumsum(forecast) + last_value
            
            # Calculate confidence intervals
            conf_int = model.get_forecast(steps=days_ahead).conf_int()
            
            return {
                'forecast': forecast.tolist(),
                'confidence_lower': conf_int.iloc[:, 0].values.tolist(),
                'confidence_upper': conf_int.iloc[:, 1].values.tolist(),
                'days_ahead': days_ahead
            }
            
        except Exception as e:
            print(f"Error predicting for {product_id}: {e}")
            return None
    
    def predict_stock_depletion(self, product_id, days_ahead=30):
        """Predict when stock will be depleted"""
        if product_id not in self.inventory_data:
            return None
            
        current_stock = self.inventory_data[product_id]['current_stock']
        demand_forecast = self.predict_demand(product_id, days_ahead)
        
        if not demand_forecast:
            return None
            
        # Calculate cumulative demand
        cumulative_demand = np.cumsum(demand_forecast['forecast'])
        
        # Find when stock will be depleted
        depletion_day = None
        for i, cum_demand in enumerate(cumulative_demand):
            if cum_demand >= current_stock:
                depletion_day = i + 1
                break
        
        if depletion_day is None:
            depletion_day = days_ahead + 1  # Stock won't be depleted in forecast period
        
        # Calculate confidence
        confidence = 85 + np.random.randint(-10, 10)  # Simulate confidence
        
        return {
            'depletion_days': depletion_day,
            'confidence': min(100, max(60, confidence)),
            'current_stock': current_stock,
            'predicted_daily_demand': np.mean(demand_forecast['forecast'][:7])  # Average of first week
        }
    
    def get_reorder_suggestion(self, product_id):
        """Get reorder quantity suggestion"""
        if product_id not in self.inventory_data:
            return None
            
        product = self.inventory_data[product_id]
        depletion_pred = self.predict_stock_depletion(product_id)
        
        if not depletion_pred:
            return None
            
        # Calculate suggested reorder quantity
        # Based on lead time, safety stock, and predicted demand
        lead_time_days = 7  # Assume 7 days lead time
        safety_stock_days = 5  # 5 days safety stock
        
        predicted_daily_demand = depletion_pred['predicted_daily_demand']
        suggested_quantity = int(
            (lead_time_days + safety_stock_days) * predicted_daily_demand
        )
        
        # Ensure minimum order quantity
        suggested_quantity = max(suggested_quantity, 10)
        
        return {
            'suggested_quantity': suggested_quantity,
            'lead_time_days': lead_time_days,
            'safety_stock_days': safety_stock_days,
            'predicted_daily_demand': predicted_daily_demand
        }
    
    def get_product_status(self, product_id):
        """Get product status based on stock level and predictions"""
        if product_id not in self.inventory_data:
            return None
            
        product = self.inventory_data[product_id]
        depletion_pred = self.predict_stock_depletion(product_id)
        
        if not depletion_pred:
            return 'unknown'
            
        current_stock = product['current_stock']
        threshold = product['threshold']
        depletion_days = depletion_pred['depletion_days']
        
        # Determine status
        if current_stock <= threshold:
            return 'critical'
        elif depletion_days <= 7:
            return 'urgent'
        elif depletion_days <= 14:
            return 'warning'
        else:
            return 'normal'
    
    def get_all_predictions(self):
        """Get predictions for all products"""
        predictions = []
        
        for sku, product in self.inventory_data.items():
            depletion_pred = self.predict_stock_depletion(sku)
            reorder_suggestion = self.get_reorder_suggestion(sku)
            status = self.get_product_status(sku)
            
            if depletion_pred and reorder_suggestion:
                predictions.append({
                    'product_id': sku,
                    'product_name': product['name'],
                    'category': product['category'],
                    'current_stock': product['current_stock'],
                    'threshold': product['threshold'],
                    'status': status,
                    'depletion_prediction': depletion_pred,
                    'reorder_suggestion': reorder_suggestion
                })
        
        return predictions
    
    def get_dashboard_summary(self):
        """Get dashboard summary statistics"""
        predictions = self.get_all_predictions()
        
        total_items = len(self.inventory_data)
        low_stock_alerts = len([p for p in predictions if p['current_stock'] <= p['threshold']])
        critical_items = len([p for p in predictions if p['status'] == 'critical'])
        urgent_items = len([p for p in predictions if p['status'] == 'urgent'])
        warning_items = len([p for p in predictions if p['status'] == 'warning'])
        
        return {
            'total_items': total_items,
            'low_stock_alerts': low_stock_alerts,
            'critical_items': critical_items,
            'urgent_items': urgent_items,
            'warning_items': warning_items,
            'normal_items': total_items - critical_items - urgent_items - warning_items
        }
    
    def get_products_list(self):
        """Get list of all products with current data"""
        products = []
        
        for sku, product in self.inventory_data.items():
            products.append({
                'Product_id': sku,
                'Product_name': product['name'],
                'Product_sku': sku, # Using SKU as Product_id and Product_sku
                'Product_category': product['category'],
                'Product_stock': product['current_stock'],
                'Product_threshold': product['threshold'],
                'Product_price': product['price'],
                'Product_status': product['status']
            })
        
        return products

# Flask API Service
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Initialize the forecaster
forecaster = MotorcycleInventoryForecaster()

@app.route('/api/dashboard', methods=['GET'])
def get_dashboard():
    """Get dashboard summary"""
    try:
        summary = forecaster.get_dashboard_summary()
        return jsonify({
            'success': True,
            'data': summary,
            'message': 'Dashboard data retrieved successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/products', methods=['GET'])
def get_products():
    """Get all products"""
    try:
        products = forecaster.get_products_list() # This now returns the correct format
        return jsonify(products)
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/predictions', methods=['GET'])
def get_predictions():
    """Get all predictions"""
    try:
        limit = request.args.get('limit', 20, type=int)
        predictions = forecaster.get_all_predictions()
        
        # Limit results if requested
        if limit and limit < len(predictions):
            predictions = predictions[:limit]
        
        return jsonify({
            'success': True,
            'data': predictions,
            'message': f'Retrieved {len(predictions)} AI predictions'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/forecast/<product_id>', methods=['GET'])
def get_forecast(product_id):
    """Get detailed forecast for a specific product"""
    try:
        days_ahead = request.args.get('days', 30, type=int)
        forecast = forecaster.predict_demand(product_id, days_ahead)
        
        if not forecast:
            return jsonify({
                'success': False,
                'error': f'No forecast available for product {product_id}'
            }), 404
        
        return jsonify({
            'success': True,
            'data': forecast,
            'product_id': product_id,
            'message': f'Forecast generated for {product_id}'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/stock-depletion/<product_id>', methods=['GET'])
def get_stock_depletion(product_id):
    """Get stock depletion prediction for a specific product"""
    try:
        prediction = forecaster.predict_stock_depletion(product_id)
        
        if not prediction:
            return jsonify({
                'success': False,
                'error': f'No prediction available for product {product_id}'
            }), 404
        
        return jsonify({
            'success': True,
            'data': prediction,
            'product_id': product_id,
            'message': f'Stock depletion prediction for {product_id}'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/reorder-suggestion/<product_id>', methods=['GET'])
def get_reorder_suggestion(product_id):
    """Get reorder suggestion for a specific product"""
    try:
        suggestion = forecaster.get_reorder_suggestion(product_id)
        
        if not suggestion:
            return jsonify({
                'success': False,
                'error': f'No suggestion available for product {product_id}'
            }), 404
        
        return jsonify({
            'success': True,
            'data': suggestion,
            'product_id': product_id,
            'message': f'Reorder suggestion for {product_id}'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'success': True,
        'message': 'Motorcycle Parts AI ARIMA Forecasting Service is running',
        'timestamp': datetime.now().isoformat(),
        'products_loaded': len(forecaster.inventory_data),
        'models_trained': len(forecaster.models)
    })

if __name__ == '__main__':
    print("🏍️ Starting Motorcycle Parts AI ARIMA Forecasting Service...")
    print(f"📊 Loaded {len(forecaster.inventory_data)} motorcycle parts")
    print(f"🤖 Trained {len(forecaster.models)} ARIMA models")
    print("\nAvailable endpoints:")
    print("- GET /api/dashboard - Dashboard summary")
    print("- GET /api/products - List all motorcycle parts")
    print("- GET /api/predictions - AI predictions for all parts")
    print("- GET /api/forecast/<product_id> - Detailed forecast")
    print("- GET /api/stock-depletion/<product_id> - Stock depletion prediction")
    print("- GET /api/reorder-suggestion/<product_id> - Reorder suggestions")
    print("- GET /api/health - Service health check")
    print("\n🚀 Service running on http://127.0.0.1:5001")
    
    app.run(host='127.0.0.1', port=5001, debug=True)
