"""Exploratory Data Analysis Module

Comprehensive exploratory analysis of employee data.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from src.preprocessing import DataPreprocessor
from src.utils import VisualizationUtils, logger, FileUtils


class EmployeeEDA:
    """Exploratory Data Analysis for employee data"""
    
    def __init__(self, df):
        """Initialize with preprocessed dataframe"""
        self.df = df
        VisualizationUtils.setup_style()
        FileUtils.create_directory('reports')
    
    def generate_summary_statistics(self):
        """Generate summary statistics"""
        logger.info("\n=== SUMMARY STATISTICS ===")
        print(f"Total Employees: {len(self.df)}")
        print(f"Active Employees: {self.df['is_active'].sum()}")
        print(f"Average Tenure (years): {self.df['tenure_years'].mean():.2f}")
        print(f"Average Age: {self.df['age'].mean():.2f}")
        print(f"Average CTC: Rs {self.df['ctc'].mean():,.0f}")
        
        print(f"\nGender Distribution:\n{self.df['gender'].value_counts()}")
        print(f"\nEmployee Type Distribution:\n{self.df['employee_type'].value_counts()}")
    
    def analyze_salary_distribution(self):
        """Analyze salary distribution"""
        logger.info("\nAnalyzing salary distribution...")
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # CTC distribution
        axes[0, 0].hist(self.df['ctc'].dropna(), bins=30, edgecolor='black', alpha=0.7)
        axes[0, 0].set_title('CTC Distribution', fontweight='bold')
        axes[0, 0].set_xlabel('CTC (Rs)')
        axes[0, 0].set_ylabel('Frequency')
        
        # CTC by gender
        self.df.boxplot(column='ctc', by='gender', ax=axes[0, 1])
        axes[0, 1].set_title('CTC by Gender', fontweight='bold')
        
        # CTC by tenure
        axes[1, 0].scatter(self.df['tenure_years'], self.df['ctc'], alpha=0.5)
        axes[1, 0].set_title('Tenure vs CTC', fontweight='bold')
        axes[1, 0].set_xlabel('Tenure (Years)')
        axes[1, 0].set_ylabel('CTC (Rs)')
        
        # Age vs CTC
        axes[1, 1].scatter(self.df['age'], self.df['ctc'], alpha=0.5, color='green')
        axes[1, 1].set_title('Age vs CTC', fontweight='bold')
        axes[1, 1].set_xlabel('Age (Years)')
        axes[1, 1].set_ylabel('CTC (Rs)')
        
        plt.tight_layout()
        FileUtils.create_directory('reports')
        VisualizationUtils.save_figure(fig, 'reports/01_salary_distribution.png')
        logger.info("Salary distribution analysis complete")
    
    def analyze_demographic_patterns(self):
        """Analyze demographic patterns"""
        logger.info("\nAnalyzing demographic patterns...")
        
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # Gender distribution
        self.df['gender'].value_counts().plot(kind='bar', ax=axes[0, 0], color='skyblue')
        axes[0, 0].set_title('Gender Distribution', fontweight='bold')
        
        # Employee type
        self.df['employee_type'].value_counts().plot(kind='bar', ax=axes[0, 1], color='lightcoral')
        axes[0, 1].set_title('Employee Type Distribution', fontweight='bold')
        
        # Age distribution
        axes[1, 0].hist(self.df['age'].dropna(), bins=20, edgecolor='black', alpha=0.7, color='lightgreen')
        axes[1, 0].set_title('Age Distribution', fontweight='bold')
        axes[1, 0].set_xlabel('Age (Years)')
        
        # Tenure distribution
        axes[1, 1].hist(self.df['tenure_years'].dropna(), bins=20, edgecolor='black', alpha=0.7, color='lightyellow')
        axes[1, 1].set_title('Tenure Distribution', fontweight='bold')
        axes[1, 1].set_xlabel('Tenure (Years)')
        
        plt.tight_layout()
        VisualizationUtils.save_figure(fig, 'reports/02_demographic_analysis.png')
    
    def generate_full_eda_report(self):
        """Generate complete EDA report"""
        logger.info("\n" + "="*60)
        logger.info("GENERATING COMPLETE EDA REPORT")
        logger.info("="*60)
        
        self.generate_summary_statistics()
        self.analyze_salary_distribution()
        self.analyze_demographic_patterns()
        
        logger.info("\nEDA Report complete. Charts saved to reports/ directory")
