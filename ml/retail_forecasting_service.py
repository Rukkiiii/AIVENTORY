# Retail Store Inventory Forecasting Service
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

class RetailInventoryForecaster:
    def __init__(self, csv_path=None):
        """Initialize the forecasting service with retail store data"""
        if csv_path:
            self.data = pd.read_csv(csv_path)
            self._preprocess_data()
        else:
            # Use the existing CSV file
            self.data = pd.read_csv('retail_store_inventory_10k.csv')
            self._preprocess_data()
    
    def _preprocess_data(self):
        """Preprocess the retail store data"""
        # Convert date column
        self.data['Date'] = pd.to_datetime(self.data['Date'])
        
        # Sort by date
        self.data = self.data.sort_values(['Product ID', 'Date'])
        
        # Create additional features
        self.data['month'] = self.data['Date'].dt.month
        self.data['day_of_week'] = self.data['Date'].dt.dayofweek
        self.data['is_weekend'] = self.data['day_of_week'].isin([5, 6]).astype(int)
        
        # Create seasonality features
        self.data['is_winter'] = self.data['month'].isin([12, 1, 2]).astype(int)
        self.data['is_spring'] = self.data['month'].isin([3, 4, 5]).astype(int)
        self.data['is_summer'] = self.data['month'].isin([6, 7, 8]).astype(int)
        self.data['is_autumn'] = self.data['month'].isin([9, 10, 11]).astype(int)
        
        # Price features
        self.data['price_category'] = pd.cut(self.data['Price'], 
                                           bins=[0, 20, 50, 100, float('inf')], 
                                           labels=['Low', 'Medium', 'High', 'Premium'])
        
        # Inventory turnover
        self.data['inventory_turnover'] = self.data['Units Sold'] / (self.data['Inventory Level'] + 1)
        
        print(f"Data loaded: {len(self.data)} records")
        print(f"Products: {self.data['Product ID'].nunique()}")
        print(f"Stores: {self.data['Store ID'].nunique()}")
        print(f"Date range: {self.data['Date'].min()} to {self.data['Date'].max()}")
    
    def get_product_list(self):
        """Get list of available products"""
        products = self.data.groupby('Product ID').agg({
            'Category': 'first',
            'Inventory Level': 'last',  # Latest inventory
            'Units Sold': 'mean',  # Average sales
            'Price': 'mean'  # Average price
        }).reset_index()
        
        return products.to_dict('records')
    
    def prepare_time_series(self, product_id, store_id=None):
        """Prepare time series data for a specific product"""
        if store_id:
            product_data = self.data[
                (self.data['Product ID'] == product_id) & 
                (self.data['Store ID'] == store_id)
            ].copy()
        else:
            # Aggregate across all stores for the product
            product_data = self.data[self.data['Product ID'] == product_id].copy()
            product_data = product_data.groupby('Date').agg({
                'Units Sold': 'sum',
                'Inventory Level': 'sum',
                'Units Ordered': 'sum',
                'Price': 'mean',
                'Discount': 'mean',
                'Weather Condition': lambda x: x.mode().iloc[0] if not x.mode().empty else 'Sunny',
                'Holiday/Promotion': 'mean',
                'Competitor Pricing': 'mean'
            }).reset_index()
        
        product_data = product_data.set_index('Date').sort_index()
        
        # Ensure daily frequency
        full_range = pd.date_range(start=product_data.index.min(), 
                                 end=product_data.index.max(), freq='D')
        product_data = product_data.reindex(full_range, fill_value=0)
        
        return product_data
    
    def check_stationarity(self, ts):
        """Check if time series is stationary using Augmented Dickey-Fuller test"""
        if len(ts.dropna()) < 10:
            return False
        try:
            adf_result = adfuller(ts.dropna())
            return adf_result[1] < 0.05
        except:
            return False
    
    def find_best_arima_order(self, ts, max_p=3, max_d=2, max_q=3):
        """Find the best ARIMA order using AIC"""
        best_aic = float('inf')
        best_order = (1, 1, 1)
        
        for p in range(max_p + 1):
            for d in range(max_d + 1):
                for q in range(max_q + 1):
                    try:
                        if p == 0 and d == 0 and q == 0:
                            continue
                        model = ARIMA(ts, order=(p, d, q))
                        fitted_model = model.fit()
                        if fitted_model.aic < best_aic:
                            best_aic = fitted_model.aic
                            best_order = (p, d, q)
                    except:
                        continue
        
        return best_order
    
    def predict_demand(self, product_id, store_id=None, forecast_days=30):
        """Predict future demand for a product using ARIMA"""
        try:
            # Prepare time series
            ts_data = self.prepare_time_series(product_id, store_id)
            
            # Use units sold as the target variable
            ts = ts_data['Units Sold']
            
            if len(ts.dropna()) < 30:
                # Not enough data for reliable forecasting
                return self._fallback_prediction(product_id, store_id, forecast_days)
            
            # Use recent data for training (last 180 days or available data)
            recent_ts = ts.tail(min(180, len(ts)))
            
            # Check stationarity
            is_stationary = self.check_stationarity(recent_ts)
            
            # Find best ARIMA order
            if is_stationary:
                best_order = self.find_best_arima_order(recent_ts)
            else:
                best_order = self.find_best_arima_order(recent_ts, max_d=2)
            
            # Train ARIMA model
            model = ARIMA(recent_ts, order=best_order)
            fitted_model = model.fit()
            
            # Generate forecast
            forecast = fitted_model.get_forecast(steps=forecast_days)
            forecast_values = forecast.predicted_mean
            confidence_intervals = forecast.conf_int()
            
            # Calculate model confidence based on residuals
            residuals = fitted_model.resid
            confidence = max(60, min(95, 100 - abs(residuals.std()) * 3))
            
            return {
                'forecast_demand': forecast_values.tolist(),
                'confidence_intervals': confidence_intervals.values.tolist(),
                'model_confidence': round(confidence, 1),
                'model_order': best_order,
                'is_stationary': is_stationary
            }
            
        except Exception as e:
            print(f"Error in ARIMA forecasting for {product_id}: {e}")
            return self._fallback_prediction(product_id, store_id, forecast_days)
    
    def _fallback_prediction(self, product_id, store_id=None, forecast_days=30):
        """Fallback prediction using simple moving average"""
        try:
            ts_data = self.prepare_time_series(product_id, store_id)
            ts = ts_data['Units Sold']
            
            # Use simple moving average of last 7 days
            recent_sales = ts.tail(7).mean()
            if pd.isna(recent_sales) or recent_sales == 0:
                recent_sales = ts.mean() if not ts.empty else 1
            
            # Add some seasonality based on month
            current_month = datetime.now().month
            seasonal_factor = 1 + 0.2 * np.sin(2 * np.pi * current_month / 12)
            
            forecast_demand = [recent_sales * seasonal_factor] * forecast_days
            
            return {
                'forecast_demand': forecast_demand,
                'confidence_intervals': [[d*0.8, d*1.2] for d in forecast_demand],
                'model_confidence': 65.0,
                'model_order': (0, 0, 0),
                'is_stationary': True,
                'method': 'moving_average'
            }
        except:
            # Ultimate fallback
            return {
                'forecast_demand': [1] * forecast_days,
                'confidence_intervals': [[0.5, 1.5]] * forecast_days,
                'model_confidence': 50.0,
                'model_order': (0, 0, 0),
                'is_stationary': True,
                'method': 'default'
            }
    
    def predict_stock_depletion(self, product_id, store_id=None, forecast_days=90):
        """Predict when stock will reach zero"""
        try:
            # Get current inventory level
            if store_id:
                current_data = self.data[
                    (self.data['Product ID'] == product_id) & 
                    (self.data['Store ID'] == store_id)
                ].tail(1)
            else:
                current_data = self.data[self.data['Product ID'] == product_id].tail(1)
            
            if current_data.empty:
                return None
            
            current_stock = current_data['Inventory Level'].iloc[0]
            product_name = current_data['Category'].iloc[0] if 'Category' in current_data.columns else f"Product {product_id}"
            
            # Get demand forecast
            demand_forecast = self.predict_demand(product_id, store_id, forecast_days)
            forecast_values = demand_forecast['forecast_demand']
            
            # Calculate cumulative demand
            cumulative_demand = np.cumsum(forecast_values)
            
            # Find depletion date
            depletion_days = None
            depletion_date = None
            
            for i, cum_demand in enumerate(cumulative_demand):
                if current_stock - cum_demand <= 0:
                    depletion_days = i + 1
                    depletion_date = datetime.now() + timedelta(days=depletion_days)
                    break
            
            # If not depleted within forecast period
            if depletion_days is None:
                depletion_days = forecast_days + 1
                depletion_date = datetime.now() + timedelta(days=depletion_days)
            
            return {
                'product_id': product_id,
                'product_name': product_name,
                'current_stock': int(current_stock),
                'depletion_days': depletion_days,
                'depletion_date': depletion_date.strftime('%B %d, %Y') if depletion_date else None,
                'confidence': demand_forecast['model_confidence'],
                'forecast_demand': forecast_values[:14],  # First 2 weeks
                'cumulative_demand': cumulative_demand[:14].tolist()
            }
            
        except Exception as e:
            print(f"Error predicting stock depletion for {product_id}: {e}")
            return None
    
    def suggest_reorder_quantity(self, product_id, store_id=None, lead_time_days=7, safety_stock_days=14):
        """Suggest optimal reorder quantity"""
        try:
            # Get demand forecast
            forecast_period = lead_time_days + safety_stock_days + 30  # Extra buffer
            demand_forecast = self.predict_demand(product_id, store_id, forecast_period)
            
            # Calculate average daily demand
            daily_demand = np.mean(demand_forecast['forecast_demand'][:30])
            
            # Calculate lead time demand
            lead_time_demand = daily_demand * lead_time_days
            
            # Calculate safety stock
            demand_std = np.std(demand_forecast['forecast_demand'][:30])
            safety_stock = daily_demand * safety_stock_days + (2 * demand_std * np.sqrt(lead_time_days))
            
            # Calculate economic order quantity (EOQ) approximation
            # Assuming annual demand, ordering cost, and holding cost
            annual_demand = daily_demand * 365
            ordering_cost = 50  # Assumed ordering cost
            holding_cost_rate = 0.2  # 20% of item cost
            
            # Get average price for the product
            product_data = self.data[self.data['Product ID'] == product_id]
            avg_price = product_data['Price'].mean()
            holding_cost = avg_price * holding_cost_rate
            
            # EOQ formula
            eoq = np.sqrt((2 * annual_demand * ordering_cost) / holding_cost)
            
            # Total suggested reorder quantity
            suggested_qty = int(lead_time_demand + safety_stock)
            
            # Use EOQ if it's reasonable (between 1x and 3x of suggested quantity)
            if 0.5 * suggested_qty <= eoq <= 3 * suggested_qty:
                suggested_qty = int(eoq)
            
            # Minimum reorder quantity
            min_reorder = int(daily_demand * (lead_time_days + 7))  # At least 1 week buffer
            suggested_qty = max(suggested_qty, min_reorder)
            
            return {
                'suggested_quantity': suggested_qty,
                'daily_demand': round(daily_demand, 2),
                'lead_time_demand': round(lead_time_demand, 2),
                'safety_stock': round(safety_stock, 2),
                'eoq': round(eoq, 2),
                'confidence': demand_forecast['model_confidence'],
                'reasoning': {
                    'lead_time_days': lead_time_days,
                    'safety_stock_days': safety_stock_days,
                    'avg_price': round(avg_price, 2),
                    'annual_demand': round(annual_demand, 2)
                }
            }
            
        except Exception as e:
            print(f"Error calculating reorder quantity for {product_id}: {e}")
            # Fallback calculation
            return {
                'suggested_quantity': 100,
                'daily_demand': 10,
                'lead_time_demand': 70,
                'safety_stock': 140,
                'eoq': 100,
                'confidence': 50.0,
                'reasoning': {
                    'lead_time_days': 7,
                    'safety_stock_days': 14,
                    'avg_price': 50,
                    'annual_demand': 3650
                }
            }
    
    def get_comprehensive_forecast(self, product_id, store_id=None):
        """Get comprehensive forecasting results"""
        try:
            # Get all predictions
            depletion_prediction = self.predict_stock_depletion(product_id, store_id)
            reorder_suggestion = self.suggest_reorder_quantity(product_id, store_id)
            demand_forecast = self.predict_demand(product_id, store_id, 30)
            
            if not depletion_prediction:
                return None
            
            # Determine status based on depletion prediction
            depletion_days = depletion_prediction['depletion_days']
            current_stock = depletion_prediction['current_stock']
            
            if current_stock <= 0:
                status = 'out_of_stock'
            elif depletion_days <= 7:
                status = 'critical'
            elif depletion_days <= 14:
                status = 'urgent'
            elif depletion_days <= 30:
                status = 'warning'
            else:
                status = 'normal'
            
            return {
                'product_id': product_id,
                'product_name': depletion_prediction['product_name'],
                'current_stock': current_stock,
                'status': status,
                'depletion_prediction': depletion_prediction,
                'reorder_suggestion': reorder_suggestion,
                'demand_forecast': demand_forecast,
                'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
        except Exception as e:
            print(f"Error getting comprehensive forecast for {product_id}: {e}")
            return None
    
    def get_all_predictions(self, limit=50):
        """Get predictions for all products"""
        products = self.data['Product ID'].unique()[:limit]
        predictions = []
        
        for product_id in products:
            try:
                prediction = self.get_comprehensive_forecast(product_id)
                if prediction:
                    predictions.append(prediction)
            except Exception as e:
                print(f"Error predicting for {product_id}: {e}")
                continue
        
        # Sort by urgency (depletion days)
        return sorted(predictions, key=lambda x: x['depletion_prediction']['depletion_days'])
    
    def get_dashboard_summary(self):
        """Get summary statistics for dashboard"""
        predictions = self.get_all_predictions(limit=20)  # Limit for performance
        
        if not predictions:
            return {
                'total_items': 0,
                'low_stock_alerts': 0,
                'critical_items': 0,
                'urgent_items': 0,
                'predictions': []
            }
        
        total_items = len(predictions)
        low_stock_alerts = len([p for p in predictions if p['status'] in ['critical', 'urgent', 'warning']])
        critical_items = len([p for p in predictions if p['status'] == 'critical'])
        urgent_items = len([p for p in predictions if p['status'] == 'urgent'])
        
        return {
            'total_items': total_items,
            'low_stock_alerts': low_stock_alerts,
            'critical_items': critical_items,
            'urgent_items': urgent_items,
            'predictions': predictions[:5]  # Top 5 most urgent
        }

# Flask API endpoints
from flask import Flask, jsonify, request
from flask_cors import CORS
import json

app = Flask(__name__)
CORS(app)

# Initialize the forecaster
forecaster = RetailInventoryForecaster()

@app.route('/api/products', methods=['GET'])
def get_products():
    """Get list of available products"""
    try:
        products = forecaster.get_product_list()
        return jsonify({'success': True, 'data': products})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/forecast/<product_id>', methods=['GET'])
def get_forecast(product_id):
    """Get comprehensive forecast for a specific product"""
    try:
        store_id = request.args.get('store_id')
        prediction = forecaster.get_comprehensive_forecast(product_id, store_id)
        if prediction:
            return jsonify({'success': True, 'data': prediction})
        else:
            return jsonify({'success': False, 'error': 'Product not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/predictions', methods=['GET'])
def get_predictions():
    """Get all predictions"""
    try:
        limit = request.args.get('limit', 50, type=int)
        predictions = forecaster.get_all_predictions(limit)
        return jsonify({'success': True, 'data': predictions})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/dashboard', methods=['GET'])
def get_dashboard():
    """Get dashboard summary"""
    try:
        summary = forecaster.get_dashboard_summary()
        return jsonify({'success': True, 'data': summary})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/demand-forecast/<product_id>', methods=['GET'])
def get_demand_forecast(product_id):
    """Get demand forecast for a specific product"""
    try:
        store_id = request.args.get('store_id')
        days = request.args.get('days', 30, type=int)
        forecast = forecaster.predict_demand(product_id, store_id, days)
        return jsonify({'success': True, 'data': forecast})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/stock-depletion/<product_id>', methods=['GET'])
def get_stock_depletion(product_id):
    """Get stock depletion prediction for a specific product"""
    try:
        store_id = request.args.get('store_id')
        days = request.args.get('days', 90, type=int)
        prediction = forecaster.predict_stock_depletion(product_id, store_id, days)
        if prediction:
            return jsonify({'success': True, 'data': prediction})
        else:
            return jsonify({'success': False, 'error': 'Product not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/reorder-suggestion/<product_id>', methods=['GET'])
def get_reorder_suggestion(product_id):
    """Get reorder quantity suggestion for a specific product"""
    try:
        store_id = request.args.get('store_id')
        lead_time = request.args.get('lead_time', 7, type=int)
        safety_stock = request.args.get('safety_stock', 14, type=int)
        suggestion = forecaster.suggest_reorder_quantity(product_id, store_id, lead_time, safety_stock)
        return jsonify({'success': True, 'data': suggestion})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting Retail Inventory Forecasting Service...")
    print("Available endpoints:")
    print("- GET /api/products - List all products")
    print("- GET /api/forecast/<product_id> - Comprehensive forecast")
    print("- GET /api/predictions - All predictions")
    print("- GET /api/dashboard - Dashboard summary")
    print("- GET /api/demand-forecast/<product_id> - Demand forecast")
    print("- GET /api/stock-depletion/<product_id> - Stock depletion prediction")
    print("- GET /api/reorder-suggestion/<product_id> - Reorder quantity suggestion")
    
    app.run(debug=True, port=5001)
