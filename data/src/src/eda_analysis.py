"""
Exploratory Data Analysis and Visualization Module
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

class HealthDataAnalyzer:
    def __init__(self, data_path):
        self.df = pd.read_csv(data_path)
        self.df['date'] = pd.to_datetime(self.df['date'])
        
        # Set style for better visuals
        plt.style.use('seaborn-v0_8-darkgrid')
        sns.set_palette("husl")
        
    def basic_statistics(self):
        """Generate basic statistical summary"""
        print("\n=== Basic Statistical Summary ===")
        print(f"Total Records: {len(self.df):,}")
        print(f"Time Period: {self.df['date'].min().date()} to {self.df['date'].max().date()}")
        print(f"Regions Covered: {self.df['region'].nunique()}")
        print(f"Diseases Tracked: {self.df['disease'].nunique()}")
        
        print("\n=== Case Statistics ===")
        case_stats = self.df.groupby('disease')['cases'].agg(['sum', 'mean', 'std', 'max'])
        print(case_stats.sort_values('sum', ascending=False))
        
        return case_stats
    
    def disease_trends_over_time(self, save_path='../visualizations/disease_trends.png'):
        """Plot disease trends over time"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        axes = axes.flatten()
        
        # Monthly cases by disease
        monthly_trend = self.df.groupby([self.df['date'].dt.to_period('M'), 'disease'])['cases'].sum().unstack()
        
        for idx, disease in enumerate(monthly_trend.columns[:4]):
            ax = axes[idx]
            monthly_trend[disease].plot(ax=ax, marker='o', linewidth=2, markersize=4)
            ax.set_title(f'{disease} Cases Over Time', fontsize=12, fontweight='bold')
            ax.set_xlabel('Date')
            ax.set_ylabel('Total Cases')
            ax.grid(True, alpha=0.3)
        
        # Hide unused subplot
        if len(monthly_trend.columns) < 4:
            axes[3].axis('off')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        print(f"Saved disease trends plot to {save_path}")
    
    def regional_heatmap(self, save_path='../visualizations/regional_heatmap.png'):
        """Create regional disease burden heatmap"""
        # Aggregate cases by region and disease
        region_disease = pd.pivot_table(
            self.df, 
            values='cases', 
            index='region', 
            columns='disease', 
            aggfunc='sum'
        )
        
        # Normalize by total cases per disease
        region_disease_norm = region_disease.div(region_disease.sum(axis=0), axis=1) * 100
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        sns.heatmap(region_disease_norm, 
                    annot=True, 
                    fmt='.1f', 
                    cmap='YlOrRd', 
                    ax=ax,
                    cbar_kws={'label': 'Percentage of National Cases (%)'})
        
        ax.set_title('Regional Disease Distribution Heatmap\n(% of National Cases)', 
                    fontsize=14, fontweight='bold')
        ax.set_xlabel('Disease')
        ax.set_ylabel('Region')
        
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        print(f"Saved regional heatmap to {save_path}")
        
        return region_disease_norm
    
    def demographic_analysis(self, save_path='../visualizations/demographic_analysis.png'):
        """Analyze disease distribution by age and gender"""
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        
        # Age group analysis
        age_data = self.df.groupby('age_group')['cases'].sum().sort_values()
        colors = plt.cm.viridis(np.linspace(0, 1, len(age_data)))
        
        axes[0].barh(age_data.index, age_data.values, color=colors)
        axes[0].set_xlabel('Total Cases', fontsize=11)
        axes[0].set_title('Disease Burden by Age Group', fontsize=12, fontweight='bold')
        
        # Add value labels
        for i, v in enumerate(age_data.values):
            axes[0].text(v + 1000, i, f'{v:,}', va='center')
        
        # Gender analysis
        gender_data = self.df.groupby('gender')['cases'].sum()
        axes[1].pie(gender_data.values, labels=gender_data.index, autopct='%1.1f%%', 
                   startangle=90, colors=['#ff9999', '#66b3ff'])
        axes[1].set_title('Disease Distribution by Gender', fontsize=12, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        print(f"Saved demographic analysis to {save_path}")
    
    def correlation_analysis(self, save_path='../visualizations/correlation_matrix.png'):
        """Analyze correlations between environmental factors and disease cases"""
        # Select numeric columns for correlation
        numeric_cols = ['cases', 'deaths', 'mortality_rate', 'healthcare_access_score', 
                       'avg_rainfall', 'population_density', 'altitude', 'prevalence_index']
        
        correlation_matrix = self.df[numeric_cols].corr()
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Create mask for upper triangle
        mask = np.triu(np.ones_like(correlation_matrix, dtype=bool))
        
        sns.heatmap(correlation_matrix, 
                    mask=mask,
                    annot=True, 
                    fmt='.2f', 
                    cmap='coolwarm', 
                    center=0,
                    square=True,
                    linewidths=0.5,
                    cbar_kws={'shrink': 0.8},
                    ax=ax)
        
        ax.set_title('Correlation Matrix: Environmental & Health Factors', 
                    fontsize=12, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        print(f"Saved correlation matrix to {save_path}")
        
        return correlation_matrix
    
    def top_risk_factors(self):
        """Identify top risk factors for disease prevalence"""
        print("\n=== Top Risk Factor Analysis ===")
        
        # Risk factors by region (healthcare access impact)
        region_risk = self.df.groupby('region').agg({
            'cases': 'sum',
            'healthcare_access_score': 'first',
            'prevalence_index': 'mean'
        }).sort_values('prevalence_index', ascending=False)
        
        print("\nRegions with Highest Disease Prevalence:")
        print(region_risk.head())
        
        # Risk by disease and season
        seasonal_patterns = self.df.groupby(['disease', 'quarter'])['cases'].mean().unstack()
        print("\nSeasonal Disease Patterns (Average cases by quarter):")
        print(seasonal_patterns)
        
        return region_risk, seasonal_patterns
    
    def generate_all_visualizations(self):
        """Generate all visualizations"""
        import os
        os.makedirs('../visualizations', exist_ok=True)
        
        self.basic_statistics()
        self.disease_trends_over_time()
        self.regional_heatmap()
        self.demographic_analysis()
        self.correlation_analysis()
        self.top_risk_factors()
        
        print("\nAll visualizations generated successfully!")

if __name__ == "__main__":
    analyzer = HealthDataAnalyzer('../data/cleaned_health_data.csv')
    analyzer.generate_all_visualizations()