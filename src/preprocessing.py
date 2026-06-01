"""Data Preprocessing Module

Handles data cleaning, transformation, and consolidation.
"""

import pandas as pd
import numpy as np
from src.utils import DateUtils, DataValidator, logger
from src.data_loader import DataLoader


class DataPreprocessor:
    """Clean and preprocess employee data"""
    
    def __init__(self):
        """Initialize data loader"""
        self.loader = DataLoader()
        self.df_employees = None
        self.df_salary = None
        self.df_official = None
        self.df_reporting = None
    
    def load_all_data(self):
        """Load all required data from database"""
        logger.info("Loading data from database...")
        
        self.df_employees = self.loader.load_employee_master()
        self.df_salary = self.loader.load_salary_history()
        self.df_official = self.loader.load_official_details()
        self.df_reporting = self.loader.load_reporting_structure()
        
        logger.info("Data loading complete")
    
    def clean_employee_data(self):
        """Clean employee master data"""
        df = self.df_employees.copy()
        
        # Convert date columns
        date_cols = ['date_of_birth', 'date_of_joining', 'date_of_leaving']
        for col in date_cols:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')
        
        # Remove inactive employees
        df = df[df['reg_status'] == 1]
        
        # Create full name
        df['full_name'] = (df['first_name'].fillna('') + ' ' + 
                          df['middle_name'].fillna('') + ' ' + 
                          df['last_name'].fillna('')).str.strip()
        
        # Calculate tenure
        df['tenure_years'] = DateUtils.calculate_tenure(df['date_of_joining'])
        
        # Calculate age
        df['age'] = DateUtils.get_age(df['date_of_birth'])
        
        # Flag for active employees
        df['is_active'] = df['date_of_leaving'].isna() | (df['date_of_leaving'] > pd.Timestamp.now())
        
        logger.info(f"Cleaned {len(df)} employee records")
        return df
    
    def clean_salary_data(self):
        """Clean salary history data"""
        df = self.df_salary.copy()
        
        # Convert numeric columns
        numeric_cols = ['basic', 'dearness_allowance', 'house_rent_allowance', 
                       'conveyance', 'medical', 'education', 'performance', 
                       'attendance_bonus', 'gross', 'pf_employee', 'esic_employee',
                       'pt', 'tds', 'total_deduction', 'net_payable', 'ctc']
        
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Remove null CTCs
        df = df.dropna(subset=['ctc'])
        
        logger.info(f"Cleaned {len(df)} salary records")
        return df
    
    def consolidate_employee_salary(self, df_emp, df_sal):
        """Consolidate employee and salary data"""
        # Get latest salary for each employee
        latest_salary = df_sal.sort_values('time_stamp').groupby('emp_id').tail(1)
        
        # Merge employee with latest salary
        consolidated = df_emp.merge(
            latest_salary[['emp_id', 'ctc', 'net_payable', 'basic']],
            on='emp_id',
            how='left'
        )
        
        # Calculate average salary over period
        avg_salary = df_sal.groupby('emp_id')['ctc'].mean().reset_index()
        avg_salary.rename(columns={'ctc': 'avg_ctc'}, inplace=True)
        
        consolidated = consolidated.merge(avg_salary, on='emp_id', how='left')
        
        logger.info(f"Consolidated {len(consolidated)} employee-salary records")
        return consolidated
    
    def add_organizational_context(self, df, df_official, df_reporting):
        """Add department, designation, and reporting manager info"""
        # Add official details (latest)
        latest_official = df_official.sort_values('time_stamp').groupby('emp_id').tail(1)
        
        df = df.merge(
            latest_official[['emp_id', 'plant_name', 'department_name', 'designation_name']],
            on='emp_id',
            how='left'
        )
        
        # Add reporting manager
        latest_reporting = df_reporting.sort_values('valid_from').groupby('emp_id').tail(1)
        
        df = df.merge(
            latest_reporting[['emp_id', 'manager_id', 'manager_name']],
            on='emp_id',
            how='left'
        )
        
        logger.info("Added organizational context")
        return df
    
    def preprocess_full_pipeline(self):
        """Run complete preprocessing pipeline"""
        # Load all data
        self.load_all_data()
        
        # Clean individual datasets
        df_employees = self.clean_employee_data()
        df_salary = self.clean_salary_data()
        
        # Consolidate
        df_consolidated = self.consolidate_employee_salary(df_employees, df_salary)
        
        # Add organizational context
        df_final = self.add_organizational_context(
            df_consolidated, 
            self.df_official, 
            self.df_reporting
        )
        
        # Data validation
        logger.info("\n=== Data Quality Report ===")
        DataValidator.check_missing_values(df_final)
        DataValidator.check_duplicates(df_final)
        DataValidator.check_data_types(df_final)
        
        logger.info(f"\nFinal dataset: {len(df_final)} records, {len(df_final.columns)} columns")
        
        self.loader.close_connection()
        return df_final
