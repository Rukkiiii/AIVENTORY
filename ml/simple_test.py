#!/usr/bin/env python3
"""
Simple test to verify the forecasting service works
"""

import sys
import os

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_basic_functionality():
    """Test basic functionality without starting the web server"""
    print("Testing basic forecasting functionality...")
    
    try:
        from retail_forecasting_service import RetailInventoryForecaster
        
        # Initialize the forecaster
        print("1. Initializing forecaster...")
        forecaster = RetailInventoryForecaster()
        print("✅ Forecaster initialized successfully")
        
        # Test getting product list
        print("2. Testing product list...")
        products = forecaster.get_product_list()
        print(f"✅ Found {len(products)} products")
        
        if products:
            # Test with the first product
            test_product = products[0]['Product ID']
            print(f"3. Testing with product: {test_product}")
            
            # Test demand forecast
            print("4. Testing demand forecast...")
            demand_forecast = forecaster.predict_demand(test_product, forecast_days=7)
            print(f"✅ Demand forecast: {demand_forecast['forecast_demand'][:3]}...")
            
            # Test stock depletion
            print("5. Testing stock depletion...")
            depletion = forecaster.predict_stock_depletion(test_product)
            if depletion:
                print(f"✅ Stock depletion: {depletion['depletion_days']} days")
            else:
                print("⚠️ No depletion prediction available")
            
            # Test reorder suggestion
            print("6. Testing reorder suggestion...")
            reorder = forecaster.suggest_reorder_quantity(test_product)
            print(f"✅ Reorder suggestion: {reorder['suggested_quantity']} units")
            
            print("\n🎉 All tests passed! The forecasting service is working.")
            return True
        else:
            print("❌ No products found in dataset")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_basic_functionality()
    if success:
        print("\n✅ The forecasting service is ready to run!")
        print("Next step: Start the web server with: python retail_forecasting_service.py")
    else:
        print("\n❌ There are issues with the forecasting service that need to be fixed.")
