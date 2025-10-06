# Data Cleaning Module for Airbnb Analysis
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

class AirbnbDataCleaner:
    """
    A comprehensive class for cleaning Airbnb data
    """
    
    def __init__(self, data_path):
        """Initialize with data path"""
        self.data_path = data_path
        self.df = None
        self.df_cleaned = None
        
    def load_data(self):
        """Load the dataset"""
        try:
            print("Loading dataset...")
            if self.data_path.endswith('.xlsx'):
                self.df = pd.read_excel(self.data_path)
            else:
                self.df = pd.read_csv(self.data_path)
            
            print(f"✓ Dataset loaded successfully!")
            print(f"  Original shape: {self.df.shape}")
            print(f"  Columns: {len(self.df.columns)}")
            return True
            
        except Exception as e:
            print(f"✗ Error loading dataset: {e}")
            return False
    
    def analyze_data_quality(self):
        """Analyze data quality issues"""
        if self.df is None:
            print("Please load data first!")
            return
        
        print("\n" + "="*50)
        print("DATA QUALITY ANALYSIS")
        print("="*50)
        
        # Basic info
        print(f"Dataset Shape: {self.df.shape}")
        print(f"Memory Usage: {self.df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
        
        # Duplicates
        duplicates = self.df.duplicated().sum()
        print(f"Duplicate Records: {duplicates:,}")
        
        # Missing values
        print(f"\nMISSING VALUES:")
        missing_data = self.df.isnull().sum().sort_values(ascending=False)
        missing_percentage = (missing_data / len(self.df) * 100).round(2)
        
        missing_summary = pd.DataFrame({
            'Missing_Count': missing_data,
            'Missing_Percentage': missing_percentage
        })
        
        # Show only columns with missing values
        missing_with_values = missing_summary[missing_summary['Missing_Count'] > 0]
        if not missing_with_values.empty:
            print(missing_with_values.head(10))
        else:
            print("No missing values found!")
        
        # Data types
        print(f"\nDATA TYPES:")
        print(self.df.dtypes.value_counts())
        
        return missing_summary
    
    def clean_data(self):
        """Perform comprehensive data cleaning"""
        if self.df is None:
            print("Please load data first!")
            return
        
        print("\n" + "="*50)
        print("STARTING DATA CLEANING PROCESS")
        print("="*50)
        
        # Make a copy for cleaning
        self.df_cleaned = self.df.copy()
        original_shape = self.df_cleaned.shape
        
        # Step 1: Remove duplicates
        print("\nStep 1: Removing duplicates...")
        duplicates_before = self.df_cleaned.duplicated().sum()
        self.df_cleaned = self.df_cleaned.drop_duplicates()
        duplicates_removed = duplicates_before
        print(f"  Duplicates removed: {duplicates_removed:,}")
        print(f"  Shape after removing duplicates: {self.df_cleaned.shape}")
        
        # Step 2: Drop columns with too much missing data
        print("\nStep 2: Dropping columns with insufficient data...")
        high_missing_cols = []
        
        # Check for columns with >50% missing data
        for col in self.df_cleaned.columns:
            missing_pct = self.df_cleaned[col].isnull().sum() / len(self.df_cleaned) * 100
            if missing_pct > 50:
                high_missing_cols.append(col)
                print(f"  {col}: {missing_pct:.1f}% missing")
        
        if high_missing_cols:
            self.df_cleaned = self.df_cleaned.drop(columns=high_missing_cols)
            print(f"  Dropped {len(high_missing_cols)} columns with >50% missing data")
        
        # Step 3: Fix neighbourhood group spellings
        if 'neighbourhood group' in self.df_cleaned.columns:
            print("\nStep 3: Correcting neighbourhood group spellings...")
            before_correction = self.df_cleaned['neighbourhood group'].value_counts()
            
            # Fix common misspellings
            corrections = {
                'brookln': 'Brooklyn',
                'manhatan': 'Manhattan',
                'bronx': 'Bronx',
                'queens': 'Queens'
            }
            
            for wrong, correct in corrections.items():
                mask = self.df_cleaned['neighbourhood group'].str.contains(wrong, case=False, na=False)
                if mask.sum() > 0:
                    self.df_cleaned.loc[mask, 'neighbourhood group'] = correct
                    print(f"  Corrected '{wrong}' to '{correct}': {mask.sum()} records")
        
        # Step 4: Handle outliers in availability 365
        if 'availability 365' in self.df_cleaned.columns:
            print("\nStep 4: Handling availability outliers...")
            invalid_availability = (
                (self.df_cleaned['availability 365'] > 365) | 
                (self.df_cleaned['availability 365'] < 0)
            )
            invalid_count = invalid_availability.sum()
            if invalid_count > 0:
                self.df_cleaned = self.df_cleaned[~invalid_availability]
                print(f"  Removed {invalid_count:,} records with invalid availability")
        
        # Step 5: Clean price and service fee columns (remove $ and commas if present)
        price_cols = ['price', 'service fee']
        for col in price_cols:
            if col in self.df_cleaned.columns:
                if self.df_cleaned[col].dtype == 'object':
                    print(f"\nStep 5: Cleaning {col} column...")
                    # Remove $ and commas, convert to numeric
                    self.df_cleaned[col] = self.df_cleaned[col].astype(str).str.replace('$', '').str.replace(',', '')
                    self.df_cleaned[col] = pd.to_numeric(self.df_cleaned[col], errors='coerce')
                    print(f"  Converted {col} to numeric format")
        
        # Step 6: Handle missing values in critical columns
        print("\nStep 6: Handling missing values in critical columns...")
        critical_columns = []
        
        # Identify critical columns (adjust based on your data)
        possible_critical = ['price', 'service fee', 'neighbourhood group', 'room type', 'lat', 'long']
        critical_columns = [col for col in possible_critical if col in self.df_cleaned.columns]
        
        if critical_columns:
            missing_before = self.df_cleaned[critical_columns].isnull().sum().sum()
            self.df_cleaned = self.df_cleaned.dropna(subset=critical_columns)
            missing_after = missing_before
            print(f"  Removed rows with missing critical values: {missing_after:,}")
        
        # Step 7: Convert data types
        print("\nStep 7: Converting data types...")
        
        # Convert ID columns to string
        id_columns = ['id', 'host id']
        for col in id_columns:
            if col in self.df_cleaned.columns:
                self.df_cleaned[col] = self.df_cleaned[col].astype(str)
                print(f"  Converted {col} to string")
        
        # Ensure numeric columns are properly typed
        numeric_columns = ['price', 'service fee', 'minimum nights', 'number of reviews', 'availability 365']
        for col in numeric_columns:
            if col in self.df_cleaned.columns:
                self.df_cleaned[col] = pd.to_numeric(self.df_cleaned[col], errors='coerce')
        
        # Final summary
        final_shape = self.df_cleaned.shape
        print(f"\n" + "="*50)
        print("CLEANING SUMMARY")
        print("="*50)
        print(f"Original records: {original_shape[0]:,}")
        print(f"Final cleaned records: {final_shape[0]:,}")
        print(f"Records removed: {original_shape[0] - final_shape[0]:,}")
        print(f"Data retention rate: {(final_shape[0]/original_shape[0])*100:.1f}%")
        
        return self.df_cleaned
    
    def save_cleaned_data(self, output_path):
        """Save the cleaned dataset"""
        if self.df_cleaned is None:
            print("No cleaned data to save. Run clean_data() first!")
            return
        
        try:
            self.df_cleaned.to_csv(output_path, index=False)
            print(f"\n✓ Cleaned data saved to: {output_path}")
            print(f"  Final shape: {self.df_cleaned.shape}")
            return True
        except Exception as e:
            print(f"✗ Error saving data: {e}")
            return False
    
    def get_cleaning_report(self):
        """Generate a cleaning report"""
        if self.df_cleaned is None:
            print("No cleaned data available. Run clean_data() first!")
            return None
        
        report = {
            'original_shape': self.df.shape,
            'cleaned_shape': self.df_cleaned.shape,
            'columns_dropped': set(self.df.columns) - set(self.df_cleaned.columns),
            'retention_rate': (self.df_cleaned.shape[0] / self.df.shape[0]) * 100,
            'missing_values_final': self.df_cleaned.isnull().sum().sum()
        }
        
        return report

# Example usage and testing
if __name__ == "__main__":
    # Example usage
    print("Airbnb Data Cleaning Module")
    print("="*30)
    print("This module provides comprehensive data cleaning for Airbnb datasets.")
    print("\nUsage:")
    print("1. cleaner = AirbnbDataCleaner('path/to/your/data.xlsx')")
    print("2. cleaner.load_data()")
    print("3. cleaner.analyze_data_quality()")
    print("4. cleaned_data = cleaner.clean_data()")
    print("5. cleaner.save_cleaned_data('data/processed/cleaned_data.csv')")