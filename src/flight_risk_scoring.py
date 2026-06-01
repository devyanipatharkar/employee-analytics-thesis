"""Flight Risk Scoring Module

Predicts employee churn risk and provides intervention strategies.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
import matplotlib.pyplot as plt
import seaborn as sns
from src.utils import VisualizationUtils, logger, FileUtils


class FlightRiskScoring:
    """Calculate employee flight risk scores"""
    
    def __init__(self, df_employees):
        """Initialize with employee data"""
        self.df = df_employees.copy()
        VisualizationUtils.setup_style()
        FileUtils.create_directory('reports')
        self.risk_scores = None
    
    def engineer_risk_features(self):
        """Create features for risk scoring"""
        logger.info("Engineering risk features...")
        
        df = self.df.copy()
        
        # Feature 1: Tenure risk (newer employees more likely to leave)
        df['tenure_risk'] = 1 - (df['tenure_years'] / df['tenure_years'].max())
        
        # Feature 2: Salary risk (lower salary = higher risk)
        df['salary_risk'] = 1 - (df['ctc'] / df['ctc'].max())
        
        # Feature 3: Age risk (very young or close to retirement)
        df['age_normalized'] = df['age'] / df['age'].max()
        df['age_risk'] = np.abs(df['age_normalized'] - 0.5) * 2
        
        # Feature 4: Status risk (contractual/temporary higher risk)
        df['status_risk'] = df['employee_type'].apply(
            lambda x: 0.8 if x in ['Contract', 'Temporary', 'Intern'] else 0.2 if x in ['Permanent', 'Regular'] else 0.5
        )
        
        # Feature 5: Experience mismatch risk
        df['tenure_risk_normalized'] = df['tenure_risk'] * 0.3
        
        return df
    
    def calculate_risk_scores(self):
        """Calculate composite flight risk score (0-100)"""
        logger.info("\n=== CALCULATING FLIGHT RISK SCORES ===")
        
        df = self.engineer_risk_features()
        
        # Weighted composite score
        weights = {
            'tenure_risk': 0.25,
            'salary_risk': 0.25,
            'age_risk': 0.15,
            'status_risk': 0.25,
            'tenure_risk_normalized': 0.10
        }
        
        df['risk_score'] = (
            df['tenure_risk'] * weights['tenure_risk'] +
            df['salary_risk'] * weights['salary_risk'] +
            df['age_risk'] * weights['age_risk'] +
            df['status_risk'] * weights['status_risk'] +
            df['tenure_risk_normalized'] * weights['tenure_risk_normalized']
        ) * 100
        
        df['risk_score'] = df['risk_score'].clip(0, 100)
        
        self.risk_scores = df[['emp_id', 'full_name', 'risk_score', 'ctc', 'tenure_years', 'age', 'employee_type']]
        
        logger.info(f"Risk Score Summary:")
        print(f"  Mean Risk Score: {df['risk_score'].mean():.2f}")
        print(f"  Median Risk Score: {df['risk_score'].median():.2f}")
        print(f"  Std Dev: {df['risk_score'].std():.2f}")
        
        return self.risk_scores
    
    def segment_employees_by_risk(self):
        """Segment employees into risk tiers"""
        logger.info("\n=== RISK SEGMENTATION ===")
        
        df = self.risk_scores.copy()
        
        # Define risk tiers
        df['risk_tier'] = pd.cut(df['risk_score'], 
                                   bins=[0, 25, 50, 75, 100],
                                   labels=['Low Risk', 'Medium Risk', 'High Risk', 'Critical Risk'])
        
        # Count employees per tier
        tier_counts = df['risk_tier'].value_counts().sort_index()
        print("\nEmployee Distribution by Risk Tier:")
        for tier, count in tier_counts.items():
            pct = (count / len(df)) * 100
            print(f"  {tier}: {count} employees ({pct:.1f}%)")
        
        return df
    
    def get_intervention_strategies(self):
        """Generate intervention strategies for each risk tier"""
        logger.info("\n=== INTERVENTION STRATEGIES ===")
        
        strategies = {
            'Critical Risk (75-100)': [
                '🔴 Immediate manager discussion required',
                '💰 Review and increase compensation',
                '🎯 Clear career development plan',
                '🤝 Mentorship assignment',
                '📞 HR intervention within 1 week',
                '🏆 Performance recognition program'
            ],
            'High Risk (50-75)': [
                '🟠 Monthly check-ins with manager',
                '📈 Career advancement opportunities',
                '💼 Project leadership roles',
                '🎓 Skill development programs',
                '🎁 Benefits review and enhancement',
                '🌟 Special recognition and incentives'
            ],
            'Medium Risk (25-50)': [
                '🟡 Quarterly performance reviews',
                '📊 Career path discussion',
                '🎯 Goal alignment sessions',
                '💡 Training and development',
                '👥 Team building activities',
                '📢 Internal communication of opportunities'
            ],
            'Low Risk (0-25)': [
                '🟢 Regular feedback',
                '📅 Annual performance review',
                '🎖️ Continue recognition programs',
                '🔄 Maintain engagement initiatives',
                '📚 Optional skill development',
                '✅ Standard HR processes'
            ]
        }
        
        print("\nIntervention Strategies by Risk Tier:")
        for tier, tactics in strategies.items():
            print(f"\n{tier}:")
            for tactic in tactics:
                print(f"  {tactic}")
        
        return strategies
    
    def identify_key_flight_risks(self, top_n=20):
        """Identify top N employees at risk"""
        logger.info(f"\n=== TOP {top_n} FLIGHT RISKS ===")
        
        df = self.risk_scores.sort_values('risk_score', ascending=False).head(top_n)
        
        print(f"\nTop {top_n} Employees at Risk:")
        print("-" * 100)
        print(f"{'Name':<30} {'Risk Score':<12} {'CTC (Rs)':<15} {'Tenure (Years)':<15} {'Type':<15}")
        print("-" * 100)
        
        for _, row in df.iterrows():
            print(f"{row['full_name']:<30} {row['risk_score']:<12.1f} {row['ctc']:<15,.0f} {row['tenure_years']:<15.1f} {row['employee_type']:<15}")
        
        return df
    
    def visualize_risk_analysis(self):
        """Create risk analysis visualizations"""
        logger.info("\nGenerating risk visualizations...")
        
        df_with_tiers = self.segment_employees_by_risk()
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # 1. Risk score distribution
        axes[0, 0].hist(self.risk_scores['risk_score'], bins=30, edgecolor='black', alpha=0.7, color='steelblue')
        axes[0, 0].axvline(self.risk_scores['risk_score'].mean(), color='red', linestyle='--', linewidth=2, label='Mean')
        axes[0, 0].set_title('Distribution of Flight Risk Scores', fontweight='bold', fontsize=12)
        axes[0, 0].set_xlabel('Risk Score (0-100)')
        axes[0, 0].set_ylabel('Number of Employees')
        axes[0, 0].legend()
        
        # 2. Risk tier breakdown (pie chart)
        tier_counts = df_with_tiers['risk_tier'].value_counts()
        colors = ['#2ecc71', '#f39c12', '#e74c3c', '#c0392b']
        axes[0, 1].pie(tier_counts, labels=tier_counts.index, autopct='%1.1f%%', colors=colors, startangle=90)
        axes[0, 1].set_title('Employee Distribution by Risk Tier', fontweight='bold', fontsize=12)
        
        # 3. Risk vs Tenure
        scatter = axes[1, 0].scatter(self.risk_scores['tenure_years'], self.risk_scores['risk_score'], 
                                     c=self.risk_scores['risk_score'], cmap='RdYlGn_r', s=100, alpha=0.6)
        axes[1, 0].set_title('Flight Risk Score vs Tenure', fontweight='bold', fontsize=12)
        axes[1, 0].set_xlabel('Tenure (Years)')
        axes[1, 0].set_ylabel('Risk Score')
        plt.colorbar(scatter, ax=axes[1, 0], label='Risk Score')
        
        # 4. Risk vs Salary
        scatter2 = axes[1, 1].scatter(self.risk_scores['ctc'], self.risk_scores['risk_score'],
                                      c=self.risk_scores['risk_score'], cmap='RdYlGn_r', s=100, alpha=0.6)
        axes[1, 1].set_title('Flight Risk Score vs Salary', fontweight='bold', fontsize=12)
        axes[1, 1].set_xlabel('CTC (Rs)')
        axes[1, 1].set_ylabel('Risk Score')
        plt.colorbar(scatter2, ax=axes[1, 1], label='Risk Score')
        
        plt.tight_layout()
        VisualizationUtils.save_figure(fig, 'reports/04_flight_risk_scoring.png')
    
    def generate_full_report(self):
        """Generate complete flight risk report"""
        logger.info("\n" + "="*70)
        logger.info("FLIGHT RISK SCORING & INTERVENTION STRATEGY REPORT")
        logger.info("="*70)
        
        self.calculate_risk_scores()
        self.segment_employees_by_risk()
        self.get_intervention_strategies()
        self.identify_key_flight_risks(top_n=20)
        self.visualize_risk_analysis()
        
        logger.info("\n✅ Flight Risk Analysis Complete")
