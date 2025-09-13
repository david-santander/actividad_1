#!/usr/bin/env python
"""
Execute the complete data analysis for Estética Andrea
This script runs all analysis functions and generates results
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
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import stats

# Import our custom functions
from analysis_functions import *

# Configure visualization settings
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)

def main():
    print("=" * 60)
    print("ANÁLISIS DE DATOS - ESTÉTICA ANDREA")
    print("=" * 60)
    
    # Load data
    print("\n1. Cargando datos...")
    df = load_transaction_data('data/transactions_card.csv')
    print(f"   ✓ Dataset cargado: {len(df):,} transacciones")
    print(f"   ✓ Período: {df['date'].min().strftime('%Y-%m-%d')} a {df['date'].max().strftime('%Y-%m-%d')}")
    
    # Basic statistics
    print("\n2. Estadísticas descriptivas...")
    print(f"   - Desviación estándar: ${df['amount'].std():.2f}")
    print(f"   - Transacciones < $150: {len(df[df['amount'] < 150]):,} ({len(df[df['amount'] < 150])/len(df)*100:.1f}%)")
    print(f"   - Comisión promedio < $150: ${df[df['amount'] < 150]['commission'].mean():.2f}")
    
    # Confidence interval
    ci_90 = np.percentile(df['amount'], [5, 95])
    print(f"   - Intervalo de confianza 90%: ${ci_90[0]:.2f} - ${ci_90[1]:.2f}")
    
    # Apply commission options
    print("\n3. Aplicando opciones de comisión...")
    df_analyzed = analyze_commission_options(df)
    print("   ✓ Opciones aplicadas")
    
    # Generate summary
    print("\n4. Generando resumen de análisis...")
    summary = generate_commission_summary(df_analyzed)
    
    print("\n   COMPARACIÓN DE OPCIONES:")
    print(f"   Ingresos actuales: ${summary['basic_stats']['total_current_revenue']:,.2f}")
    
    for option, data in summary['options_comparison'].items():
        print(f"\n   {option.upper()}:")
        print(f"     - Ingresos totales: ${data['total_revenue']:,.2f}")
        print(f"     - Cambio: ${data['revenue_change']:,.2f} ({data['revenue_change_pct']:+.1f}%)")
        print(f"     - Transacciones afectadas: {data['affected_transactions']:,} ({data['affected_transactions_pct']:.1f}%)")
    
    # Segment analysis
    print("\n5. Análisis por segmentos...")
    for segment, data in summary['segment_analysis'].items():
        print(f"\n   {segment}:")
        print(f"     - Transacciones: {data['transaction_count']:,} ({data['transaction_pct']:.1f}%)")
        print(f"     - Monto promedio: ${data['avg_amount']:.2f}")
        print(f"     - Comisión actual promedio: ${data['current_avg_commission']:.2f}")
    
    # Statistical tests
    print("\n6. Análisis estadístico...")
    statistical_results = perform_statistical_tests(df_analyzed)
    print(f"   - Prueba de normalidad p-valor: {statistical_results['normality_test']['shapiro_p_value']:.6f}")
    print(f"   - Distribución normal: {'No' if statistical_results['normality_test']['shapiro_p_value'] < 0.05 else 'Sí'}")
    
    ci = statistical_results['confidence_intervals']['amount_90pct_ci']
    print(f"   - IC 90%: ${ci[0]:.2f} - ${ci[1]:.2f}")
    print(f"   - Media: ${statistical_results['confidence_intervals']['amount_mean']:.2f}")
    print(f"   - Desviación estándar: ${statistical_results['confidence_intervals']['amount_std']:.2f}")
    
    # Business recommendations
    print("\n7. Generando recomendaciones...")
    recommendations = generate_business_recommendations(summary, df_analyzed)
    
    print(f"\n   OPCIÓN RECOMENDADA: {recommendations['best_option'].upper()}")
    print(f"   Justificación: {recommendations['reasoning']}")
    
    for option in ['option1', 'option2', 'option3']:
        rec_data = recommendations[option]
        print(f"\n   {option.upper()}:")
        print(f"     - Impacto en ingresos: ${rec_data['revenue_impact']:,.2f}")
        print(f"     - ROI: {rec_data['roi_percentage']:+.1f}%")
        print(f"     - Complejidad: {rec_data['implementation_complexity']}")
        print(f"     - Score: {rec_data['recommendation_score']:.2f}")
    
    # Simulation
    print("\n8. Simulación de implementación...")
    best_option = recommendations['best_option']
    commission_col = f'commission_{best_option}'
    
    # Customer impact
    customer_impact = df_analyzed.groupby('customer_segment').agg({
        'transaction_id': 'count',
        'amount': 'mean',
        'commission_current': 'sum',
        commission_col: 'sum'
    }).round(2)
    
    customer_impact['revenue_change'] = customer_impact[commission_col] - customer_impact['commission_current']
    customer_impact['revenue_change_pct'] = (customer_impact['revenue_change'] / customer_impact['commission_current'] * 100).round(1)
    
    print(f"\n   Impacto por segmento de cliente ({best_option}):")
    for segment in customer_impact.index:
        change = customer_impact.loc[segment, 'revenue_change']
        pct = customer_impact.loc[segment, 'revenue_change_pct']
        print(f"   - {segment}: ${change:,.2f} ({pct:+.1f}%)")
    
    # Monthly projection
    monthly_projection = df_analyzed.groupby(df_analyzed['date'].dt.to_period('M')).agg({
        'commission_current': 'sum',
        commission_col: 'sum'
    }).round(2)
    
    monthly_projection['projected_increase'] = monthly_projection[commission_col] - monthly_projection['commission_current']
    
    total_increase = monthly_projection['projected_increase'].sum()
    avg_monthly_increase = monthly_projection['projected_increase'].mean()
    annual_projection = avg_monthly_increase * 12
    
    print(f"\n   MÉTRICAS DE PROYECCIÓN:")
    print(f"   - Incremento total (período): ${total_increase:,.2f}")
    print(f"   - Incremento promedio mensual: ${avg_monthly_increase:,.2f}")
    print(f"   - Proyección anual: ${annual_projection:,.2f}")
    
    # Create visualizations
    print("\n9. Generando visualizaciones...")
    os.makedirs('results', exist_ok=True)
    
    # Distribution plots
    create_distribution_plots(df_analyzed, save_path='results/distribution_analysis.png')
    print("   ✓ Análisis de distribución guardado")
    
    # Commission comparison
    create_commission_comparison_plot(df_analyzed, save_path='results/commission_comparison.png')
    print("   ✓ Comparación de comisiones guardada")
    
    # Interactive dashboard
    interactive_fig = create_interactive_dashboard(df_analyzed)
    interactive_fig.write_html('results/interactive_dashboard.html')
    print("   ✓ Dashboard interactivo guardado")
    
    # Export results
    print("\n10. Exportando resultados...")
    export_analysis_results(df_analyzed, summary, recommendations, 'results/')
    
    # Create executive summary
    executive_summary = f"""
