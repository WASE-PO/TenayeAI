"""
Data cleaning and preprocessing module
"""

import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path

class DataCleaner:
    def __init__(self, data_path):
        self.df = pd.read_csv(data_path)
        print(f"Loaded {len(self.df)} records from {data_path}")
        
    def basic_info(self):
        """Display basic dataset information"""
        print("\n=== Dataset Overview ===")
        print(f"Shape: {self.df.shape}")
        print(f"\nMissing values:\n{self.df.isnull().sum()}")
        print(f"\nData types:\n{self.df.dtypes}")
        
    def clean_dates(self):
        """Convert and validate date columns"""
        self.df['date'] = pd.to_datetime(self.df['date'])
        self.df['year'] = self.df['date'].dt.year
        self.df['month'] = self.df['date'].dt.month
        self.df['quarter'] = self.df['date'].dt.quarter
        self.df['weekday'] = self.df['date'].dt.dayofweek
        return self
    
    def handle_missing_values(self):
        """Handle missing values in the dataset"""
        # Check for missing values
        for col in self.df.columns:
            if self.df[col].isnull().sum() > 0:
                if self.df[col].dtype in ['int64', 'float64']:
                    self.df[col] = self.df[col].fillna(self.df[col].median())
                else:
                    self.df[col] = self.df[col].fillna(self.df[col].mode()[0])
        return self
    
    def remove_outliers(self, columns=None, method='iqr'):
        """Remove outliers using IQR method"""
        if columns is None:
            columns = ['cases', 'deaths']
        
        original_len = len(self.df)
        
        for col in columns:
            if col in self.df.columns:
                Q1 = self.df[col].quantile(0.25)
                Q3 = self.df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outliers = self.df[(self.df[col] < lower_bound) | (self.df[col] > upper_bound)]
                self.df = self.df[(self.df[col] >= lower_bound) & (self.df[col] <= upper_bound)]
                print(f"Removed {len(outliers)} outliers from {col}")
        
        print(f"Removed {original_len - len(self.df)} total outliers")
        return self
    
    def create_features(self):
        """Create additional features for analysis"""
        # Mortality rate
        self.df['mortality_rate'] = self.df['deaths'] / (self.df['cases'] + 1)
        
        # Severity index (normalized)
        self.df['severity_index'] = (self.df['mortality_rate'] * 100).clip(0, 100)
        
        # Risk score based on demographic factors
        age_risk_factors = {
            '0-5': 1.5,
            '60+': 2.0,
            '36-60': 1.2,
            '18-35': 0.8,
            '6-17': 0.5
        }
        self.df['age_risk'] = self.df['age_group'].map(age_risk_factors)
        
        # Combined vulnerability score
        self.df['vulnerability_score'] = (
            self.df['age_risk'] * 
            (1 - self.df['healthcare_access_score']) * 
            (self.df['severity_index'] / 100 + 0.5)
        )
        
        # Disease prevalence index (cases per 100,000)
        # Note: Using population density as proxy for population
        self.df['prevalence_index'] = (self.df['cases'] / (self.df['population_density'] * 10 + 1)) * 100000
        
        return self
    
    def aggregate_daily_to_monthly(self):
        """Create monthly aggregated dataset"""
        monthly_agg = self.df.groupby(['year', 'month', 'region', 'disease']).agg({
            'cases': 'sum',
            'deaths': 'sum',
            'healthcare_access_score': 'first',
            'avg_rainfall': 'first',
            'population_density': 'first',
            'altitude': 'first'
        }).reset_index()
        
        monthly_agg['mortality_rate'] = monthly_agg['deaths'] / (monthly_agg['cases'] + 1)
        monthly_agg['date'] = pd.to_datetime(monthly_agg[['year', 'month']].assign(day=1))
        
        return monthly_agg
    
    def get_clean_data(self):
        """Return the cleaned dataset"""
        return self.df
    
    def run_full_pipeline(self):
        """Execute full cleaning pipeline"""
        print("Starting data cleaning pipeline...")
        self.clean_dates()
        self.handle_missing_values()
        self.remove_outliers()
        self.create_features()
        print("Data cleaning completed!")
        return self.df

if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[2]
    raw_path = project_root / "ethiopia_health_data.csv"
    cleaned_path = project_root / "cleaned_health_data.csv"
    cleaner = DataCleaner(raw_path)
    clean_df = cleaner.run_full_pipeline()
    print(f"\nCleaned dataset shape: {clean_df.shape}")
    print(f"\nColumns: {clean_df.columns.tolist()}")
    clean_df.to_csv(cleaned_path, index=False)
