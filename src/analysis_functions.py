"""
Analysis Functions for Estética Andrea Commission Structure Study
Contains reusable functions for data analysis and modeling
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from typing import Dict, List, Tuple, Optional
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

def load_transaction_data(filepath: str = 'data/transactions_card.csv') -> pd.DataFrame:
    """Load and preprocess transaction data"""
    df = pd.read_csv(filepath)
    df['date'] = pd.to_datetime(df['date'])
    df['month'] = df['date'].dt.to_period('M')
    df['weekday'] = df['date'].dt.day_name()
    return df

def calculate_current_commission(amount: float) -> float:
    """Calculate current commission structure: 3.52% + 16% IVA"""
    base_commission = amount * 0.0352
    total_commission = base_commission * 1.16
    return round(total_commission, 2)

def calculate_option1_commission(amount: float, min_fee: float = 8.0, threshold: float = 200.0) -> float:
    """
    Option 1: Minimum fee + percentage
    Args:
        amount: Transaction amount
        min_fee: Minimum fee for small transactions
        threshold: Amount threshold for switching to percentage
    """
    if amount <= threshold:
        return min_fee
    else:
        return calculate_current_commission(amount)

def calculate_option2_commission(amount: float) -> float:
    """
    Option 2: Tiered structure
    - 5% for $70-$150
    - 4% for $151-$300  
    - 3.52% + IVA for >$300
    """
    if 70 <= amount <= 150:
        return amount * 0.05
    elif 151 <= amount <= 300:
        return amount * 0.04
    else:
        return calculate_current_commission(amount)

def calculate_option3_commission(amount: float, fixed_fee: float = 12.0, threshold: float = 175.0) -> float:
    """
    Option 3: Fixed fee for small amounts + standard percentage
    Args:
        amount: Transaction amount
        fixed_fee: Fixed fee for small transactions
        threshold: Amount threshold for switching to percentage
    """
    if amount < threshold:
        return fixed_fee
    else:
        return calculate_current_commission(amount)

def analyze_commission_options(df: pd.DataFrame) -> pd.DataFrame:
    """Apply all commission options to the dataset"""
    result_df = df.copy()
    
    # Current commission (already in dataset)
    result_df['commission_current'] = result_df['commission']
    
    # Option 1: Minimum fee + percentage
    result_df['commission_option1'] = result_df['amount'].apply(calculate_option1_commission)
    
    # Option 2: Tiered structure
    result_df['commission_option2'] = result_df['amount'].apply(calculate_option2_commission)
    
    # Option 3: Fixed fee + percentage
    result_df['commission_option3'] = result_df['amount'].apply(calculate_option3_commission)
    
    # Calculate differences
    result_df['diff_option1'] = result_df['commission_option1'] - result_df['commission_current']
    result_df['diff_option2'] = result_df['commission_option2'] - result_df['commission_current']
    result_df['diff_option3'] = result_df['commission_option3'] - result_df['commission_current']
    
    return result_df

def generate_commission_summary(df: pd.DataFrame) -> Dict:
    """Generate comprehensive commission analysis summary"""
    
    # Basic statistics
    total_transactions = len(df)
    total_revenue_current = df['commission_current'].sum()
    
    summary = {
        'basic_stats': {
            'total_transactions': total_transactions,
            'total_current_revenue': total_revenue_current,
            'avg_transaction_amount': df['amount'].mean(),
            'median_transaction_amount': df['amount'].median(),
            'std_transaction_amount': df['amount'].std(),
        },
        'options_comparison': {},
        'segment_analysis': {},
        'monthly_analysis': {}
    }
    
    # Options comparison
    for option in ['option1', 'option2', 'option3']:
        col_name = f'commission_{option}'
        diff_col = f'diff_{option}'
        
        option_revenue = df[col_name].sum()
        revenue_change = option_revenue - total_revenue_current
        revenue_change_pct = (revenue_change / total_revenue_current) * 100
        
        # Transactions affected (where difference != 0)
        affected_transactions = len(df[df[diff_col] != 0])
        affected_pct = (affected_transactions / total_transactions) * 100
        
        summary['options_comparison'][option] = {
            'total_revenue': option_revenue,
            'revenue_change': revenue_change,
            'revenue_change_pct': revenue_change_pct,
            'affected_transactions': affected_transactions,
            'affected_transactions_pct': affected_pct,
            'avg_commission': df[col_name].mean(),
            'median_commission': df[col_name].median()
        }
    
    # Segment analysis (by transaction amount ranges)
    ranges = [
        (70, 150, 'Small (<$150)'),
        (150, 300, 'Medium ($150-$300)'),
        (300, float('inf'), 'Large (>$300)')
    ]
    
    for min_amt, max_amt, label in ranges:
        if max_amt == float('inf'):
            segment_df = df[df['amount'] >= min_amt]
        else:
            segment_df = df[(df['amount'] >= min_amt) & (df['amount'] < max_amt)]
        
        segment_count = len(segment_df)
        segment_pct = (segment_count / total_transactions) * 100
        
        summary['segment_analysis'][label] = {
            'transaction_count': segment_count,
            'transaction_pct': segment_pct,
            'avg_amount': segment_df['amount'].mean() if segment_count > 0 else 0,
            'current_avg_commission': segment_df['commission_current'].mean() if segment_count > 0 else 0,
            'option1_avg_commission': segment_df['commission_option1'].mean() if segment_count > 0 else 0,
            'option2_avg_commission': segment_df['commission_option2'].mean() if segment_count > 0 else 0,
            'option3_avg_commission': segment_df['commission_option3'].mean() if segment_count > 0 else 0,
        }
    
    # Monthly analysis
    monthly_df = df.groupby('month').agg({
        'transaction_id': 'count',
        'amount': ['sum', 'mean'],
        'commission_current': 'sum',
        'commission_option1': 'sum',
        'commission_option2': 'sum',
        'commission_option3': 'sum'
    }).round(2)
    
    summary['monthly_analysis'] = monthly_df.to_dict()
    
    return summary

def create_distribution_plots(df: pd.DataFrame, save_path: Optional[str] = None):
    """Create comprehensive distribution analysis plots"""
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # Transaction amount distribution
    axes[0,0].hist(df['amount'], bins=50, alpha=0.7, color='skyblue', edgecolor='black')
    axes[0,0].axvline(df['amount'].mean(), color='red', linestyle='--', label=f'Mean: ${df["amount"].mean():.2f}')
    axes[0,0].axvline(df['amount'].median(), color='green', linestyle='--', label=f'Median: ${df["amount"].median():.2f}')
    axes[0,0].set_xlabel('Transaction Amount ($)')
    axes[0,0].set_ylabel('Frequency')
    axes[0,0].set_title('Distribution of Transaction Amounts')
    axes[0,0].legend()
    axes[0,0].grid(True, alpha=0.3)
    
    # Commission distribution (current)
    axes[0,1].hist(df['commission_current'], bins=50, alpha=0.7, color='lightcoral', edgecolor='black')
    axes[0,1].axvline(df['commission_current'].mean(), color='red', linestyle='--', label=f'Mean: ${df["commission_current"].mean():.2f}')
    axes[0,1].set_xlabel('Commission Amount ($)')
    axes[0,1].set_ylabel('Frequency')
    axes[0,1].set_title('Distribution of Current Commissions')
    axes[0,1].legend()
    axes[0,1].grid(True, alpha=0.3)
    
    # Box plot of amounts by customer segment
    df.boxplot(column='amount', by='customer_segment', ax=axes[1,0])
    axes[1,0].set_title('Transaction Amounts by Customer Segment')
    axes[1,0].set_xlabel('Customer Segment')
    axes[1,0].set_ylabel('Transaction Amount ($)')
    
    # Transactions by hour
    hourly_counts = df['hour'].value_counts().sort_index()
    axes[1,1].bar(hourly_counts.index, hourly_counts.values, alpha=0.7, color='gold', edgecolor='black')
    axes[1,1].set_xlabel('Hour of Day')
    axes[1,1].set_ylabel('Number of Transactions')
    axes[1,1].set_title('Transaction Distribution by Hour')
    axes[1,1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()

def create_commission_comparison_plot(df: pd.DataFrame, save_path: Optional[str] = None):
    """Create commission comparison visualization"""
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # Commission comparison by transaction amount
    sample_df = df.sample(n=min(1000, len(df))).sort_values('amount')
    
    axes[0,0].scatter(sample_df['amount'], sample_df['commission_current'], 
                     alpha=0.6, label='Current', s=20, color='blue')
    axes[0,0].scatter(sample_df['amount'], sample_df['commission_option1'], 
                     alpha=0.6, label='Option 1', s=20, color='red')
    axes[0,0].set_xlabel('Transaction Amount ($)')
    axes[0,0].set_ylabel('Commission ($)')
    axes[0,0].set_title('Commission Comparison: Current vs Option 1')
    axes[0,0].legend()
    axes[0,0].grid(True, alpha=0.3)
    
    # Revenue comparison bar chart
    revenue_data = {
        'Current': df['commission_current'].sum(),
        'Option 1': df['commission_option1'].sum(),
        'Option 2': df['commission_option2'].sum(),
        'Option 3': df['commission_option3'].sum()
    }
    
    bars = axes[0,1].bar(revenue_data.keys(), revenue_data.values(), 
                        color=['blue', 'red', 'green', 'orange'], alpha=0.7)
    axes[0,1].set_ylabel('Total Revenue ($)')
    axes[0,1].set_title('Total Revenue Comparison by Option')
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        axes[0,1].text(bar.get_x() + bar.get_width()/2., height,
                      f'${height:,.0f}', ha='center', va='bottom')
    
    # Commission difference distribution
    axes[1,0].hist(df['diff_option1'], bins=50, alpha=0.7, color='red', 
                   label='Option 1', edgecolor='black')
    axes[1,0].axvline(0, color='black', linestyle='-', linewidth=2, label='No Change')
    axes[1,0].set_xlabel('Commission Difference ($)')
    axes[1,0].set_ylabel('Frequency')
    axes[1,0].set_title('Distribution of Commission Changes (Option 1)')
    axes[1,0].legend()
    axes[1,0].grid(True, alpha=0.3)
    
    # Impact by transaction segment
    segments = ['Small (<$150)', 'Medium ($150-$300)', 'Large (>$300)']
    
    small_df = df[df['amount'] < 150]
    medium_df = df[(df['amount'] >= 150) & (df['amount'] < 300)]
    large_df = df[df['amount'] >= 300]
    
    segment_counts = [len(small_df), len(medium_df), len(large_df)]
    
    colors = ['lightcoral', 'lightblue', 'lightgreen']
    axes[1,1].pie(segment_counts, labels=segments, colors=colors, autopct='%1.1f%%', startangle=90)
    axes[1,1].set_title('Transaction Distribution by Segment')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()

def create_interactive_dashboard(df: pd.DataFrame) -> go.Figure:
    """Create interactive Plotly dashboard for commission analysis"""
    
    # Create subplots
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('Transaction Amount Distribution', 'Commission Revenue Comparison',
                       'Monthly Transaction Volume', 'Commission Impact by Segment'),
        specs=[[{"secondary_y": False}, {"secondary_y": False}],
               [{"secondary_y": True}, {"secondary_y": False}]]
    )
    
    # Transaction amount histogram
    fig.add_trace(
        go.Histogram(x=df['amount'], nbinsx=50, name='Transaction Amounts',
                    marker_color='skyblue', opacity=0.7),
        row=1, col=1
    )
    
    # Revenue comparison
    revenue_data = {
        'Current': df['commission_current'].sum(),
        'Option 1': df['commission_option1'].sum(),
        'Option 2': df['commission_option2'].sum(),
        'Option 3': df['commission_option3'].sum()
    }
    
    fig.add_trace(
        go.Bar(x=list(revenue_data.keys()), y=list(revenue_data.values()),
               name='Revenue', marker_color=['blue', 'red', 'green', 'orange']),
        row=1, col=2
    )
    
    # Monthly analysis
    monthly_stats = df.groupby(df['date'].dt.to_period('M')).agg({
        'transaction_id': 'count',
        'commission_current': 'sum'
    }).reset_index()
    monthly_stats['month_str'] = monthly_stats['date'].astype(str)
    
    fig.add_trace(
        go.Scatter(x=monthly_stats['month_str'], y=monthly_stats['transaction_id'],
                  name='Transaction Count', mode='lines+markers'),
        row=2, col=1
    )
    
    fig.add_trace(
        go.Scatter(x=monthly_stats['month_str'], y=monthly_stats['commission_current'],
                  name='Revenue', mode='lines+markers', yaxis='y2'),
        row=2, col=1, secondary_y=True
    )
    
    # Segment analysis
    segment_data = []
    for threshold in [150, 300]:
        small_count = len(df[df['amount'] < threshold])
        segment_data.append(small_count)
    
    segment_labels = ['<$150', '$150-$300', '>$300']
    segment_values = [
        len(df[df['amount'] < 150]),
        len(df[(df['amount'] >= 150) & (df['amount'] < 300)]),
        len(df[df['amount'] >= 300])
    ]
    
    fig.add_trace(
        go.Pie(labels=segment_labels, values=segment_values, name='Segments'),
        row=2, col=2
    )
    
    # Update layout
    fig.update_layout(
        height=800,
        showlegend=True,
        title_text="Estética Andrea - Commission Analysis Dashboard",
        title_x=0.5
    )
    
    return fig

def perform_statistical_tests(df: pd.DataFrame) -> Dict:
    """Perform statistical tests on the data"""
    
    results = {}
    
    # Test normality of transaction amounts
    shapiro_stat, shapiro_p = stats.shapiro(df['amount'].sample(min(5000, len(df))))
    results['normality_test'] = {
        'shapiro_statistic': shapiro_stat,
        'shapiro_p_value': shapiro_p,
        'is_normal': shapiro_p > 0.05
    }
    
    # Test for difference in means between segments
    small_amounts = df[df['amount'] < 150]['commission_current']
    large_amounts = df[df['amount'] >= 150]['commission_current']
    
    ttest_stat, ttest_p = stats.ttest_ind(small_amounts, large_amounts)
    results['segment_comparison'] = {
        't_statistic': ttest_stat,
        'p_value': ttest_p,
        'significant_difference': ttest_p < 0.05,
        'small_segment_mean': small_amounts.mean(),
        'large_segment_mean': large_amounts.mean()
    }
    
    # Calculate confidence intervals
    amount_mean = df['amount'].mean()
    amount_sem = stats.sem(df['amount'])
    amount_ci = stats.t.interval(0.9, len(df)-1, loc=amount_mean, scale=amount_sem)
    
    results['confidence_intervals'] = {
        'amount_90pct_ci': amount_ci,
        'amount_mean': amount_mean,
        'amount_std': df['amount'].std()
    }
    
    return results

def generate_business_recommendations(summary: Dict, df: pd.DataFrame) -> Dict:
    """Generate business recommendations based on analysis"""
    
    recommendations = {}
    
    # Analyze each option's performance
    for option in ['option1', 'option2', 'option3']:
        option_data = summary['options_comparison'][option]
        
        # Calculate key metrics
        roi = option_data['revenue_change'] / summary['basic_stats']['total_current_revenue'] * 100
        impact_score = option_data['affected_transactions_pct'] * (roi / 100)
        
        recommendations[option] = {
            'revenue_impact': option_data['revenue_change'],
            'roi_percentage': roi,
            'implementation_complexity': {
                'option1': 'Low',
                'option2': 'Medium', 
                'option3': 'Low'
            }[option],
            'customer_impact_score': impact_score,
            'recommendation_score': roi - (option_data['affected_transactions_pct'] / 10)  # Penalty for customer impact
        }
    
    # Determine best option
    best_option = max(recommendations.keys(), 
                     key=lambda x: recommendations[x]['recommendation_score'])
    
    recommendations['best_option'] = best_option
    recommendations['reasoning'] = f"Option {best_option.replace('option', '')} provides the best balance of revenue increase and customer impact."
    
    return recommendations

# Utility functions for report generation
def format_currency(value: float) -> str:
    """Format currency values for display"""
    return f"${value:,.2f}"

def format_percentage(value: float) -> str:
    """Format percentage values for display"""
    return f"{value:.1f}%"

def export_analysis_results(df: pd.DataFrame, summary: Dict, 
                          recommendations: Dict, filepath: str = 'results/'):
    """Export all analysis results to files"""
    import os
    os.makedirs(filepath, exist_ok=True)
    
    # Export analyzed data
    df.to_csv(f'{filepath}/analyzed_transactions.csv', index=False)
    df.to_excel(f'{filepath}/analyzed_transactions.xlsx', index=False)
    
    # Export summary as JSON
    import json
    with open(f'{filepath}/analysis_summary.json', 'w') as f:
        # Convert non-serializable objects
        summary_copy = summary.copy()
        for key in summary_copy:
            if isinstance(summary_copy[key], dict):
                for subkey in summary_copy[key]:
                    if hasattr(summary_copy[key][subkey], 'to_dict'):
                        summary_copy[key][subkey] = summary_copy[key][subkey].to_dict()
        
        json.dump(summary_copy, f, indent=2, default=str)
    
    # Export recommendations
    with open(f'{filepath}/recommendations.json', 'w') as f:
        json.dump(recommendations, f, indent=2, default=str)
    
    print(f"Analysis results exported to {filepath}")