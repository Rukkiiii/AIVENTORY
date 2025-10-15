# Flask App for Inventory Management
from flask import Flask, jsonify, request
from flask_cors import CORS
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings("ignore")

app = Flask(__name__)
CORS(app)

# Global variables
data = None
products = None

def load_data():
    """Load retail store data"""
    global data, products
    try:
        data = pd.read_csv('retail_store_inventory_10k.csv')
        data['Date'] = pd.to_datetime(data['Date'])
        
        # Get product list
        products = data.groupby('Product ID').agg({
            'Category': 'first',
            'Inventory Level': 'last',
            'Units Sold': 'mean',
            'Price': 'mean'
        }).reset_index()
        
        print(f"✅ Data loaded: {len(data)} records, {len(products)} products")
        return True
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return False

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'data_loaded': data is not None
    })

@app.route('/api/products', methods=['GET'])
def get_products():
    """Get list of all products"""
    if products is None:
        return jsonify({'success': False, 'error': 'Data not loaded'}), 500
    
    return jsonify({
        'success': True,
        'data': products.to_dict('records')
    })

@app.route('/api/product/<product_id>', methods=['GET'])
def get_product_details(product_id):
    """Get details for a specific product"""
    if data is None:
        return jsonify({'success': False, 'error': 'Data not loaded'}), 500
    
    try:
        product_data = data[data['Product ID'] == product_id]
        if product_data.empty:
            return jsonify({'success': False, 'error': 'Product not found'}), 404
        
        # Get latest information
        latest = product_data.iloc[-1]
        
        # Calculate statistics
        stats = {
            'product_id': product_id,
            'category': latest['Category'],
            'current_stock': int(latest['Inventory Level']),
            'avg_price': round(product_data['Price'].mean(), 2),
            'avg_daily_sales': round(product_data['Units Sold'].mean(), 2),
            'total_sales': int(product_data['Units Sold'].sum()),
            'last_updated': latest['Date'].strftime('%Y-%m-%d'),
            'stores': product_data['Store ID'].nunique(),
            'regions': product_data['Region'].nunique()
        }
        
        return jsonify({'success': True, 'data': stats})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/sales/<product_id>', methods=['GET'])
def get_sales_data(product_id):
    """Get sales data for a product"""
    if data is None:
        return jsonify({'success': False, 'error': 'Data not loaded'}), 500
    
    try:
        product_data = data[data['Product ID'] == product_id].copy()
        if product_data.empty:
            return jsonify({'success': False, 'error': 'Product not found'}), 404
        
        # Sort by date
        product_data = product_data.sort_values('Date')
        
        # Prepare time series data
        sales_data = []
        for _, row in product_data.iterrows():
            sales_data.append({
                'date': row['Date'].strftime('%Y-%m-%d'),
                'units_sold': int(row['Units Sold']),
                'inventory_level': int(row['Inventory Level']),
                'price': round(row['Price'], 2),
                'discount': round(row['Discount'], 2),
                'store_id': row['Store ID'],
                'region': row['Region']
            })
        
        return jsonify({'success': True, 'data': sales_data})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/dashboard', methods=['GET'])
def get_dashboard_data():
    """Get dashboard summary data"""
    if data is None:
        return jsonify({'success': False, 'error': 'Data not loaded'}), 500
    
    try:
        # Calculate summary statistics
        total_products = data['Product ID'].nunique()
        total_stores = data['Store ID'].nunique()
        total_sales = int(data['Units Sold'].sum())
        avg_daily_sales = round(data['Units Sold'].mean(), 2)
        
        # Low stock products (inventory < 50)
        low_stock_products = data.groupby('Product ID')['Inventory Level'].last()
        low_stock_count = len(low_stock_products[low_stock_products < 50])
        
        # Top selling products
        top_products = data.groupby('Product ID')['Units Sold'].sum().sort_values(ascending=False).head(5)
        top_products_list = []
        for product_id, sales in top_products.items():
            product_info = products[products['Product ID'] == product_id].iloc[0]
            top_products_list.append({
                'product_id': product_id,
                'category': product_info['Category'],
                'total_sales': int(sales),
                'avg_price': round(product_info['Price'], 2)
            })
        
        dashboard_data = {
            'total_products': total_products,
            'total_stores': total_stores,
            'total_sales': total_sales,
            'avg_daily_sales': avg_daily_sales,
            'low_stock_products': low_stock_count,
            'top_products': top_products_list,
            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        return jsonify({'success': True, 'data': dashboard_data})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/forecast/<product_id>', methods=['GET'])
def get_forecast(product_id):
    """Get simple forecast for a product"""
    if data is None:
        return jsonify({'success': False, 'error': 'Data not loaded'}), 500
    
    try:
        product_data = data[data['Product ID'] == product_id]
        if product_data.empty:
            return jsonify({'success': False, 'error': 'Product not found'}), 404
        
        # Simple forecast using moving average
        recent_sales = product_data['Units Sold'].tail(7).mean()
        current_stock = product_data['Inventory Level'].iloc[-1]
        
        # Calculate depletion
        if recent_sales > 0:
            depletion_days = int(current_stock / recent_sales)
            depletion_date = datetime.now() + timedelta(days=depletion_days)
        else:
            depletion_days = 999
            depletion_date = None
        
        # Simple reorder suggestion
        reorder_qty = int(recent_sales * 30)  # 30 days of demand
        
        forecast_data = {
            'product_id': product_id,
            'current_stock': int(current_stock),
            'avg_daily_demand': round(recent_sales, 2),
            'depletion_days': depletion_days,
            'depletion_date': depletion_date.strftime('%Y-%m-%d') if depletion_date else None,
            'suggested_reorder': reorder_qty,
            'confidence': 75.0
        }
        
        return jsonify({'success': True, 'data': forecast_data})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Starting Inventory Management API...")
    
    # Load data
    if load_data():
        print("📊 Data loaded successfully")
        print("🌐 API available at: http://localhost:5003")
        print("\nAvailable endpoints:")
        print("- GET /api/health - Health check")
        print("- GET /api/products - List all products")
        print("- GET /api/product/<id> - Product details")
        print("- GET /api/sales/<id> - Sales data")
        print("- GET /api/dashboard - Dashboard summary")
        print("- GET /api/forecast/<id> - Simple forecast")
        
        app.run(debug=True, port=5003, host='0.0.0.0')
    else:
        print("❌ Failed to load data")
