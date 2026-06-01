"""Database Configuration Module

Handles SQL Server connection configuration for DBsangramauto database.
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# SQL Server Connection Configuration
DB_CONFIG = {
    'server': os.getenv('DB_SERVER', 'localhost'),
    'database': os.getenv('DB_NAME', 'DBsangramauto'),
    'username': os.getenv('DB_USERNAME', 'sa'),
    'password': os.getenv('DB_PASSWORD', ''),
    'driver': '{ODBC Driver 17 for SQL Server}'
}

# SQLAlchemy Connection String
def get_connection_string():
    """Generate SQLAlchemy connection string for SQL Server"""
    return (
        f"mssql+pyodbc://{DB_CONFIG['username']}:{DB_CONFIG['password']}"
        f"@{DB_CONFIG['server']}/{DB_CONFIG['database']}"
        f"?driver={DB_CONFIG['driver'].replace(' ', '+')}"
    )

# Query timeout (in seconds)
QUERY_TIMEOUT = 300

# Data Loading Configuration
DATA_CONFIG = {
    'batch_size': 10000,
    'parse_dates': True,
    'low_memory': False
}

# Analysis Configuration
ANALYSIS_CONFIG = {
    'test_size': 0.2,
    'random_state': 42,
    'n_jobs': -1
}

# Visualization Configuration
VIZ_CONFIG = {
    'style': 'seaborn-v0_8-darkgrid',
    'figure_size': (12, 8),
    'dpi': 300,
    'color_palette': 'husl'
}