RESUMEN EJECUTIVO - ANÁLISIS DE COMISIONES ESTÉTICA ANDREA
========================================================

DATOS ANALIZADOS:
- Total de transacciones: {len(df_analyzed):,}
- Período: {df['date'].min().strftime('%Y-%m-%d')} a {df['date'].max().strftime('%Y-%m-%d')}
- Ingresos actuales: ${summary['basic_stats']['total_current_revenue']:,.2f}

HALLAZGOS PRINCIPALES:
- {len(df_analyzed[df_analyzed['amount'] < 150]):,} transacciones ({len(df_analyzed[df_analyzed['amount'] < 150])/len(df_analyzed)*100:.1f}%) son menores a $150
- Estas transacciones generan una comisión promedio de solo ${df_analyzed[df_analyzed['amount'] < 150]['commission'].mean():.2f}
- La desviación estándar de montos es ${df_analyzed['amount'].std():.2f}

OPCIÓN RECOMENDADA: {recommendations['best_option'].upper()}
- Incremento en ingresos: ${recommendations[recommendations['best_option']]['revenue_impact']:,.2f}
- ROI: {recommendations[recommendations['best_option']]['roi_percentage']:+.1f}%
- Complejidad: {recommendations[recommendations['best_option']]['implementation_complexity']}

