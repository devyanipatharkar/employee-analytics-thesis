"""Data Loader Module

Handles SQL Server connection and data extraction from DBsangramauto database.
"""

import pandas as pd
from sqlalchemy import create_engine, text
import logging
from config.database_config import DB_CONFIG, get_connection_string, QUERY_TIMEOUT, DATA_CONFIG

logger = logging.getLogger(__name__)


class DataLoader:
    """Load data from SQL Server database"""
    
    def __init__(self):
        """Initialize database connection"""
        self.connection_string = get_connection_string()
        self.engine = None
        self._connect()
    
    def _connect(self):
        """Establish database connection"""
        try:
            self.engine = create_engine(self.connection_string, fast_executemany=True)
            logger.info(f"Connected to {DB_CONFIG['database']} on {DB_CONFIG['server']}")
        except Exception as e:
            logger.error(f"Connection failed: {str(e)}")
            raise
    
    def execute_query(self, query):
        """Execute SQL query and return dataframe"""
        try:
            with self.engine.connect() as connection:
                df = pd.read_sql(text(query), connection)
                logger.info(f"Query executed. Records retrieved: {len(df)}")
                return df
        except Exception as e:
            logger.error(f"Query execution failed: {str(e)}")
            raise
    
    def load_table(self, table_name):
        """Load entire table from database"""
        query = f"SELECT * FROM {table_name}"
        return self.execute_query(query)
    
    def load_employee_master(self):
        """Load employee master data"""
        query = """
        SELECT 
            emp_id,
            emp_firstname as first_name,
            emp_midname as middle_name,
            emp_lastname as last_name,
            emp_dob as date_of_birth,
            emp_doj as date_of_joining,
            emp_dol as date_of_leaving,
            emp_gender as gender,
            emp_marital_status as marital_status,
            emp_type as employee_type,
            reg_status,
            time_stamp
        FROM dbo.emp_mst
        WHERE reg_status = 1
        """
        return self.execute_query(query)
    
    def load_salary_history(self):
        """Load salary calculation history"""
        query = """
        SELECT TOP 100000
            emp_id,
            month_id,
            month_name,
            year_id,
            basic,
            da as dearness_allowance,
            hra as house_rent_allowance,
            conveyance,
            medical,
            education,
            performance,
            attendance_bonus,
            gross,
            pf_employee,
            esic_employee,
            pt,
            tds,
            total_deduction,
            net_payable,
            ctc,
            time_stamp
        FROM dbo.emp_calculated_salary_history
        ORDER BY emp_id, year_id DESC, month_id DESC
        """
        return self.execute_query(query)
    
    def load_official_details(self):
        """Load employee official details"""
        query = """
        SELECT 
            o.emp_id,
            o.plant_id,
            p.plant_name,
            o.department_id,
            d.department_name,
            o.designation_id,
            dg.designation_name,
            o.is_ot_allowed as overtime_allowed,
            o.we_from as valid_from,
            o.we_upto as valid_to,
            o.reg_status,
            o.time_stamp
        FROM dbo.emp_official_details o
        LEFT JOIN dbo.plant_mst p ON o.plant_id = p.plant_id
        LEFT JOIN dbo.department_mst d ON o.department_id = d.department_id
        LEFT JOIN dbo.designation_mst dg ON o.designation_id = dg.designation_id
        WHERE o.reg_status = 1
        """
        return self.execute_query(query)
    
    def load_reporting_structure(self):
        """Load manager-employee relationships"""
        query = """
        SELECT 
            r.emp_id,
            e1.emp_firstname as employee_name,
            r.reporting_authority_id as manager_id,
            e2.emp_firstname as manager_name,
            r.we_from as valid_from,
            r.we_upto as valid_to,
            r.reg_status
        FROM dbo.emp_reporting_details r
        LEFT JOIN dbo.emp_mst e1 ON r.emp_id = e1.emp_id
        LEFT JOIN dbo.emp_mst e2 ON r.reporting_authority_id = e2.emp_id
        WHERE r.reg_status = 1
        """
        return self.execute_query(query)
    
    def close_connection(self):
        """Close database connection"""
        if self.engine:
            self.engine.dispose()
            logger.info("Database connection closed")
