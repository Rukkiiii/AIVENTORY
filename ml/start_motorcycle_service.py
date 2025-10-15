#!/usr/bin/env python3
"""
Start the Motorcycle Parts AI ARIMA Forecasting Service
"""

import subprocess
import sys
import os

def start_service():
    """Start the motorcycle parts forecasting service"""
    try:
        print("🏍️ Starting Motorcycle Parts AI ARIMA Forecasting Service...")
        print("📊 This service connects your inventory to accurate AI predictions")
        print("🤖 Using ARIMA time series models for stock depletion forecasting")
        print("=" * 60)
        
        # Change to the ml directory
        os.chdir(os.path.dirname(os.path.abspath(__file__)))
        
        # Start the service
        subprocess.run([sys.executable, "motorcycle_inventory_forecasting_service.py"])
        
    except KeyboardInterrupt:
        print("\n🛑 Service stopped by user")
    except Exception as e:
        print(f"❌ Error starting service: {e}")

if __name__ == "__main__":
    start_service()

