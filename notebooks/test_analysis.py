# Simple Jupyter Notebook for Testing Analysis
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import sys
import os

# Add src directory to path
sys.path.append('../src')

# Import our custom modules
try:
    from data_cleaning import AirbnbDataCleaner
    from eda_analysis import AirbnbEDA
    from visualizations import AirbnbVisualizer
    print("✅ All modules imported successfully!")
except ImportError as e:
    print(f"❌ Error importing modules: {e}")

# Test with sample data
print("📊 Airbnb Analysis Testing Notebook")
print("="*50)

# 1. Test Data Cleaning
print("\n1. Testing Data Cleaning Module...")
data_path = "../data/raw/your_data_file.xlsx"  # Update this path

if os.path.exists(data_path):
    cleaner = AirbnbDataCleaner(data_path)
    
    if cleaner.load_data():
        print("✅ Data loaded successfully")
        
        # Analyze data quality
        cleaner.analyze_data_quality()
        
        # Clean data
        cleaned_data = cleaner.clean_data()
        
        if cleaned_data is not None:
            # Save cleaned data
            cleaned_path = "../data/processed/cleaned_data.csv"
            cleaner.save_cleaned_data(cleaned_path)
            print("✅ Data cleaning complete!")
        else:
            print("❌ Data cleaning failed")
    else:
        print("❌ Failed to load data")
else:
    print(f"❌ Data file not found: {data_path}")
    print("Please place your Airbnb dataset in the data/raw/ folder")

# 2. Test EDA Analysis (only if cleaning was successful)
cleaned_data_path = "../data/processed/cleaned_data.csv"

if os.path.exists(cleaned_data_path):
    print("\n2. Testing EDA Analysis Module...")
    
    eda = AirbnbEDA(cleaned_data_path)
    
    if eda.load_data():
        print("✅ Cleaned data loaded for EDA")
        
        # Run basic statistics
        eda.basic_statistics()
        
        # Run key analyses
        eda.analyze_property_types()
        eda.analyze_neighbourhood_listings()
        eda.analyze_neighbourhood_prices()
        
        # Generate summary
        results = eda.generate_summary_report()
        print("✅ EDA analysis complete!")
    else:
        print("❌ Failed to load cleaned data")
else:
    print("❌ Cleaned data not found. Run data cleaning first.")

# 3. Test Visualizations (only if EDA was successful)
if os.path.exists(cleaned_data_path):
    print("\n3. Testing Visualization Module...")
    
    viz = AirbnbVisualizer(cleaned_data_path)
    
    if viz.load_data():
        print("✅ Data loaded for visualization")
        
        # Create sample charts
        try:
            viz.create_property_types_chart()
            print("✅ Property types chart created")
        except Exception as e:
            print(f"⚠️ Property types chart failed: {e}")
        
        try:
            viz.create_neighbourhood_listings_chart()
            print("✅ Neighbourhood chart created")
        except Exception as e:
            print(f"⚠️ Neighbourhood chart failed: {e}")
        
        print("✅ Visualization testing complete!")
    else:
        print("❌ Failed to load data for visualization")

print("\n" + "="*50)
print("🎉 Testing Complete!")
print("If all tests passed, your analysis pipeline is ready!")
print("Run the Flask app with: python ../app.py")