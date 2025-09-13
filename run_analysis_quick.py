#!/usr/bin/env python
"""
Quick analysis without visualizations to get metrics
"""

import sys
import os
import warnings
warnings.filterwarnings('ignore')

# Add src to path
sys.path.append('src')

# Import necessary libraries
import pandas as pd
import numpy as np
from scipy import stats
import json

# Import our custom functions
from analysis_functions import *

def main():
    print("Running quick analysis...")
    
    # Load data
    df = load_transaction_data('data/transactions_card.csv')
    print(f"Dataset loaded: {len(df):,} transactions")
    
    # Basic statistics
    std_dev = df['amount'].std()
    trans_under_150 = len(df[df['amount'] < 150])
    pct_under_150 = trans_under_150/len(df)*100
    avg_comm_under_150 = df[df['amount'] < 150]['commission'].mean()
    
    # Confidence interval
    ci_90 = np.percentile(df['amount'], [5, 95])
    
    # Apply commission options
    df_analyzed = analyze_commission_options(df)
    
    # Generate summary
    summary = generate_commission_summary(df_analyzed)
    
    # Statistical tests
    statistical_results = perform_statistical_tests(df_analyzed)
    
    # Business recommendations
    recommendations = generate_business_recommendations(summary, df_analyzed)
    
    # Get best option details
    best_option = recommendations['best_option']
    commission_col = f'commission_{best_option}'
    
    # Monthly projection
    monthly_projection = df_analyzed.groupby(df_analyzed['date'].dt.to_period('M')).agg({
        'commission_current': 'sum',
        commission_col: 'sum'
    }).round(2)
    
    monthly_projection['projected_increase'] = monthly_projection[commission_col] - monthly_projection['commission_current']
    
    total_increase = monthly_projection['projected_increase'].sum()
    avg_monthly_increase = monthly_projection['projected_increase'].mean()
    annual_projection = avg_monthly_increase * 12
    
    # Compile all metrics
    metrics = {
        'total_transactions': len(df_analyzed),
        'period_start': df['date'].min().strftime('%Y-%m-%d'),
        'period_end': df['date'].max().strftime('%Y-%m-%d'),
        'std_dev': round(std_dev, 2),
        'transactions_under_150': trans_under_150,
        'pct_under_150': round(pct_under_150, 1),
        'avg_commission_under_150': round(avg_comm_under_150, 2),
        'ci_90_lower': round(ci_90[0], 2),
        'ci_90_upper': round(ci_90[1], 2),
        'current_revenue': round(summary['basic_stats']['total_current_revenue'], 2),
        'option1_revenue': round(summary['options_comparison']['option1']['total_revenue'], 2),
        'option1_change': round(summary['options_comparison']['option1']['revenue_change'], 2),
        'option1_change_pct': round(summary['options_comparison']['option1']['revenue_change_pct'], 1),
        'option1_affected': summary['options_comparison']['option1']['affected_transactions'],
        'option1_affected_pct': round(summary['options_comparison']['option1']['affected_transactions_pct'], 1),
        'option2_revenue': round(summary['options_comparison']['option2']['total_revenue'], 2),
        'option2_change': round(summary['options_comparison']['option2']['revenue_change'], 2),
        'option2_change_pct': round(summary['options_comparison']['option2']['revenue_change_pct'], 1),
        'option2_affected': summary['options_comparison']['option2']['affected_transactions'],
        'option2_affected_pct': round(summary['options_comparison']['option2']['affected_transactions_pct'], 1),
        'option3_revenue': round(summary['options_comparison']['option3']['total_revenue'], 2),
        'option3_change': round(summary['options_comparison']['option3']['revenue_change'], 2),
        'option3_change_pct': round(summary['options_comparison']['option3']['revenue_change_pct'], 1),
        'option3_affected': summary['options_comparison']['option3']['affected_transactions'],
        'option3_affected_pct': round(summary['options_comparison']['option3']['affected_transactions_pct'], 1),
        'best_option': best_option,
        'best_option_roi': round(recommendations[best_option]['roi_percentage'], 1),
        'annual_projection': round(annual_projection, 2),
        'monthly_increase': round(avg_monthly_increase, 2),
        'total_increase': round(total_increase, 2),
        'shapiro_p': round(statistical_results['normality_test']['shapiro_p_value'], 6),
        'shapiro_stat': round(statistical_results['normality_test']['shapiro_statistic'], 4),
        't_stat': round(statistical_results['segment_comparison']['t_statistic'], 4),
        't_p': round(statistical_results['segment_comparison']['p_value'], 6),
        'small_mean': round(statistical_results['segment_comparison']['small_segment_mean'], 2),
        'large_mean': round(statistical_results['segment_comparison']['large_segment_mean'], 2),
        'amount_mean': round(statistical_results['confidence_intervals']['amount_mean'], 2),
        'amount_std': round(statistical_results['confidence_intervals']['amount_std'], 2),
    }
    
    # Print summary
    print("\n=== KEY METRICS ===")
    print(f"Standard Deviation: ${metrics['std_dev']}")
    print(f"Transactions < $150: {metrics['transactions_under_150']} ({metrics['pct_under_150']}%)")
    print(f"Avg Commission < $150: ${metrics['avg_commission_under_150']}")
    print(f"90% CI: ${metrics['ci_90_lower']} - ${metrics['ci_90_upper']}")
    print(f"\nBest Option: {metrics['best_option']}")
    print(f"Annual Projection: ${metrics['annual_projection']}")
    
    # Save metrics
    os.makedirs('results', exist_ok=True)
    with open('results/metrics.json', 'w') as f:
        json.dump(metrics, f, indent=2)
    
    print("\nMetrics saved to results/metrics.json")
    
    return metrics

if __name__ == "__main__":
    metrics = main()