"""Salary Equity Analysis Module

Detects pay inequity patterns and recommends salary adjustments.
"""

import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns
from src.utils import VisualizationUtils, StatisticalTests, logger, FileUtils


class SalaryEquityAnalysis:
    """Analyze and detect salary equity issues"""
    
    def __init__(self, df_employees, df_salary_history):
        """Initialize with employee and salary data"""
        self.df = df_employees
        self.df_history = df_salary_history
        VisualizationUtils.setup_style()
        FileUtils.create_directory('reports')
    
    def analyze_equity_by_gender(self):
        """Analyze salary equity by gender"""
        logger.info("\n=== GENDER-BASED SALARY EQUITY ANALYSIS ===")
        
        equity_report = {}
        
        for gender in self.df['gender'].unique():
            if pd.isna(gender):
                continue
            salary_group = self.df[self.df['gender'] == gender]['ctc'].dropna()
            equity_report[gender] = {
                'count': len(salary_group),
                'mean': salary_group.mean(),
                'median': salary_group.median(),
                'std': salary_group.std(),
                'min': salary_group.min(),
                'max': salary_group.max()
            }
        
        # Print report
        for gender, stats_dict in equity_report.items():
            print(f"\n{gender}:")
            print(f"  Count: {stats_dict['count']}")
            print(f"  Mean Salary: Rs {stats_dict['mean']:,.0f}")
            print(f"  Median: Rs {stats_dict['median']:,.0f}")
        
        # Statistical test (T-test)
        genders = list(equity_report.keys())
        if len(genders) >= 2:
            group1 = self.df[self.df['gender'] == genders[0]]['ctc'].dropna()
            group2 = self.df[self.df['gender'] == genders[1]]['ctc'].dropna()
            
            t_stat, p_value = StatisticalTests.t_test(group1, group2)
            print(f"\nT-Test (Gender): t-statistic={t_stat:.4f}, p-value={p_value:.4f}")
            
            if p_value < 0.05:
                print("⚠️  Significant salary difference detected by gender!")
        
        return equity_report
    
    def analyze_equity_by_department(self):
        """Analyze salary equity by department"""
        logger.info("\n=== DEPARTMENT-BASED SALARY EQUITY ANALYSIS ===")
        
        equity_report = {}
        
        for dept in self.df['department_name'].unique():
            if pd.isna(dept):
                continue
            salary_group = self.df[self.df['department_name'] == dept]['ctc'].dropna()
            equity_report[dept] = {
                'count': len(salary_group),
                'mean': salary_group.mean(),
                'median': salary_group.median(),
                'std': salary_group.std()
            }
        
        # Print report
        for dept, stats_dict in equity_report.items():
            print(f"\n{dept}:")
            print(f"  Count: {stats_dict['count']}")
            print(f"  Mean Salary: Rs {stats_dict['mean']:,.0f}")
        
        # ANOVA test
        groups = [self.df[self.df['department_name'] == d]['ctc'].dropna() 
                  for d in self.df['department_name'].unique() if not pd.isna(d)]
        
        if len(groups) >= 2:
            f_stat, p_value = StatisticalTests.anova_test(*groups)
            print(f"\nANOVA (Department): F-statistic={f_stat:.4f}, p-value={p_value:.4f}")
            
            if p_value < 0.05:
                print("⚠️  Significant salary differences detected across departments!")
        
        return equity_report
    
    def analyze_equity_by_designation(self):
        """Analyze salary equity by designation"""
        logger.info("\n=== DESIGNATION-BASED SALARY EQUITY ANALYSIS ===")
        
        equity_report = {}
        
        for desig in self.df['designation_name'].unique():
            if pd.isna(desig):
                continue
            salary_group = self.df[self.df['designation_name'] == desig]['ctc'].dropna()
            if len(salary_group) > 0:
                equity_report[desig] = {
                    'count': len(salary_group),
                    'mean': salary_group.mean(),
                    'median': salary_group.median()
                }
        
        # Print top designations
        sorted_eq = sorted(equity_report.items(), key=lambda x: x[1]['mean'], reverse=True)
        print("\nTop 10 Designations by Average Salary:")
        for desig, stats_dict in sorted_eq[:10]:
            print(f"  {desig}: Rs {stats_dict['mean']:,.0f} (n={stats_dict['count']})")
        
        return equity_report
    
    def calculate_pay_disparity_ratio(self):
        """Calculate pay disparity ratio (Gender Pay Gap)"""
        logger.info("\n=== CALCULATING PAY DISPARITY RATIO ===")
        
        gender_salaries = {}
        for gender in self.df['gender'].unique():
            if pd.isna(gender):
                continue
            mean_salary = self.df[self.df['gender'] == gender]['ctc'].mean()
            gender_salaries[gender] = mean_salary
        
        if len(gender_salaries) >= 2:
            salaries = list(gender_salaries.values())
            max_sal = max(salaries)
            min_sal = min(salaries)
            disparity_ratio = ((max_sal - min_sal) / max_sal) * 100
            
            print(f"\nPay Disparity Ratio: {disparity_ratio:.2f}%")
            print(f"Salary Range: Rs {min_sal:,.0f} to Rs {max_sal:,.0f}")
            
            if disparity_ratio > 10:
                print("⚠️  High pay disparity detected!")
            
            return disparity_ratio
        
        return None
    
    def visualize_equity_analysis(self):
        """Create equity analysis visualizations"""
        logger.info("\nGenerating equity visualizations...")
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # 1. CTC by Gender
        sns.boxplot(data=self.df, x='gender', y='ctc', ax=axes[0, 0], palette='Set2')
        axes[0, 0].set_title('Salary Distribution by Gender', fontweight='bold', fontsize=12)
        axes[0, 0].set_ylabel('CTC (Rs)')
        
        # 2. CTC by Department
        dept_data = self.df.dropna(subset=['department_name']).sort_values('department_name')
        sns.boxplot(data=dept_data, x='department_name', y='ctc', ax=axes[0, 1], palette='Set3')
        axes[0, 1].set_title('Salary Distribution by Department', fontweight='bold', fontsize=12)
        axes[0, 1].set_xticklabels(axes[0, 1].get_xticklabels(), rotation=45, ha='right')
        axes[0, 1].set_ylabel('CTC (Rs)')
        
        # 3. Average salary by gender
        gender_avg = self.df.groupby('gender')['ctc'].mean().sort_values(ascending=False)
        axes[1, 0].bar(gender_avg.index, gender_avg.values, color=['#FF6B6B', '#4ECDC4', '#45B7D1'])
        axes[1, 0].set_title('Average Salary by Gender', fontweight='bold', fontsize=12)
        axes[1, 0].set_ylabel('Average CTC (Rs)')
        axes[1, 0].tick_params(axis='x', rotation=45)
        
        # 4. Salary range by department
        dept_stats = self.df.dropna(subset=['department_name']).groupby('department_name')['ctc'].agg(['mean', 'min', 'max'])
        dept_stats_sorted = dept_stats.sort_values('mean', ascending=False).head(8)
        
        x_pos = np.arange(len(dept_stats_sorted))
        axes[1, 1].bar(x_pos, dept_stats_sorted['mean'], color='skyblue', label='Mean', alpha=0.8)
        axes[1, 1].errorbar(x_pos, dept_stats_sorted['mean'], 
                            yerr=[dept_stats_sorted['mean'] - dept_stats_sorted['min'],
                                  dept_stats_sorted['max'] - dept_stats_sorted['mean']],
                            fmt='none', color='red', alpha=0.5, capsize=5, label='Range')
        axes[1, 1].set_title('Salary Mean & Range by Top Departments', fontweight='bold', fontsize=12)
        axes[1, 1].set_ylabel('CTC (Rs)')
        axes[1, 1].set_xticks(x_pos)
        axes[1, 1].set_xticklabels(dept_stats_sorted.index, rotation=45, ha='right')
        axes[1, 1].legend()
        
        plt.tight_layout()
        VisualizationUtils.save_figure(fig, 'reports/03_salary_equity_analysis.png')
    
    def generate_recommendations(self):
        """Generate salary adjustment recommendations"""
        logger.info("\n=== SALARY ADJUSTMENT RECOMMENDATIONS ===")
        
        recommendations = []
        
        # Check gender-based disparities
        gender_avgs = self.df.groupby('gender')['ctc'].mean()
        if len(gender_avgs) > 1:
            min_gender = gender_avgs.idxmin()
            max_gender = gender_avgs.idxmax()
            disparity = ((gender_avgs[max_gender] - gender_avgs[min_gender]) / gender_avgs[max_gender]) * 100
            
            if disparity > 5:
                recommendations.append(f"Gender Equity: Increase {min_gender} salaries by {disparity:.1f}% to match {max_gender}")
        
        # Check department-based disparities
        dept_avgs = self.df.groupby('department_name')['ctc'].mean()
        underperforming_depts = dept_avgs[dept_avgs < dept_avgs.mean()]
        
        for dept in underperforming_depts.head(3).index:
            gap = ((dept_avgs.mean() - underperforming_depts[dept]) / dept_avgs.mean()) * 100
            recommendations.append(f"Department Equity: {dept} is {gap:.1f}% below company average. Consider adjustment.")
        
        print("\nRecommendations:")
        for i, rec in enumerate(recommendations, 1):
            print(f"{i}. {rec}")
        
        return recommendations
    
    def generate_full_report(self):
        """Generate complete equity analysis report"""
        logger.info("\n" + "="*70)
        logger.info("SALARY EQUITY ANALYSIS REPORT")
        logger.info("="*70)
        
        self.analyze_equity_by_gender()
        self.analyze_equity_by_department()
        self.analyze_equity_by_designation()
        self.calculate_pay_disparity_ratio()
        self.visualize_equity_analysis()
        self.generate_recommendations()
        
        logger.info("\n✅ Salary Equity Analysis Complete")
