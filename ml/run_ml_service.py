#!/usr/bin/env python3
"""
Run the Motorcycle Parts AI ARIMA Forecasting Service.
"""

from motorcycle_inventory_forecasting_service import app, forecaster

def main():
    """Main function to run the Flask ML service"""
    print("🏍️  Starting Motorcycle Parts AI ARIMA Forecasting Service...")
    print(f"📊 Loaded {len(forecaster.inventory_data)} motorcycle parts")
    print(f"🤖 Trained {len(forecaster.models)} ARIMA models")
    print("\n🚀 Service running on http://127.0.0.1:5001")
    app.run(host='127.0.0.1', port=5001, debug=True)

if __name__ == "__main__":
    main()
