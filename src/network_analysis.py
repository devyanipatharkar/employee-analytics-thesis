"""Network Analysis Module

Maps organizational structure and identifies key influencers.
"""

import pandas as pd
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
from src.utils import VisualizationUtils, logger, FileUtils


class OrganizationalNetworkAnalysis:
    """Analyze organizational network and influence"""
    
    def __init__(self, df_employees, df_reporting):
        """Initialize with employee and reporting structure data"""
        self.df_employees = df_employees
        self.df_reporting = df_reporting
        self.G = None
        VisualizationUtils.setup_style()
        FileUtils.create_directory('reports')
    
    def build_organization_network(self):
        """Build network graph from reporting structure"""
        logger.info("Building organizational network...")
        
        # Create directed graph
        self.G = nx.DiGraph()
        
        # Add nodes (employees)
        for _, emp in self.df_employees.iterrows():
            self.G.add_node(
                emp['emp_id'],
                name=emp['full_name'],
                department=emp['department_name'],
                designation=emp['designation_name'],
                salary=emp['ctc'],
                tenure=emp['tenure_years']
            )
        
        # Add edges (reporting relationships)
        for _, rel in self.df_reporting.iterrows():
            if pd.notna(rel['manager_id']) and rel['manager_id'] in self.G.nodes():
                # Edge from manager to employee (reports to)
                self.G.add_edge(rel['manager_id'], rel['emp_id'])
        
        logger.info(f"Network built: {len(self.G.nodes())} nodes, {len(self.G.edges())} edges")
        return self.G
    
    def calculate_centrality_metrics(self):
        """Calculate various centrality measures"""
        logger.info("\n=== CALCULATING CENTRALITY METRICS ===")
        
        # Degree centrality (number of direct reports)
        in_degree = dict(self.G.in_degree())
        out_degree = dict(self.G.out_degree())
        
        # Betweenness centrality (importance in connecting groups)
        betweenness = nx.betweenness_centrality(self.G)
        
        # Eigenvector centrality (influence through connections)
        try:
            eigenvector = nx.eigenvector_centrality(self.G, max_iter=100)
        except:
            eigenvector = {node: 0 for node in self.G.nodes()}
        
        # Create centrality dataframe
        centrality_df = pd.DataFrame({
            'emp_id': list(self.G.nodes()),
            'direct_reports': [in_degree[n] for n in self.G.nodes()],
            'reports_to': [out_degree[n] for n in self.G.nodes()],
            'betweenness_centrality': [betweenness[n] for n in self.G.nodes()],
            'eigenvector_centrality': [eigenvector[n] for n in self.G.nodes()]
        })
        
        # Add employee names
        name_map = dict(zip(self.df_employees['emp_id'], self.df_employees['full_name']))
        centrality_df['name'] = centrality_df['emp_id'].map(name_map)
        
        logger.info("\nTop 10 Key Influencers (by Betweenness Centrality):")
        top_influencers = centrality_df.nlargest(10, 'betweenness_centrality')
        print("-" * 80)
        print(f"{'Name':<30} {'Direct Reports':<15} {'Centrality':<15}")
        print("-" * 80)
        for _, row in top_influencers.iterrows():
            print(f"{row['name']:<30} {row['direct_reports']:<15} {row['betweenness_centrality']:<15.4f}")
        
        return centrality_df
    
    def identify_key_persons(self):
        """Identify key people in organization"""
        logger.info("\n=== IDENTIFYING KEY PERSONS ===")
        
        centrality_df = self.calculate_centrality_metrics()
        
        # Key persons: high number of direct reports
        key_managers = centrality_df.nlargest(5, 'direct_reports')
        print("\nTop 5 Managers (by number of direct reports):")
        for _, row in key_managers.iterrows():
            print(f"  {row['name']}: {int(row['direct_reports'])} direct reports")
        
        # Critical connectors: high betweenness centrality
        critical_connectors = centrality_df.nlargest(5, 'betweenness_centrality')
        print("\nTop 5 Critical Connectors (bridge between groups):")
        for _, row in critical_connectors.iterrows():
            print(f"  {row['name']}: Centrality score {row['betweenness_centrality']:.4f}")
        
        return key_managers, critical_connectors
    
    def analyze_team_structure(self):
        """Analyze reporting teams and structures"""
        logger.info("\n=== ANALYZING TEAM STRUCTURES ===")
        
        team_analysis = {}
        
        # Get top managers
        in_degree = dict(self.G.in_degree())
        top_managers = sorted(in_degree.items(), key=lambda x: x[1], reverse=True)[:10]
        
        print("\nTop Teams (by team size):")
        print("-" * 60)
        print(f"{'Manager':<30} {'Team Size':<15}")
        print("-" * 60)
        
        for manager_id, team_size in top_managers:
            if team_size > 0:
                manager_name = self.df_employees[self.df_employees['emp_id'] == manager_id]['full_name'].values
                if len(manager_name) > 0:
                    print(f"{manager_name[0]:<30} {team_size:<15}")
                    team_analysis[manager_name[0]] = team_size
        
        return team_analysis
    
    def calculate_organizational_depth(self):
        """Calculate organizational hierarchy depth"""
        logger.info("\n=== CALCULATING ORGANIZATIONAL DEPTH ===")
        
        # Find root nodes (no manager)
        root_nodes = [n for n in self.G.nodes() if self.G.out_degree(n) == 0 and self.G.in_degree(n) == 0]
        
        if not root_nodes:
            # Find nodes with highest out-degree (top managers)
            out_degree = dict(self.G.out_degree())
            root_nodes = [max(out_degree, key=out_degree.get)]
        
        # Calculate depth from each root
        max_depth = 0
        for root in root_nodes:
            if nx.has_path(self.G, root, root):
                continue
            # BFS to find maximum depth
            try:
                for target in self.G.nodes():
                    if target != root and nx.has_path(self.G, root, target):
                        depth = nx.shortest_path_length(self.G, root, target)
                        max_depth = max(max_depth, depth)
            except:
                pass
        
        print(f"\nOrganizational Hierarchy Depth: {max_depth} levels")
        return max_depth
    
    def assess_flight_risk_impact(self, risk_scores_df):
        """Assess organizational impact if key persons leave"""
        logger.info("\n=== ASSESSING FLIGHT RISK IMPACT ===")
        
        centrality_df = self.calculate_centrality_metrics()
        
        # Merge with risk scores
        impact_df = centrality_df.merge(
            risk_scores_df[['emp_id', 'risk_score']],
            on='emp_id',
            how='left'
        )
        
        # Calculate impact score: (Centrality * Team Size) * Risk
        impact_df['impact_score'] = (
            (impact_df['betweenness_centrality'] * 100) * 
            (1 + impact_df['direct_reports'] / 10) * 
            (impact_df['risk_score'] / 50)
        )
        
        # Top impact risks
        high_impact_risks = impact_df.nlargest(10, 'impact_score')
        
        print("\nHigh Impact Flight Risks (Critical Departures):")
        print("-" * 100)
        print(f"{'Name':<30} {'Risk Score':<12} {'Team Size':<12} {'Impact Score':<15}")
        print("-" * 100)
        
        for _, row in high_impact_risks.iterrows():
            if row['risk_score'] > 50:  # Only show high-risk employees
                print(f"{row['name']:<30} {row['risk_score']:<12.1f} {int(row['direct_reports']):<12} {row['impact_score']:<15.2f}")
        
        return impact_df
    
    def visualize_network(self, figsize=(20, 16)):
        """Visualize organizational network"""
        logger.info("\nGenerating network visualization...")
        
        fig, ax = plt.subplots(figsize=figsize)
        
        # Use hierarchical layout
        try:
            pos = nx.spring_layout(self.G, k=2, iterations=50)
        except:
            pos = nx.random_layout(self.G)
        
        # Draw nodes
        node_colors = []
        node_sizes = []
        
        in_degree = dict(self.G.in_degree())
        for node in self.G.nodes():
            node_sizes.append(300 + in_degree[node] * 50)
            # Color by department
            dept = self.G.nodes[node].get('department', 'Unknown')
            if pd.isna(dept):
                node_colors.append('#808080')  # Gray for unknown
            else:
                node_colors.append(hash(str(dept)) % 0xFFFFFF / 0xFFFFFF)
        
        nx.draw_networkx_nodes(self.G, pos, node_size=node_sizes, node_color=node_colors, 
                              alpha=0.8, ax=ax, cmap=plt.cm.Set3)
        
        # Draw edges
        nx.draw_networkx_edges(self.G, pos, edge_color='gray', arrows=True, 
                              arrowsize=10, arrowstyle='->', width=1, alpha=0.5, ax=ax)
        
        # Draw labels (only for key nodes)
        centrality = nx.betweenness_centrality(self.G)
        top_nodes = sorted(centrality, key=centrality.get, reverse=True)[:20]
        
        labels = {node: self.G.nodes[node].get('name', str(node))[:15] for node in top_nodes}
        nx.draw_networkx_labels(self.G, pos, labels, font_size=8, ax=ax)
        
        ax.set_title('Organizational Network Structure\n(Node size = Team size, Top 20 labeled)', 
                    fontweight='bold', fontsize=14)
        ax.axis('off')
        
        plt.tight_layout()
        VisualizationUtils.save_figure(fig, 'reports/05_organizational_network.png', dpi=150)
    
    def generate_full_report(self, risk_scores_df):
        """Generate complete network analysis report"""
        logger.info("\n" + "="*70)
        logger.info("ORGANIZATIONAL NETWORK ANALYSIS REPORT")
        logger.info("="*70)
        
        self.build_organization_network()
        self.identify_key_persons()
        self.analyze_team_structure()
        self.calculate_organizational_depth()
        self.assess_flight_risk_impact(risk_scores_df)
        self.visualize_network()
        
        logger.info("\n✅ Network Analysis Complete")