PROYECCIÓN ANUAL: ${annual_projection:,.2f} de incremento en ingresos
"""
    
    with open('results/executive_summary.txt', 'w', encoding='utf-8') as f:
        f.write(executive_summary)
    
    print("\n" + "=" * 60)
    print("ANÁLISIS COMPLETADO EXITOSAMENTE")
    print("=" * 60)
    print("\nArchivos generados en el directorio 'results/':")
    for filename in os.listdir('results'):
        print(f"  - {filename}")
    
    # Return key metrics for document update
    return {
        'total_transactions': len(df_analyzed),
        'period_start': df['date'].min().strftime('%Y-%m-%d'),
        'period_end': df['date'].max().strftime('%Y-%m-%d'),
        'std_dev': df['amount'].std(),
        'transactions_under_150': len(df[df['amount'] < 150]),
        'pct_under_150': len(df[df['amount'] < 150])/len(df)*100,
        'avg_commission_under_150': df[df['amount'] < 150]['commission'].mean(),
        'ci_90_lower': ci_90[0],
        'ci_90_upper': ci_90[1],
        'current_revenue': summary['basic_stats']['total_current_revenue'],
        'option1_revenue': summary['options_comparison']['option1']['total_revenue'],
        'option1_change': summary['options_comparison']['option1']['revenue_change'],
        'option1_change_pct': summary['options_comparison']['option1']['revenue_change_pct'],
        'option1_affected': summary['options_comparison']['option1']['affected_transactions'],
        'option1_affected_pct': summary['options_comparison']['option1']['affected_transactions_pct'],
        'option2_revenue': summary['options_comparison']['option2']['total_revenue'],
        'option2_change': summary['options_comparison']['option2']['revenue_change'],
        'option2_change_pct': summary['options_comparison']['option2']['revenue_change_pct'],
        'option2_affected': summary['options_comparison']['option2']['affected_transactions'],
        'option2_affected_pct': summary['options_comparison']['option2']['affected_transactions_pct'],
        'option3_revenue': summary['options_comparison']['option3']['total_revenue'],
        'option3_change': summary['options_comparison']['option3']['revenue_change'],
        'option3_change_pct': summary['options_comparison']['option3']['revenue_change_pct'],
        'option3_affected': summary['options_comparison']['option3']['affected_transactions'],
        'option3_affected_pct': summary['options_comparison']['option3']['affected_transactions_pct'],
        'best_option': recommendations['best_option'],
        'best_option_roi': recommendations[recommendations['best_option']]['roi_percentage'],
        'annual_projection': annual_projection,
        'monthly_increase': avg_monthly_increase,
        'total_increase': total_increase,
        'shapiro_p': statistical_results['normality_test']['shapiro_p_value'],
        'shapiro_stat': statistical_results['normality_test']['shapiro_statistic'],
        't_stat': statistical_results['segment_comparison']['t_statistic'],
        't_p': statistical_results['segment_comparison']['p_value'],
        'small_mean': statistical_results['segment_comparison']['small_segment_mean'],
        'large_mean': statistical_results['segment_comparison']['large_segment_mean'],
        'amount_mean': statistical_results['confidence_intervals']['amount_mean'],
        'amount_std': statistical_results['confidence_intervals']['amount_std'],
    }

if __name__ == "__main__":
    metrics = main()
    
    # Save metrics to JSON for easy access
    import json
    with open('results/metrics.json', 'w') as f:
        json.dump(metrics, f, indent=2)