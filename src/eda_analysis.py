# Fixed EDA Analysis Module with Correct Method Names

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

class AirbnbEDA:
    """
    Comprehensive Exploratory Data Analysis for Airbnb data
    """
    
    def __init__(self, data_path):
        """Initialize with cleaned data"""
        self.data_path = data_path
        self.df = None
        self.analysis_results = {}
        
    def load_data(self):
        """Load the cleaned dataset"""
        try:
            print("Loading cleaned dataset for EDA...")
            self.df = pd.read_csv(self.data_path)
            print(f"✓ Dataset loaded successfully!")
            print(f"  Shape: {self.df.shape}")
            return True
        except Exception as e:
            print(f"✗ Error loading dataset: {e}")
            return False
    
    def basic_statistics(self):
        """Generate basic statistics"""
        if self.df is None:
            print("Please load data first!")
            return
        
        print("\n" + "="*60)
        print("BASIC STATISTICS")
        print("="*60)
        
        print(f"Total Records: {len(self.df):,}")
        print(f"Total Columns: {len(self.df.columns)}")
        
        # Numeric columns statistics
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            print(f"\nNUMERIC COLUMNS SUMMARY:")
            print(self.df[numeric_cols].describe().round(2))
        
        # Categorical columns
        categorical_cols = self.df.select_dtypes(include=['object']).columns
        print(f"\nCATEGORICAL COLUMNS:")
        for col in categorical_cols:
            unique_count = self.df[col].nunique()
            print(f"  {col}: {unique_count} unique values")
    
    def analyze_property_types(self):
        """Question 1: What are the different property types in the Dataset?"""
        print("\n" + "="*60)
        print("QUESTION 1: PROPERTY TYPES ANALYSIS")
        print("="*60)
        
        if 'room type' not in self.df.columns:
            print("❌ 'room type' column not found!")
            return
        
        property_types = self.df['room type'].value_counts()
        property_percentage = (property_types / len(self.df) * 100).round(2)
        
        print("PROPERTY TYPES (ROOM TYPES):")
        for room_type, count in property_types.items():
            percentage = property_percentage[room_type]
            print(f"  {room_type}: {count:,} listings ({percentage}%)")
        
        # Store results
        self.analysis_results['property_types'] = {
            'counts': property_types.to_dict(),
            'percentages': property_percentage.to_dict()
        }
        
        return property_types
    
    def analyze_neighbourhood_listings(self):
        """Question 2: Which neighborhood group has the highest number of listings?"""
        print("\n" + "="*60)
        print("QUESTION 2: NEIGHBOURHOOD GROUP LISTINGS")
        print("="*60)
        
        if 'neighbourhood group' not in self.df.columns:
            print("❌ 'neighbourhood group' column not found!")
            return
        
        neighbourhood_listings = self.df['neighbourhood group'].value_counts()
        
        print("LISTINGS BY NEIGHBOURHOOD GROUP:")
        for neighbourhood, count in neighbourhood_listings.items():
            percentage = (count / len(self.df) * 100)
            print(f"  {neighbourhood}: {count:,} listings ({percentage:.1f}%)")
        
        print(f"\n🏆 WINNER: {neighbourhood_listings.index[0]} with {neighbourhood_listings.iloc[0]:,} listings")
        
        # Store results
        self.analysis_results['neighbourhood_listings'] = neighbourhood_listings.to_dict()
        
        return neighbourhood_listings
    
    def analyze_neighbourhood_prices(self):
        """Question 3: Which neighborhood group has the highest average prices?"""
        print("\n" + "="*60)
        print("QUESTION 3: AVERAGE PRICES BY NEIGHBOURHOOD")
        print("="*60)
        
        if 'neighbourhood group' not in self.df.columns or 'price' not in self.df.columns:
            print("❌ Required columns not found!")
            return
        
        # Remove rows with missing prices
        df_prices = self.df.dropna(subset=['price', 'neighbourhood group'])
        
        price_stats = df_prices.groupby('neighbourhood group')['price'].agg([
            'mean', 'median', 'std', 'min', 'max', 'count'
        ]).round(2).sort_values('mean', ascending=False)
        
        print("PRICE STATISTICS BY NEIGHBOURHOOD GROUP:")
        print(price_stats)
        
        print(f"\n🏆 HIGHEST AVERAGE PRICE: {price_stats.index[0]} (${price_stats.iloc[0]['mean']:.0f})")
        print(f"🥉 LOWEST AVERAGE PRICE: {price_stats.index[-1]} (${price_stats.iloc[-1]['mean']:.0f})")
        
        # Store results
        self.analysis_results['neighbourhood_prices'] = price_stats.to_dict()
        
        return price_stats
    
    def analyze_construction_year_price(self):
        """Question 4: Is there a relationship between construction year and price?"""
        print("\n" + "="*60)
        print("QUESTION 4: CONSTRUCTION YEAR vs PRICE RELATIONSHIP")
        print("="*60)
        
        if 'Construction year' not in self.df.columns or 'price' not in self.df.columns:
            print("❌ Required columns not found!")
            return
        
        # Remove missing values
        df_construction = self.df.dropna(subset=['Construction year', 'price'])
        
        if len(df_construction) == 0:
            print("❌ No data available for analysis!")
            return
        
        print(f"Records with construction year data: {len(df_construction):,}")
        
        # Group by decade for better analysis
        df_construction['decade'] = (df_construction['Construction year'] // 10) * 10
        decade_prices = df_construction.groupby('decade')['price'].agg([
            'mean', 'median', 'count'
        ]).round(2)
        
        # Filter decades with sufficient data
        decade_prices = decade_prices[decade_prices['count'] >= 10]
        decade_prices = decade_prices.sort_values('decade')
        
        print("AVERAGE PRICES BY CONSTRUCTION DECADE:")
        print(decade_prices)
        
        # Calculate correlation
        correlation = df_construction['Construction year'].corr(df_construction['price'])
        print(f"\n📊 CORRELATION COEFFICIENT: {correlation:.3f}")
        
        if abs(correlation) > 0.3:
            print("🔍 MODERATE to STRONG correlation detected")
        elif abs(correlation) > 0.1:
            print("🔍 WEAK correlation detected")
        else:
            print("🔍 NO significant correlation detected")
        
        # Store results
        self.analysis_results['construction_price'] = {
            'decade_stats': decade_prices.to_dict(),
            'correlation': correlation
        }
        
        return decade_prices, correlation
    
    def analyze_top_hosts(self):
        """Question 5: Who are the top 10 hosts by calculated host listing count?"""
        print("\n" + "="*60)
        print("QUESTION 5: TOP 10 HOSTS BY LISTING COUNT")
        print("="*60)
        
        required_cols = ['host name', 'calculated host listings count']
        if not all(col in self.df.columns for col in required_cols):
            print("❌ Required columns not found!")
            return
        
        # Remove missing values and get top hosts
        df_hosts = self.df.dropna(subset=required_cols)
        top_hosts = df_hosts.nlargest(10, 'calculated host listings count')[
            ['host name', 'calculated host listings count', 'neighbourhood group']
        ]
        
        print("TOP 10 HOSTS:")
        for idx, row in top_hosts.iterrows():
            name = row['host name']
            count = row['calculated host listings count']
            neighbourhood = row.get('neighbourhood group', 'Unknown')
            print(f"  {name}: {count:.0f} listings ({neighbourhood})")
        
        # Store results
        self.analysis_results['top_hosts'] = top_hosts.to_dict('records')
        
        return top_hosts
    
    def analyze_host_identity_verification(self):
        """Question 6: Are hosts with verified identities more likely to receive positive reviews?"""
        print("\n" + "="*60)
        print("QUESTION 6: HOST IDENTITY VERIFICATION vs REVIEWS")
        print("="*60)
        
        required_cols = ['host_identity_verified', 'review rate number']
        if not all(col in self.df.columns for col in required_cols):
            print("❌ Required columns not found!")
            return
        
        # Remove missing values
        df_verification = self.df.dropna(subset=required_cols)
        
        if len(df_verification) == 0:
            print("❌ No data available for analysis!")
            return
        
        verification_stats = df_verification.groupby('host_identity_verified')['review rate number'].agg([
            'mean', 'median', 'std', 'count'
        ]).round(3)
        
        print("REVIEW STATISTICS BY VERIFICATION STATUS:")
        print(verification_stats)
        
        # Statistical comparison
        verified = df_verification[df_verification['host_identity_verified'] == 'verified']['review rate number']
        unconfirmed = df_verification[df_verification['host_identity_verified'] == 'unconfirmed']['review rate number']
        
        if len(verified) > 0 and len(unconfirmed) > 0:
            diff = verified.mean() - unconfirmed.mean()
            print(f"\n📊 AVERAGE RATING DIFFERENCE: {diff:.3f}")
            
            if abs(diff) > 0.1:
                print("🔍 Notable difference detected")
            else:
                print("🔍 No significant difference detected")
        
        # Store results
        self.analysis_results['identity_verification'] = verification_stats.to_dict()
        
        return verification_stats
    
    def analyze_price_service_fee_correlation(self):
        """Question 7: Is there a correlation between price and service fee?"""
        print("\n" + "="*60)
        print("QUESTION 7: PRICE vs SERVICE FEE CORRELATION")
        print("="*60)
        
        required_cols = ['price', 'service fee']
        if not all(col in self.df.columns for col in required_cols):
            print("❌ Required columns not found!")
            return
        
        # Remove missing values
        df_price_service = self.df.dropna(subset=required_cols)
        
        if len(df_price_service) < 10:
            print("❌ Insufficient data for analysis!")
            return
        
        # Calculate correlation
        correlation = df_price_service['price'].corr(df_price_service['service fee'])
        print(f"CORRELATION COEFFICIENT: {correlation:.3f}")
        
        # Interpret correlation
        if abs(correlation) > 0.8:
            strength = "VERY STRONG"
        elif abs(correlation) > 0.6:
            strength = "STRONG"
        elif abs(correlation) > 0.4:
            strength = "MODERATE"
        elif abs(correlation) > 0.2:
            strength = "WEAK"
        else:
            strength = "VERY WEAK"
        
        direction = "POSITIVE" if correlation > 0 else "NEGATIVE"
        print(f"📊 INTERPRETATION: {strength} {direction} correlation")
        
        # Service fee by price ranges
        df_price_service['price_range'] = pd.cut(df_price_service['price'], bins=5)
        price_range_fees = df_price_service.groupby('price_range')['service fee'].mean().round(2)
        
        print(f"\nAVERAGE SERVICE FEE BY PRICE RANGE:")
        for range_val, fee in price_range_fees.items():
            print(f"  {range_val}: ${fee}")
        
        # Store results
        self.analysis_results['price_service_correlation'] = {
            'correlation': correlation,
            'strength': strength,
            'direction': direction,
            'range_analysis': price_range_fees.to_dict()
        }
        
        return correlation, price_range_fees
    
    def analyze_reviews_by_location_room_type(self):
        """Question 8: Average review rate by neighbourhood group and room type"""
        print("\n" + "="*60)
        print("QUESTION 8: REVIEWS BY LOCATION & ROOM TYPE")
        print("="*60)
        
        required_cols = ['neighbourhood group', 'room type', 'review rate number']
        if not all(col in self.df.columns for col in required_cols):
            print("❌ Required columns not found!")
            return
        
        # Remove missing values
        df_reviews = self.df.dropna(subset=required_cols)
        
        # Group by neighbourhood and room type
        review_analysis = df_reviews.groupby(['neighbourhood group', 'room type'])['review rate number'].agg([
            'mean', 'median', 'count'
        ]).round(2)
        
        # Filter combinations with sufficient data (at least 5 reviews)
        review_analysis = review_analysis[review_analysis['count'] >= 5]
        review_analysis = review_analysis.sort_values('mean', ascending=False)
        
        print("AVERAGE REVIEW RATINGS BY NEIGHBOURHOOD & ROOM TYPE:")
        print(review_analysis)
        
        # Find best and worst combinations
        if not review_analysis.empty:
            best = review_analysis.index[0]
            worst = review_analysis.index[-1]
            print(f"\n🏆 HIGHEST RATED: {best[1]} in {best[0]} ({review_analysis.iloc[0]['mean']:.2f} stars)")
            print(f"🔻 LOWEST RATED: {worst[1]} in {worst[0]} ({review_analysis.iloc[-1]['mean']:.2f} stars)")
        
        # Store results
        self.analysis_results['reviews_by_location_room'] = review_analysis.to_dict()
        
        return review_analysis
    
    def analyze_host_listings_availability(self):
        """Question 9: Host listings count vs availability relationship"""
        print("\n" + "="*60)
        print("QUESTION 9: HOST LISTINGS vs AVAILABILITY")
        print("="*60)
        
        required_cols = ['calculated host listings count', 'availability 365']
        if not all(col in self.df.columns for col in required_cols):
            print("❌ Required columns not found!")
            return
        
        # Remove missing values
        df_availability = self.df.dropna(subset=required_cols)
        
        if len(df_availability) < 10:
            print("❌ Insufficient data for analysis!")
            return
        
        # Create host categories
        df_availability['host_category'] = pd.cut(
            df_availability['calculated host listings count'], 
            bins=[0, 1, 5, 10, 50, float('inf')],
            labels=['Single Host', '2-5 listings', '6-10 listings', '11-50 listings', '50+ listings']
        )
        
        # Analyze availability by host category
        availability_analysis = df_availability.groupby('host_category')['availability 365'].agg([
            'mean', 'median', 'count'
        ]).round(2)
        
        print("AVAILABILITY BY HOST CATEGORY:")
        print(availability_analysis)
        
        # Calculate correlation
        correlation = df_availability['calculated host listings count'].corr(df_availability['availability 365'])
        print(f"\n📊 CORRELATION COEFFICIENT: {correlation:.3f}")
        
        # Store results
        self.analysis_results['host_availability'] = {
            'category_analysis': availability_analysis.to_dict(),
            'correlation': correlation
        }
        
        return availability_analysis, correlation
    
    def generate_summary_report(self):
        """Generate a comprehensive summary report"""
        if not self.analysis_results:
            print("❌ No analysis results available. Run the analysis methods first!")
            return
        
        print("\n" + "="*80)
        print("COMPREHENSIVE EDA SUMMARY REPORT")
        print("="*80)
        
        print(f"Dataset Overview:")
        print(f"  • Total Records Analyzed: {len(self.df):,}")
        print(f"  • Total Columns: {len(self.df.columns)}")
        
        if 'price' in self.df.columns:
            price_stats = self.df['price'].describe()
            print(f"  • Price Range: ${price_stats['min']:.0f} - ${price_stats['max']:,.0f}")
            print(f"  • Average Price: ${price_stats['mean']:.0f}")
        
        # Key findings from each analysis
        print(f"\n🔍 KEY FINDINGS:")
        
        if 'property_types' in self.analysis_results:
            top_property = max(self.analysis_results['property_types']['counts'], 
                              key=self.analysis_results['property_types']['counts'].get)
            print(f"  • Most Common Property Type: {top_property}")
        
        if 'neighbourhood_listings' in self.analysis_results:
            top_neighbourhood = max(self.analysis_results['neighbourhood_listings'], 
                                  key=self.analysis_results['neighbourhood_listings'].get)
            print(f"  • Highest Listing Count: {top_neighbourhood}")
        
        if 'price_service_correlation' in self.analysis_results:
            corr = self.analysis_results['price_service_correlation']['correlation']
            print(f"  • Price-Service Fee Correlation: {corr:.3f}")
        
        print(f"\n✅ EDA Analysis Complete!")
        
        return self.analysis_results
    
    def save_results(self, output_path):
        """Save analysis results to file"""
        try:
            import json
            with open(output_path, 'w') as f:
                # Convert numpy types to Python types for JSON serialization
                results_serializable = {}
                for key, value in self.analysis_results.items():
                    if isinstance(value, dict):
                        results_serializable[key] = {k: (v.tolist() if hasattr(v, 'tolist') else v) 
                                                   for k, v in value.items()}
                    else:
                        results_serializable[key] = value.tolist() if hasattr(value, 'tolist') else value
                
                json.dump(results_serializable, f, indent=2, default=str)
            
            print(f"✅ Analysis results saved to: {output_path}")
            return True
        except Exception as e:
            print(f"❌ Error saving results: {e}")
            return False

# Example usage
if __name__ == "__main__":
    print("Airbnb EDA Analysis Module - FIXED VERSION")
    print("="*50)
    print("This module provides comprehensive exploratory data analysis.")
    print("\nUsage:")
    print("1. eda = AirbnbEDA('data/processed/cleaned_data.csv')")
    print("2. eda.load_data()")
    print("3. eda.basic_statistics()")
    print("4. eda.analyze_property_types()")
    print("5. ... (run all analysis methods)")
    print("6. eda.generate_summary_report()")