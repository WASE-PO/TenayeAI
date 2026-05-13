"""
Generate synthetic Ethiopian healthcare dataset
Realistic patterns for disease prevalence across regions
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from pathlib import Path

# Set seed for reproducibility
np.random.seed(42)
random.seed(42)

# Ethiopian regions and their population estimates
REGIONS = {
    'Addis Ababa': 3500000,
    'Amhara': 21000000,
    'Oromia': 35000000,
    'Tigray': 7000000,
    'SNNPR': 12000000,
    'Somali': 5500000,
    'Benishangul-Gumuz': 1200000,
    'Gambela': 500000,
    'Harari': 250000,
    'Dire Dawa': 500000,
    'Sidama': 4500000,
    'South West': 2300000
}

# Disease types and baseline rates (per 1000 people)
DISEASES = {
    'Malaria': {'baseline_rate': 45, 'seasonal_factor': True, 'regional_variance': 0.4},
    'Cholera': {'baseline_rate': 5, 'seasonal_factor': True, 'regional_variance': 0.7},
    'Tuberculosis': {'baseline_rate': 15, 'seasonal_factor': False, 'regional_variance': 0.3},
    'Pneumonia': {'baseline_rate': 30, 'seasonal_factor': True, 'regional_variance': 0.35},
    'Diarrhea': {'baseline_rate': 60, 'seasonal_factor': True, 'regional_variance': 0.3},
    'HIV/AIDS': {'baseline_rate': 8, 'seasonal_factor': False, 'regional_variance': 0.5},
    'Typhoid': {'baseline_rate': 12, 'seasonal_factor': True, 'regional_variance': 0.4},
    'Dengue': {'baseline_rate': 3, 'seasonal_factor': True, 'regional_variance': 0.6}
}

# Environmental risk factors
ENVIRONMENTAL_FACTORS = {
    'Addis Ababa': {'altitude': 2355, 'avg_rainfall': 850, 'population_density': 6000, 'healthcare_access': 0.85},
    'Amhara': {'altitude': 2000, 'avg_rainfall': 1000, 'population_density': 120, 'healthcare_access': 0.55},
    'Oromia': {'altitude': 1800, 'avg_rainfall': 900, 'population_density': 110, 'healthcare_access': 0.50},
    'Tigray': {'altitude': 2100, 'avg_rainfall': 600, 'population_density': 95, 'healthcare_access': 0.52},
    'SNNPR': {'altitude': 1500, 'avg_rainfall': 1200, 'population_density': 130, 'healthcare_access': 0.45},
    'Somali': {'altitude': 500, 'avg_rainfall': 250, 'population_density': 20, 'healthcare_access': 0.35},
    'Benishangul-Gumuz': {'altitude': 600, 'avg_rainfall': 1100, 'population_density': 12, 'healthcare_access': 0.38},
    'Gambela': {'altitude': 500, 'avg_rainfall': 1400, 'population_density': 15, 'healthcare_access': 0.40},
    'Harari': {'altitude': 1800, 'avg_rainfall': 700, 'population_density': 450, 'healthcare_access': 0.70},
    'Dire Dawa': {'altitude': 1200, 'avg_rainfall': 600, 'population_density': 2000, 'healthcare_access': 0.72},
    'Sidama': {'altitude': 1700, 'avg_rainfall': 1100, 'population_density': 140, 'healthcare_access': 0.52},
    'South West': {'altitude': 1600, 'avg_rainfall': 1300, 'population_density': 38, 'healthcare_access': 0.42}
}

def generate_seasonal_factor(month, disease_name):
    """Generate seasonal variation factor for diseases"""
    disease = DISEASES[disease_name]
    if not disease['seasonal_factor']:
        return 1.0
    
    # Rainy season (June-September) increases vector-borne diseases
    if disease_name in ['Malaria', 'Cholera', 'Dengue']:
        if month in [6, 7, 8, 9]:
            return np.random.uniform(1.5, 2.5)
        elif month in [12, 1, 2]:
            return np.random.uniform(0.4, 0.8)
    # Dry season increases respiratory issues
    elif disease_name in ['Pneumonia', 'Diarrhea']:
        if month in [12, 1, 2]:
            return np.random.uniform(1.3, 2.0)
    
    return np.random.uniform(0.7, 1.3)

def generate_disease_cases(region, month, disease_name, population):
    """Generate number of disease cases for a region-month-disease combination"""
    disease = DISEASES[disease_name]
    region_factors = ENVIRONMENTAL_FACTORS.get(region, ENVIRONMENTAL_FACTORS['Oromia'])
    
    # Base expected cases
    expected_cases = (disease['baseline_rate'] / 1000) * population
    
    # Regional variance (some regions more prone to certain diseases)
    regional_multiplier = 1 + disease['regional_variance'] * np.random.uniform(-0.5, 1.0)
    
    # Environmental influence
    if disease_name == 'Malaria':
        # Malaria less common at high altitudes
        alt_factor = max(0.2, 1 - (region_factors['altitude'] - 500) / 3000)
        regional_multiplier *= alt_factor
    elif disease_name == 'Cholera':
        # Cholera more common in areas with poor healthcare access
        regional_multiplier *= (1 + (1 - region_factors['healthcare_access']))
    elif disease_name == 'Pneumonia':
        # Pneumonia more common at higher altitudes and high density areas
        alt_factor = 1 + max(0, (region_factors['altitude'] - 1500) / 2000)
        density_factor = 1 + min(1, region_factors['population_density'] / 3000)
        regional_multiplier *= alt_factor * density_factor
    
    # Seasonal factor
    seasonal_factor = generate_seasonal_factor(month, disease_name)
    
    # Random noise
    noise = np.random.uniform(0.85, 1.15)
    
    # Calculate final cases
    cases = expected_cases * regional_multiplier * seasonal_factor * noise
    
    # Add some random outbreaks
    if np.random.random() < 0.05:  # 5% chance of outbreak
        cases *= np.random.uniform(2.0, 5.0)
    
    return int(cases)

def generate_dataset(start_date='2023-01-01', end_date='2025-12-31'):
    """Generate complete healthcare dataset"""
    start = datetime.strptime(start_date, '%Y-%m-%d')
    end = datetime.strptime(end_date, '%Y-%m-%d')
    
    data = []
    
    current = start
    while current <= end:
        month = current.month
        year = current.year
        
        for region, population in REGIONS.items():
            # Monthly population adjustment (simplified)
            monthly_pop = population + np.random.uniform(-population*0.01, population*0.01)
            
            for disease in DISEASES.keys():
                cases = generate_disease_cases(region, month, disease, monthly_pop)
                
                # Generate demographics for this region-disease combo
                age_groups = {
                    '0-5': np.random.uniform(0.15, 0.25),
                    '6-17': np.random.uniform(0.20, 0.30),
                    '18-35': np.random.uniform(0.25, 0.35),
                    '36-60': np.random.uniform(0.15, 0.20),
                    '60+': np.random.uniform(0.05, 0.12)
                }
                
                gender_dist = {'Male': np.random.uniform(0.48, 0.52), 'Female': 1 - np.random.uniform(0.48, 0.52)}
                
                # Record counts by demographics
                for age_group, age_pct in age_groups.items():
                    age_cases = int(cases * age_pct)
                    for gender, gender_pct in gender_dist.items():
                        final_cases = int(age_cases * gender_pct)
                        if final_cases > 0:
                            data.append({
                                'date': current.strftime('%Y-%m-%d'),
                                'year': year,
                                'month': month,
                                'region': region,
                                'disease': disease,
                                'age_group': age_group,
                                'gender': gender,
                                'cases': final_cases,
                                'deaths': int(final_cases * np.random.uniform(0.01, 0.10)),
                                'healthcare_access_score': ENVIRONMENTAL_FACTORS[region]['healthcare_access'],
                                'avg_rainfall': ENVIRONMENTAL_FACTORS[region]['avg_rainfall'],
                                'population_density': ENVIRONMENTAL_FACTORS[region]['population_density'],
                                'altitude': ENVIRONMENTAL_FACTORS[region]['altitude']
                            })
        
        current += timedelta(days=30)
        print(f"Generated data for {current.strftime('%Y-%m')}")
    
    return pd.DataFrame(data)

if __name__ == "__main__":
    # Get the project root directory
    project_root = Path(__file__).resolve().parents[1]
    output_path = project_root / 'ethiopia_health_data.csv'
    
    print(f"Generating synthetic health data for Ethiopia...")
    health_data = generate_dataset()
    
    # Ensure the parent directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    health_data.to_csv(output_path, index=False)
    print(f"✅ Dataset generated successfully: {output_path}")
    print(f"Total records: {len(health_data)}")
    print(f"Date range: {health_data['date'].min()} to {health_data['date'].max()}")
