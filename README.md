# Employee Analytics Thesis Project

## Overview
A comprehensive analytics platform for employee data analysis with salary equity detection, flight risk scoring, and organizational network analysis using DBsangramauto SQL Server database.

## Three Core Innovative Analyses

### 1. Salary Equity Analysis
- Detect pay inequity patterns across departments, roles, and gender
- Statistical analysis of compensation disparities
- Recommend salary adjustments for fair compensation
- Visualize equity gaps with detailed reports

### 2. Flight Risk Scoring & Intervention Strategy
- Predict employee churn with 0-100 risk scores
- Segment employees into 4 tiers: Critical Risk, High Risk, Medium Risk, Low Risk
- Actionable retention strategies for each tier
- Identify key flight risks in organization

### 3. Network Analysis - Organizational Influence
- Map manager-employee relationships
- Identify key influencers and their dependencies
- Assess organizational impact of departures
- Network visualization with influence metrics

## Additional Features
- ✅ Churn Prediction (Random Forest, XGBoost, Logistic Regression)
- ✅ Promotion Recommendations (Career pathing & clustering)
- ✅ Salary Trend Forecasting (ARIMA/Prophet)
- ✅ SHAP Explainability for ML models
- ✅ Exploratory Data Analysis (EDA)
- ✅ Power BI Data Export
- ✅ Interactive Matplotlib Visualizations
- ✅ Streamlit Dashboard (Bonus)

## Technology Stack
- **Python 3.8+**
- **Database**: SQL Server (DBsangramauto - 84 tables)
- **Data Processing**: Pandas, NumPy
- **ML/Statistics**: Scikit-learn, XGBoost, LightGBM, Statsmodels
- **Network Analysis**: NetworkX
- **Visualization**: Matplotlib, Seaborn, Plotly
- **Explainability**: SHAP, LIME
- **Dashboard**: Streamlit
- **BI Export**: Excel, CSV for Power BI

## Project Structure
```
employee-analytics-thesis/
├── src/
│   ├── __init__.py
│   ├── data_loader.py                  # SQL Server connection & extraction
│   ├── preprocessing.py                # Data cleaning & consolidation
│   ├── eda.py                          # Exploratory Data Analysis
│   ├── salary_equity_analysis.py       # Pay equity detection & recommendations
│   ├── flight_risk_scoring.py          # Churn risk with intervention strategy
│   ├── network_analysis.py             # Org structure & influence mapping
│   ├── churn_prediction.py             # ML churn models with SHAP
│   ├── promotion_recommendation.py     # Career path recommendations
│   ├── salary_forecasting.py           # ARIMA/Prophet trend forecasting
│   ├── visualization.py                # Matplotlib & Seaborn plots
│   ├── powerbi_export.py               # Export data for Power BI
│   ├── streamlit_app.py                # Interactive dashboard
│   └── utils.py                        # Helper functions
├── config/
│   └── database_config.py              # SQL Server connection config
├── notebooks/
│   └── analysis.ipynb                  # Complete analysis example
├── data/
│   ├── raw/                            # Raw exported data
│   ├── processed/                      # Cleaned data
│   └── sql_queries/                    # SQL extraction queries
├── reports/
│   └── .gitkeep
├── requirements.txt                    # Python dependencies
├── .gitignore
├── .env.example                        # Environment template
└── setup.py                            # Package setup
```

## Installation & Setup

### 1. Clone Repository
```bash
git clone https://github.com/devyanipatharkar/employee-analytics-thesis.git
cd employee-analytics-thesis
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Database Connection
Edit `config/database_config.py` with your SQL Server details:
```python
DB_CONFIG = {
    'server': 'YOUR_SERVER_NAME',
    'database': 'DBsangramauto',
    'username': 'YOUR_USERNAME',
    'password': 'YOUR_PASSWORD',
    'driver': '{ODBC Driver 17 for SQL Server}'
}
```

### 5. Run Analysis
```bash
# Run EDA
python src/eda.py

# Run salary equity analysis
python src/salary_equity_analysis.py

# Run flight risk scoring
python src/flight_risk_scoring.py

# Run network analysis
python src/network_analysis.py

# Launch interactive dashboard
streamlit run src/streamlit_app.py
```

## Key Database Tables Used
- **emp_mst**: Core employee master data
- **emp_calculated_salary_history**: Salary calculations
- **emp_official_details**: Department, designation, plant
- **emp_reporting_details**: Manager relationships
- **emp_inout**: Attendance tracking
- **emp_leave_balance_mst**: Leave management
- **emp_contact_details**: Employee contact info
- **emp_identification_details**: Identification data
- Plus 76+ additional related tables

## Analysis Outputs

### Salary Equity Analysis
- Pay equity reports by department/role/gender
- Statistical significance testing
- Salary adjustment recommendations
- Visualization of equity gaps

### Flight Risk Scoring
- Risk score for each employee (0-100)
- Segmentation into 4 risk tiers
- Specific retention strategies per tier
- Key risk factors (SHAP explainability)

### Network Analysis
- Organizational hierarchy visualization
- Influence centrality metrics
- Key person dependencies
- Flight risk impact on organization

## Example Usage

```python
from src.data_loader import DataLoader
from src.salary_equity_analysis import SalaryEquityAnalysis
from src.flight_risk_scoring import FlightRiskScoring
from src.network_analysis import NetworkAnalysis

# Load data
loader = DataLoader()
df_employees, df_salary = loader.load_employee_data()

# Salary equity analysis
equity_analysis = SalaryEquityAnalysis(df_employees, df_salary)
equity_report = equity_analysis.analyze_equity()
equity_analysis.visualize_results()

# Flight risk scoring
flight_risk = FlightRiskScoring(df_employees, df_salary)
risk_scores = flight_risk.calculate_risk_scores()
strategies = flight_risk.get_intervention_strategies()

# Network analysis
network = NetworkAnalysis(df_employees)
network.build_org_network()
network.visualize_network()
```

## Features in Detail

### Salary Equity Analysis
- T-tests and ANOVA for statistical significance
- Pay disparity ratio calculations
- Recommendations for salary adjustments
- Visualization by multiple dimensions

### Flight Risk Scoring
- Features: Salary trend, attendance, leave balance, tenure, performance
- Machine Learning models: Random Forest, XGBoost
- Risk segmentation with actionable strategies
- SHAP for model explainability

### Network Analysis
- Manager-employee relationship mapping
- Centrality analysis (degree, betweenness, eigenvector)
- Key person identification
- Organizational dependency visualization

### ML Models
- **Churn Prediction**: XGBoost with hyperparameter tuning
- **Promotion Recommendation**: K-Means clustering + performance analysis
- **Salary Forecasting**: ARIMA/Prophet for trend analysis

## Power BI Integration
Export processed data for Power BI dashboards:
```python
from src.powerbi_export import PowerBIExporter

exporter = PowerBIExporter()
exporter.export_salary_equity_data()
exporter.export_flight_risk_data()
exporter.export_network_data()
```

## Thesis Documentation
This project serves as a complete analytics solution for:
- ✅ Identifying pay equity issues
- ✅ Predicting and preventing employee churn
- ✅ Understanding organizational structure and influence
- ✅ Data-driven HR decision making

## Author
Devyani Patharkar

## License
MIT License

## Support
For issues or questions, please create an issue in the repository.
