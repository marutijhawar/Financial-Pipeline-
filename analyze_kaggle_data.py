"""
Analyze Kaggle Financial Data
This dataset already contains calculated ratios and margins, so we analyze those directly.
"""
import logging
import pandas as pd
import numpy as np

from financial_pipeline import ingest_file, clean_financial_data

logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')

def main():
    print("\n" + "="*80)
    print("KAGGLE FINANCIAL DATA ANALYSIS - 226 COMPANIES")
    print("="*80)

    # STEP 1: INGEST
    print("\n[STEP 1] INGESTING DATA...")
    raw_data = ingest_file("data/financialdata.xlsx")
    df = raw_data[0]

    print(f"✓ Loaded {df.shape[0]} companies with {df.shape[1]} metrics")

    # STEP 2: CLEAN
    print("\n[STEP 2] CLEANING DATA...")
    cleaned_data = clean_financial_data(raw_data, statement_type='ratios')
    df = cleaned_data[0]

    quality_score = df.attrs.get('data_quality_score', 0)
    print(f"✓ Data Quality Score: {quality_score}/100")

    # STEP 3: ANALYZE (Direct analysis since ratios are already calculated)
    print("\n" + "="*80)
    print("[STEP 3] ANALYZING FINANCIAL METRICS...")

    # Key metrics available in this dataset
    key_metrics = {
        'profitmargins': 'Net Profit Margin',
        'grossmargins': 'Gross Margin',
        'operatingmargins': 'Operating Margin',
        'ebitdamargins': 'EBITDA Margin',
        'currentratio': 'Current Ratio',
        'debttoequity': 'Debt to Equity',
        'revenuegrowth': 'Revenue Growth',
        'earningsgrowth': 'Earnings Growth',
        'returnonassets': 'Return on Assets',
        'returnonequity': 'Return on Equity'
    }

    available_metrics = [k for k in key_metrics.keys() if k in df.columns]
    print(f"✓ Found {len(available_metrics)} key financial metrics")

    # TOP PERFORMERS BY PROFIT MARGIN
    if 'profitmargins' in df.columns:
        print("\n" + "="*80)
        print("TOP 20 COMPANIES BY NET PROFIT MARGIN")
        print("="*80)

        # Remove NaN and sort
        top_profit = df[df['profitmargins'].notna()].nlargest(20, 'profitmargins')

        print(f"\n{'Company':<30} {'Profit Margin':>15} {'Gross Margin':>15} {'Industry':<20}")
        print("-" * 80)

        for _, row in top_profit.iterrows():
            company = str(row['shortname'])[:28]
            profit_margin = row['profitmargins'] * 100
            gross_margin = row.get('grossmargins', 0) * 100
            industry = str(row.get('industry', 'N/A'))[:18]

            print(f"{company:<30} {profit_margin:>14.2f}% {gross_margin:>14.2f}% {industry:<20}")

    # HIGH GROWTH COMPANIES
    if 'revenuegrowth' in df.columns:
        print("\n" + "="*80)
        print("TOP 15 HIGHEST GROWTH COMPANIES (Revenue Growth)")
        print("="*80)

        top_growth = df[df['revenuegrowth'].notna()].nlargest(15, 'revenuegrowth')

        print(f"\n{'Company':<30} {'Revenue Growth':>16} {'Earnings Growth':>17}")
        print("-" * 65)

        for _, row in top_growth.iterrows():
            company = str(row['shortname'])[:28]
            rev_growth = row['revenuegrowth'] * 100
            earn_growth = row.get('earningsgrowth', 0) * 100 if pd.notna(row.get('earningsgrowth')) else 0

            print(f"{company:<30} {rev_growth:>15.2f}% {earn_growth:>16.2f}%")

    # STRONG BALANCE SHEETS (High Current Ratio, Low Debt to Equity)
    if 'currentratio' in df.columns and 'debttoequity' in df.columns:
        print("\n" + "="*80)
        print("COMPANIES WITH STRONGEST BALANCE SHEETS")
        print("="*80)

        # Filter: Current Ratio > 2, Debt to Equity < 1
        strong_bs = df[
            (df['currentratio'] > 2.0) &
            (df['debttoequity'] < 1.0) &
            (df['currentratio'].notna()) &
            (df['debttoequity'].notna())
        ]

        print(f"\nFound {len(strong_bs)} companies with strong balance sheets")
        print(f"{'Company':<30} {'Current Ratio':>15} {'Debt/Equity':>15}")
        print("-" * 62)

        for _, row in strong_bs.nlargest(15, 'currentratio').iterrows():
            company = str(row['shortname'])[:28]
            current = row['currentratio']
            debt_equity = row['debttoequity']

            print(f"{company:<30} {current:>14.2f}x {debt_equity:>14.2f}x")

    # SUMMARY STATISTICS
    print("\n" + "="*80)
    print("OVERALL MARKET STATISTICS")
    print("="*80)

    stats = {}
    for metric_col, metric_name in key_metrics.items():
        if metric_col in df.columns:
            values = df[metric_col].dropna()
            if len(values) > 0:
                # Convert to percentage for margins/growth
                if 'margin' in metric_col.lower() or 'growth' in metric_col.lower() or 'return' in metric_col.lower():
                    stats[metric_name] = {
                        'median': values.median() * 100,
                        'mean': values.mean() * 100,
                        'max': values.max() * 100
                    }
                else:
                    stats[metric_name] = {
                        'median': values.median(),
                        'mean': values.mean(),
                        'max': values.max()
                    }

    print(f"\n{'Metric':<25} {'Median':>12} {'Mean':>12} {'Best':>12}")
    print("-" * 63)

    for metric_name, values in stats.items():
        median_val = values['median']
        mean_val = values['mean']
        max_val = values['max']

        # Format based on metric type
        if '%' in str(median_val) or median_val > 1:
            print(f"{metric_name:<25} {median_val:>11.2f}% {mean_val:>11.2f}% {max_val:>11.2f}%")
        else:
            print(f"{metric_name:<25} {median_val:>11.2f}x {mean_val:>11.2f}x {max_val:>11.2f}x")

    # INDUSTRY BREAKDOWN
    if 'industry' in df.columns:
        print("\n" + "="*80)
        print("INDUSTRY BREAKDOWN")
        print("="*80)

        industry_counts = df['industry'].value_counts().head(15)

        print(f"\nTop 15 Industries by Company Count:")
        for industry, count in industry_counts.items():
            print(f"  {industry:<40} {count:>3} companies")

    # EXPORT RESULTS
    print("\n" + "="*80)
    print("EXPORTING RESULTS...")

    import os
    os.makedirs("output", exist_ok=True)

    output_path = "output/kaggle_analysis_results.xlsx"

    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        # Full dataset
        df.to_excel(writer, sheet_name='All_Companies', index=False)

        # Top performers
        if 'profitmargins' in df.columns:
            top_profit_full = df[df['profitmargins'].notna()].nlargest(50, 'profitmargins')
            top_profit_full.to_excel(writer, sheet_name='Top_Profit_Margin', index=False)

        if 'revenuegrowth' in df.columns:
            top_growth_full = df[df['revenuegrowth'].notna()].nlargest(50, 'revenuegrowth')
            top_growth_full.to_excel(writer, sheet_name='Top_Growth', index=False)

    print(f"✓ Results exported to: {output_path}")

    # AUDIT TRAIL
    print("\n" + "="*80)
    print("DATA PROVENANCE")
    print("="*80)

    print(f"\n📄 Source: {df.attrs.get('source_file', 'N/A')}")
    print(f"📊 Companies: {df.shape[0]}")
    print(f"📈 Metrics: {df.shape[1]}")
    print(f"✅ Quality Score: {df.attrs.get('data_quality_score', 'N/A')}/100")
    print(f"⏰ Processed: {df.attrs.get('cleaning_timestamp', 'N/A')}")

    print("\n" + "="*80)
    print("✓ ANALYSIS COMPLETE!")
    print("="*80)
    print("\nResults saved to: output/kaggle_analysis_results.xlsx")
    print()

if __name__ == "__main__":
    main()
