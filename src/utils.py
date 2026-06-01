"""Utility Functions Module

Common helper functions for data processing, analysis, and visualization.
"""

import pandas as pd
import numpy as np
import logging
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
from config.database_config import VIZ_CONFIG

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataValidator:
    """Validate and check data quality"""
    
    @staticmethod
    def check_missing_values(df, threshold=50):
        """Check missing values percentage"""
        missing = (df.isnull().sum() / len(df) * 100).sort_values(ascending=False)
        high_missing = missing[missing > threshold]
        
        if len(high_missing) > 0:
            logger.warning(f"Columns with >{threshold}% missing values:\n{high_missing}")
        return missing
    
    @staticmethod
    def check_duplicates(df):
        """Check for duplicate rows"""
        duplicates = df.duplicated().sum()
        logger.info(f"Duplicate rows found: {duplicates}")
        return duplicates
    
    @staticmethod
    def check_data_types(df):
        """Check and report data types"""
        logger.info(f"\nData Types:\n{df.dtypes}")
        return df.dtypes


class DateUtils:
    """Date/time utility functions"""
    
    @staticmethod
    def calculate_tenure(doj_series):
        """Calculate tenure in years from date of joining"""
        today = pd.Timestamp.now()
        tenure = (today - pd.to_datetime(doj_series)).dt.days / 365.25
        return tenure
    
    @staticmethod
    def get_age(dob_series):
        """Calculate age from date of birth"""
        today = pd.Timestamp.now()
        age = (today - pd.to_datetime(dob_series)).dt.days // 365
        return age
    
    @staticmethod
    def extract_month_year(date_series):
        """Extract month and year from date"""
        date_series = pd.to_datetime(date_series)
        return date_series.dt.strftime('%Y-%m')


class StatisticalTests:
    """Statistical testing utilities"""
    
    @staticmethod
    def t_test(group1, group2, equal_var=True):
        """Perform independent samples t-test"""
        from scipy import stats
        t_stat, p_value = stats.ttest_ind(group1.dropna(), group2.dropna(), equal_var=equal_var)
        return t_stat, p_value
    
    @staticmethod
    def anova_test(*groups):
        """Perform one-way ANOVA"""
        from scipy import stats
        clean_groups = [g.dropna() for g in groups]
        f_stat, p_value = stats.f_oneway(*clean_groups)
        return f_stat, p_value


class VisualizationUtils:
    """Visualization helper functions"""
    
    @staticmethod
    def setup_style():
        """Setup matplotlib and seaborn style"""
        plt.style.use(VIZ_CONFIG['style'])
        sns.set_palette(VIZ_CONFIG['color_palette'])
    
    @staticmethod
    def create_figure(figsize=None, dpi=None):
        """Create a styled figure"""
        figsize = figsize or VIZ_CONFIG['figure_size']
        dpi = dpi or VIZ_CONFIG['dpi']
        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
        return fig, ax
    
    @staticmethod
    def save_figure(fig, filename, dpi=None):
        """Save figure with quality settings"""
        dpi = dpi or VIZ_CONFIG['dpi']
        fig.savefig(filename, dpi=dpi, bbox_inches='tight')
        logger.info(f"Figure saved: {filename}")


class FileUtils:
    """File handling utilities"""
    
    @staticmethod
    def create_directory(path):
        """Create directory if it doesn't exist"""
        import os
        os.makedirs(path, exist_ok=True)
        logger.info(f"Directory created/verified: {path}")
    
    @staticmethod
    def save_dataframe(df, filename, format='csv'):
        """Save dataframe to file"""
        if format == 'csv':
            df.to_csv(filename, index=False)
        elif format == 'excel':
            df.to_excel(filename, index=False)
        elif format == 'parquet':
            df.to_parquet(filename, index=False)
        logger.info(f"Data saved: {filename}")
