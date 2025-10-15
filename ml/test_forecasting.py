# Test script for the retail forecasting service
import sys
import os

# Add the current directory to the path so we can import the service
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from retail_forecasting_service import RetailInventoryForecaster

def test_forecasting_service():
    """Test the retail forecasting service with sample data"""
    print("Testing Retail Inventory Forecasting Service...")
    print("=" * 50)
    
    try:
        # Initialize the forecaster
        forecaster = RetailInventoryForecaster()
        
        # Test 1: Get product list
        print("\n1. Testing product list...")
        products = forecaster.get_product_list()
        print(f"Found {len(products)} products")
        if products:
            print(f"Sample product: {products[0]}")
        
        # Test 2: Test demand forecasting for a specific product
        print("\n2. Testing demand forecasting...")
        test_product_id = 'P0008'  # Use a product from the dataset
        demand_forecast = forecaster.predict_demand(test_product_id, forecast_days=14)
        print(f"Demand forecast for {test_product_id}:")
        print(f"  Forecast values: {demand_forecast['forecast_demand'][:7]}...")  # First 7 days
        print(f"  Model confidence: {demand_forecast['model_confidence']}%")
        print(f"  Model order: {demand_forecast['model_order']}")
        
        # Test 3: Test stock depletion prediction
        print("\n3. Testing stock depletion prediction...")
        depletion_prediction = forecaster.predict_stock_depletion(test_product_id)
        if depletion_prediction:
            print(f"Stock depletion prediction for {test_product_id}:")
            print(f"  Current stock: {depletion_prediction['current_stock']}")
            print(f"  Depletion days: {depletion_prediction['depletion_days']}")
            print(f"  Depletion date: {depletion_prediction['depletion_date']}")
            print(f"  Confidence: {depletion_prediction['confidence']}%")
        else:
            print(f"No depletion prediction available for {test_product_id}")
        
        # Test 4: Test reorder quantity suggestion
        print("\n4. Testing reorder quantity suggestion...")
        reorder_suggestion = forecaster.suggest_reorder_quantity(test_product_id)
        print(f"Reorder suggestion for {test_product_id}:")
        print(f"  Suggested quantity: {reorder_suggestion['suggested_quantity']}")
        print(f"  Daily demand: {reorder_suggestion['daily_demand']}")
        print(f"  Lead time demand: {reorder_suggestion['lead_time_demand']}")
        print(f"  Safety stock: {reorder_suggestion['safety_stock']}")
        print(f"  EOQ: {reorder_suggestion['eoq']}")
        
        # Test 5: Test comprehensive forecast
        print("\n5. Testing comprehensive forecast...")
        comprehensive_forecast = forecaster.get_comprehensive_forecast(test_product_id)
        if comprehensive_forecast:
            print(f"Comprehensive forecast for {test_product_id}:")
            print(f"  Product name: {comprehensive_forecast['product_name']}")
            print(f"  Current stock: {comprehensive_forecast['current_stock']}")
            print(f"  Status: {comprehensive_forecast['status']}")
            print(f"  Last updated: {comprehensive_forecast['last_updated']}")
        else:
            print(f"No comprehensive forecast available for {test_product_id}")
        
        # Test 6: Test dashboard summary
        print("\n6. Testing dashboard summary...")
        dashboard_summary = forecaster.get_dashboard_summary()
        print(f"Dashboard summary:")
        print(f"  Total items: {dashboard_summary['total_items']}")
        print(f"  Low stock alerts: {dashboard_summary['low_stock_alerts']}")
        print(f"  Critical items: {dashboard_summary['critical_items']}")
        print(f"  Urgent items: {dashboard_summary['urgent_items']}")
        
        print("\n" + "=" * 50)
        print("✅ All tests completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_forecasting_service()
