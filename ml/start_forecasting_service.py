#!/usr/bin/env python3
"""
Startup script for the Retail Inventory Forecasting Service
"""

import os
import sys
import subprocess

def check_dependencies():
    """Check if required dependencies are installed"""
    required_packages = [
        'pandas',
        'numpy', 
        'statsmodels',
        'scikit-learn',
        'flask',
        'flask-cors'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"Missing required packages: {', '.join(missing_packages)}")
        print("Installing missing packages...")
        
        for package in missing_packages:
            try:
                subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
                print(f"✅ Installed {package}")
            except subprocess.CalledProcessError:
                print(f"❌ Failed to install {package}")
                return False
    
    return True

def check_data_file():
    """Check if the retail store data file exists"""
    data_file = 'retail_store_inventory_10k.csv'
    if not os.path.exists(data_file):
        print(f"❌ Data file not found: {data_file}")
        print("Please ensure the retail_store_inventory_10k.csv file is in the ml directory")
        return False
    
    print(f"✅ Data file found: {data_file}")
    return True

def start_service():
    """Start the forecasting service"""
    print("\n🚀 Starting Retail Inventory Forecasting Service...")
    print("=" * 60)
    print("Service will be available at: http://localhost:5001")
    print("\nAvailable endpoints:")
    print("- GET /api/products - List all products")
    print("- GET /api/forecast/<product_id> - Comprehensive forecast")
    print("- GET /api/predictions - All predictions")
    print("- GET /api/dashboard - Dashboard summary")
    print("- GET /api/demand-forecast/<product_id> - Demand forecast")
    print("- GET /api/stock-depletion/<product_id> - Stock depletion prediction")
    print("- GET /api/reorder-suggestion/<product_id> - Reorder quantity suggestion")
    print("\nPress Ctrl+C to stop the service")
    print("=" * 60)
    
    try:
        from retail_forecasting_service import app
        app.run(debug=True, port=5001, host='0.0.0.0')
    except KeyboardInterrupt:
        print("\n\n🛑 Service stopped by user")
    except Exception as e:
        print(f"\n❌ Error starting service: {e}")
        return False
    
    return True

def main():
    """Main function"""
    print("🏪 Retail Inventory Forecasting Service")
    print("=" * 40)
    
    # Check dependencies
    if not check_dependencies():
        print("❌ Failed to install dependencies")
        return
    
    # Check data file
    if not check_data_file():
        return
    
    # Start service
    start_service()

if __name__ == "__main__":
    main()
