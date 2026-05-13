"""
Machine Learning models for public health forecasting
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import os
from pathlib import Path

class HealthForecaster:
    def __init__(self, data_path=None):
        if data_path:
            self.df = pd.read_csv(data_path)
            self.df['date'] = pd.to_datetime(self.df['date'])
        else:
            self.df = None
        self.model = None
        
    def prepare_data(self, target='cases'):
        """Prepare features and target for modeling"""
        if self.df is None:
            raise ValueError("Data not loaded. Provide data_path in constructor.")
            
        # Feature engineering for ML
        df_ml = self.df.copy()
        
        # One-hot encoding for categorical variables
        df_ml = pd.get_dummies(df_ml, columns=['region', 'disease', 'age_group', 'gender'])
        
        # Drop non-numeric and target columns
        X = df_ml.drop(['date', 'cases', 'deaths', 'mortality_rate', 'severity_index', 'vulnerability_score', 'prevalence_index'], axis=1)
        y = df_ml[target]
        
        return train_test_split(X, y, test_size=0.2, random_state=42)
        
    def train_model(self):
        """Train a Random Forest model"""
        print("Training model...")
        X_train, X_test, y_train, y_test = self.prepare_data()
        
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.model.fit(X_train, y_train)
        
        # Evaluation
        y_pred = self.model.predict(X_test)
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        print(f"Model trained. MSE: {mse:.2f}, R2: {r2:.2f}")
        return mse, r2
        
    def save_model(self, path='health_model.joblib'):
        """Save the trained model"""
        if self.model:
            joblib.dump(self.model, path)
            print(f"Model saved to {path}")
        else:
            print("No model to save.")

if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[2]
    cleaned_path = project_root / "cleaned_health_data.csv"
    model_path = project_root / "health_model.joblib"
    if cleaned_path.exists():
        forecaster = HealthForecaster(cleaned_path)
        forecaster.train_model()
        forecaster.save_model(str(model_path))
    else:
        print("Cleaned data not found. Please run data_cleaning.py first.")
