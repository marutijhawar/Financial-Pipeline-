"""
Complete Financial Analysis Pipeline
Runs full INGEST → CLEAN → ANALYZE workflow on financialdata.xlsx
"""
import sys
import logging
import pandas as pd

from financial_pipeline import (
    ingest_file,
    clean_financial_data,
    analyze_financial_data,
)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s - %(message)s'
)

def main():
    print("\n" + "="*70)
    print("FINANCIAL PIPELINE - COMPLETE ANALYSIS")
    print("="*70)
    print("\nDataset: 226 Companies with 40 Financial Metrics")
    print("="*70)

    data_path = "data/financialdata.xlsx"

    try:
        # STEP 1: INGEST
        print("\n[STEP 1] INGESTING DATA...")
        raw_data = ingest_file(data_path)

        df = raw_data[0]
        print(f"✓ Loaded: {df.shape[0]} companies × {df.shape[1]} metrics")

        # Show available columns
        print(f"\nAvailable metrics:")
        for i, col in enumerate(df.columns[:15], 1):
            print(f"  {i}. {col}")
        if len(df.columns) > 15:
            print(f"  ... and {len(df.columns) - 15} more metrics")

        # STEP 2: CLEAN
        print("\n" + "="*70)
        print("[STEP 2] CLEANING & VALIDATING DATA...")

        cleaned_data = clean_financial_data(
            raw_data,
            statement_type='ratios',
            missing_value_strategy='flag'
        )

        df_clean = cleaned_data[0]
        quality_score = df_clean.attrs.get('data_quality_score', 'N/A')

        print(f"✓ Cleaning complete")
        print(f"✓ Data Quality Score: {quality_score}/100")

        # Show warnings
        warnings = df_clean.attrs.get('validation_warnings', [])
        if warnings:
            print(f"\nValidation Warnings ({len(warnings)}):")
            for warning in warnings[:3]:
                print(f"  ⚠ {warning}")
            if len(warnings) > 3:
                print(f"  ... and {len(warnings) - 3} more warnings")

        # Show anomalies
        anomalies = df_clean.attrs.get('anomalies', [])
        if anomalies:
            print(f"\nAnomalies Detected ({len(anomalies)}):")
            for anomaly in anomalies:
                print(f"  🔍 {anomaly}")

        # STEP 3: ANALYZE
        print("\n" + "="*70)
        print("[STEP 3] CALCULATING FINANCIAL METRICS...")

        results = analyze_financial_data(
            cleaned_data,
            analyses=['profitability', 'leverage', 'liquidity', 'quality_score'],
            peer_comparison=True,
            peer_metric='roe'
        )

        print(f"✓ Analysis complete")
        print(f"✓ Generated {len(results)} analysis result sets")

        # Get comprehensive results
        comprehensive = results.get('comprehensive')

        if comprehensive is not None:
            # Find company name column
            company_col = None
            for col in ['company', 'shortName', 'short_name', 'name', 'ticker', 'symbol']:
                if col in comprehensive.columns:
                    company_col = col
                    break

            # TOP PERFORMERS BY ROE
            if 'roe' in comprehensive.columns:
                print("\n" + "="*70)
                print("TOP 15 COMPANIES BY RETURN ON EQUITY (ROE)")
                print("="*70)

                top_15 = comprehensive.nlargest(15, 'roe')

                if company_col:
                    print(f"\n{'Company':<25} {'ROE':>10} {'ROA':>10} {'Net Margin':>12} {'Quality':>10}")
                    print("-" * 70)

                    for _, row in top_15.iterrows():
                        company = str(row[company_col])[:23]
                        roe = row.get('roe', 0) * 100
                        roa = row.get('roa', 0) * 100
                        net_margin = row.get('net_margin', 0) * 100
                        quality = row.get('investment_quality_score', 0)

                        print(f"{company:<25} {roe:>9.2f}% {roa:>9.2f}% {net_margin:>11.2f}% {quality:>9.1f}")

            # INVESTMENT QUALITY SCORES
            if 'investment_quality_score' in comprehensive.columns:
                print("\n" + "="*70)
                print("INVESTMENT QUALITY ANALYSIS")
                print("="*70)

                scores = comprehensive['investment_quality_score']
                print(f"\nScore Distribution:")
                print(f"  Average: {scores.mean():.1f}/100")
                print(f"  Median: {scores.median():.1f}/100")
                print(f"  Best: {scores.max():.1f}/100")
                print(f"  Worst: {scores.min():.1f}/100")

                # Top investment targets
                print(f"\nTOP 10 INVESTMENT TARGETS (by Quality Score):")
                print(f"{'Company':<25} {'Quality':>10} {'ROE':>10} {'D/E Ratio':>12}")
                print("-" * 60)

                top_targets = comprehensive.nlargest(10, 'investment_quality_score')

                for _, row in top_targets.iterrows():
                    if company_col:
                        company = str(row[company_col])[:23]
                        quality = row.get('investment_quality_score', 0)
                        roe = row.get('roe', 0) * 100
                        de_ratio = row.get('debt_to_equity', 0)

                        print(f"{company:<25} {quality:>9.1f} {roe:>9.2f}% {de_ratio:>11.2f}")

            # PEER COMPARISON SUMMARY
            if 'peer_comparison' in results:
                peer = results['peer_comparison']
                summary = peer.attrs.get('peer_comparison_summary', {})

                print("\n" + "="*70)
                print("PEER COMPARISON SUMMARY (ROE)")
                print("="*70)

                print(f"\nCompanies Analyzed: {summary.get('count', 0)}")
                print(f"Median ROE: {summary.get('median', 0)*100:.2f}%")
                print(f"Mean ROE: {summary.get('mean', 0)*100:.2f}%")
                print(f"25th Percentile: {summary.get('p25', 0)*100:.2f}%")
                print(f"75th Percentile: {summary.get('p75', 0)*100:.2f}%")

            # AUDIT TRAIL
            print("\n" + "="*70)
            print("DATA PROVENANCE (Audit Trail)")
            print("="*70)

            print(f"\n📄 Source: {comprehensive.attrs.get('source_file', 'N/A')}")
            print(f"📊 File Type: {comprehensive.attrs.get('file_type', 'N/A')}")
            print(f"⏰ Ingested: {comprehensive.attrs.get('ingestion_timestamp', 'N/A')}")
            print(f"🧹 Cleaned: {comprehensive.attrs.get('cleaning_timestamp', 'N/A')}")
            print(f"📈 Analyzed: {comprehensive.attrs.get('analysis_timestamp', 'N/A')}")
            print(f"✅ Quality: {comprehensive.attrs.get('data_quality_score', 'N/A')}/100")

            # EXPORT RESULTS
            print("\n" + "="*70)
            print("EXPORTING RESULTS...")

            output_path = "output/financial_analysis_results.xlsx"
            import os
            os.makedirs("output", exist_ok=True)

            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                comprehensive.to_excel(writer, sheet_name='Complete_Analysis', index=False)
                if 'peer_comparison' in results:
                    results['peer_comparison'].to_excel(writer, sheet_name='Peer_Comparison', index=False)

            print(f"✓ Results exported to: {output_path}")

        print("\n" + "="*70)
        print("✓ ANALYSIS COMPLETE!")
        print("="*70)
        print("\nNext Steps:")
        print("  • Review output/financial_analysis_results.xlsx")
        print("  • Explore examples/complete_pipeline_demo.ipynb for visualizations")
        print()

    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
