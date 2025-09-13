"""
Data Generator for Estética Andrea Transaction Analysis
Generates realistic transaction data for case study analysis.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_transaction_data(n_transactions=2500, random_seed=42):
    """
    Generate realistic transaction data for Estética Andrea
    
    Requirements from case study:
    - 2,500+ transactions analyzed
    - Standard deviation of $162.2
    - 36% of transactions < $150 with avg commission $4.3
    - 90% confidence interval between $150-$370
    - Minimum transaction amount $70 (no services below this)
    
    Parameters:
    -----------
    n_transactions : int
        Number of transactions to generate (default: 2500)
    random_seed : int
        Random seed for reproducibility
        
    Returns:
    --------
    pd.DataFrame
        DataFrame with transaction data
    """
    np.random.seed(random_seed)
    random.seed(random_seed)
    
    # Generate base transaction amounts using mixed distribution
    # to achieve the required statistical properties
    
    # 36% of transactions should be < $150
    low_transactions = int(n_transactions * 0.36)
    high_transactions = n_transactions - low_transactions
    
    # Generate low-value transactions (< $150)
    # Target average commission of $4.3 for these
    # Commission = amount * 0.0352 * 1.16 = amount * 0.0408, so target amount ≈ $105
    low_amounts = np.random.gamma(shape=3.0, scale=30, size=low_transactions)
    low_amounts = np.clip(low_amounts, 70, 149.99)  # Ensure < $150
    
    # Generate high-value transactions (>= $150)
    # Use mixed distribution to achieve the target statistics
    # 90% confidence interval should be $150-$370
    high_amounts_normal = np.random.normal(loc=260, scale=80, size=int(high_transactions*0.8))
    high_amounts_high = np.random.exponential(scale=150, size=int(high_transactions*0.2)) + 300
    high_amounts = np.concatenate([high_amounts_normal, high_amounts_high])
    high_amounts = np.clip(high_amounts, 150, 2000)  # Reasonable upper limit
    
    # Ensure we have the right number of high transactions
    if len(high_amounts) < high_transactions:
        additional = np.random.normal(loc=260, scale=80, size=high_transactions - len(high_amounts))
        additional = np.clip(additional, 150, 2000)
        high_amounts = np.concatenate([high_amounts, additional])
    elif len(high_amounts) > high_transactions:
        high_amounts = high_amounts[:high_transactions]
    
    # Combine and shuffle
    all_amounts = np.concatenate([low_amounts, high_amounts])
    np.random.shuffle(all_amounts)
    
    # Adjust to meet exact standard deviation requirement
    current_std = np.std(all_amounts)
    target_std = 162.2
    adjustment_factor = target_std / current_std
    all_amounts = all_amounts * adjustment_factor
    
    # Ensure minimum amount constraint
    all_amounts = np.clip(all_amounts, 70, None)
    
    # Generate transaction dates (last 18 months of operations)
    start_date = datetime(2022, 7, 1)  # 18 months before analysis
    end_date = datetime(2024, 1, 1)
    
    transaction_dates = []
    for _ in range(n_transactions):
        random_days = random.randint(0, (end_date - start_date).days)
        transaction_date = start_date + timedelta(days=random_days)
        transaction_dates.append(transaction_date)
    
    # Generate customer segments
    customer_segments = np.random.choice(
        ['Regular', 'VIP', 'New', 'Occasional'], 
        size=n_transactions, 
        p=[0.45, 0.15, 0.25, 0.15]
    )
    
    # Generate service types
    service_types = np.random.choice([
        'Corte de Cabello', 'Manicure', 'Pedicure', 'Tinte', 
        'Tratamiento Capilar', 'Depilación', 'Limpieza Facial', 
        'Maquillaje', 'Peinado Evento', 'Combo Servicios'
    ], size=n_transactions, p=[0.25, 0.15, 0.12, 0.10, 0.08, 0.08, 0.07, 0.05, 0.05, 0.05])
    
    # Generate payment methods (focus on card transactions)
    payment_methods = np.random.choice(
        ['Tarjeta', 'Efectivo', 'Transferencia'], 
        size=n_transactions, 
        p=[0.85, 0.10, 0.05]  # 85% card payments as per case study
    )
    
    # Generate transaction IDs
    transaction_ids = [f"TXN_{str(i+1).zfill(6)}" for i in range(n_transactions)]
    
    # Calculate commissions (only for card transactions)
    commissions = []
    for amount, method in zip(all_amounts, payment_methods):
        if method == 'Tarjeta':
            base_commission = amount * 0.0352  # 3.52%
            commission_with_tax = base_commission * 1.16  # + 16% IVA
            commissions.append(round(commission_with_tax, 2))
        else:
            commissions.append(0.0)
    
    # Generate day of week and hour patterns (realistic business patterns)
    days_of_week = []
    hours = []
    
    for date in transaction_dates:
        day_of_week = date.strftime('%A')
        days_of_week.append(day_of_week)
        
        # Generate realistic business hours
        if day_of_week in ['Saturday', 'Sunday']:
            # Weekend hours: 10 AM - 6 PM (8 hours)
            weekend_hours = [10, 11, 12, 13, 14, 15, 16, 17]
            weekend_probs = [0.05, 0.08, 0.12, 0.18, 0.20, 0.18, 0.12, 0.07]
            hour = np.random.choice(weekend_hours, p=weekend_probs)
        else:
            # Weekday hours: 9 AM - 7 PM (10 hours)
            weekday_hours = [9, 10, 11, 12, 13, 14, 15, 16, 17, 18]
            weekday_probs = [0.03, 0.05, 0.08, 0.10, 0.12, 0.15, 0.18, 0.15, 0.10, 0.04]
            hour = np.random.choice(weekday_hours, p=weekday_probs)
        hours.append(hour)
    
    # Create DataFrame
    df = pd.DataFrame({
        'transaction_id': transaction_ids,
        'date': transaction_dates,
        'amount': np.round(all_amounts, 2),
        'service_type': service_types,
        'payment_method': payment_methods,
        'customer_segment': customer_segments,
        'commission': commissions,
        'day_of_week': days_of_week,
        'hour': hours
    })
    
    # Sort by date
    df = df.sort_values('date').reset_index(drop=True)
    
    return df

def calculate_commission_stats(df):
    """
    Calculate commission statistics to validate against case study requirements
    """
    # Filter only card transactions
    card_transactions = df[df['payment_method'] == 'Tarjeta'].copy()
    
    # Calculate statistics
    stats = {
        'total_transactions': len(card_transactions),
        'mean_amount': card_transactions['amount'].mean(),
        'std_amount': card_transactions['amount'].std(),
        'min_amount': card_transactions['amount'].min(),
        'max_amount': card_transactions['amount'].max(),
        'transactions_under_150': len(card_transactions[card_transactions['amount'] < 150]),
        'pct_under_150': len(card_transactions[card_transactions['amount'] < 150]) / len(card_transactions) * 100,
        'avg_commission_under_150': card_transactions[card_transactions['amount'] < 150]['commission'].mean(),
        'confidence_interval_90': np.percentile(card_transactions['amount'], [5, 95])
    }
    
    return stats

def save_datasets(df, data_dir='data'):
    """
    Save datasets in multiple formats
    """
    import os
    os.makedirs(data_dir, exist_ok=True)
    
    # Save complete dataset
    df.to_csv(f'{data_dir}/transactions_raw.csv', index=False)
    df.to_excel(f'{data_dir}/transactions_raw.xlsx', index=False)
    
    # Save card transactions only (for main analysis)
    card_df = df[df['payment_method'] == 'Tarjeta'].copy()
    card_df.to_csv(f'{data_dir}/transactions_card.csv', index=False)
    
    # Save cleaned dataset (remove outliers if any)
    # Remove transactions above 99th percentile as extreme outliers
    q99 = card_df['amount'].quantile(0.99)
    clean_df = card_df[card_df['amount'] <= q99].copy()
    clean_df.to_csv(f'{data_dir}/transactions_clean.csv', index=False)
    
    print(f"Datasets saved to {data_dir}/ directory:")
    print(f"  - transactions_raw.csv ({len(df)} total transactions)")
    print(f"  - transactions_card.csv ({len(card_df)} card transactions)")
    print(f"  - transactions_clean.csv ({len(clean_df)} clean card transactions)")
    print(f"  - transactions_raw.xlsx (Excel format)")

if __name__ == "__main__":
    # Generate the dataset
    print("Generating Estética Andrea transaction dataset...")
    
    df = generate_transaction_data(n_transactions=2500, random_seed=42)
    
    # Calculate and display statistics
    stats = calculate_commission_stats(df)
    
    print("\n=== Dataset Statistics (Card Transactions Only) ===")
    print(f"Total transactions: {stats['total_transactions']:,}")
    print(f"Mean amount: ${stats['mean_amount']:.2f}")
    print(f"Standard deviation: ${stats['std_amount']:.2f}")
    print(f"Amount range: ${stats['min_amount']:.2f} - ${stats['max_amount']:.2f}")
    print(f"Transactions < $150: {stats['transactions_under_150']:,} ({stats['pct_under_150']:.1f}%)")
    print(f"Average commission for transactions < $150: ${stats['avg_commission_under_150']:.2f}")
    print(f"90% confidence interval: ${stats['confidence_interval_90'][0]:.2f} - ${stats['confidence_interval_90'][1]:.2f}")
    
    # Save datasets
    save_datasets(df)
    
    print("\nDataset generation completed successfully!")