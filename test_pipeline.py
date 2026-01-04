"""
Test the complete financial pipeline with sample data.
This script demonstrates the full INGEST → CLEAN → ANALYZE workflow.
"""
import sys
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s - %(message)s'
)

from financial_pipeline import (
    ingest_file,
    clean_financial_data,
    analyze_financial_data,
)

def main():
    print("\n" + "="*70)
    print("FINANCIAL PIPELINE - TEST RUN")
    print("="*70)

    # Use sample data
    data_path = "data/sample/sample_financials.csv"

    print(f"\n📂 Using sample dataset: {data_path}")
    print("="*70)

    try:
        # STEP 1: INGEST
        print("\n[STEP 1] INGESTING DATA...")
        raw_data = ingest_file(data_path)

        print(f"✓ Ingested {len(raw_data)} DataFrame(s)")
        print(f"✓ Shape: {raw_data[0].shape[0]} companies × {raw_data[0].shape[1]} metrics")
        print(f"\nCompanies in dataset:")
        if 'Company' in raw_data[0].columns:
            for company in raw_data[0]['Company'].head(10):
                print(f"  • {company}")

        # STEP 2: CLEAN
        print("\n" + "="*70)
        print("[STEP 2] CLEANING DATA...")

        cleaned_data = clean_financial_data(
            raw_data,
            statement_type='ratios',
            missing_value_strategy='flag'
        )

        quality_score = cleaned_data[0].attrs.get('data_quality_score', 'N/A')
        print(f"✓ Cleaning complete")
        print(f"✓ Data Quality Score: {quality_score}/100")

        warnings = cleaned_data[0].attrs.get('validation_warnings', [])
        if warnings:
            print(f"\nValidation Warnings ({len(warnings)}):")
            for warning in warnings:
                print(f"  ⚠ {warning}")

        anomalies = cleaned_data[0].attrs.get('anomalies', [])
        if anomalies:
            print(f"\nAnomalies Detected ({len(anomalies)}):")
            for anomaly in anomalies:
                print(f"  🔍 {anomaly}")

        # STEP 3: ANALYZE
        print("\n" + "="*70)
        print("[STEP 3] ANALYZING FINANCIAL METRICS...")

        results = analyze_financial_data(
            cleaned_data,
            analyses=['profitability', 'leverage', 'quality_score'],
            peer_comparison=True,
            peer_metric='roe'
        )

        print(f"✓ Analysis complete")
        print(f"✓ Generated {len(results)} analysis result sets")

        # Display Results
        comprehensive = results.get('comprehensive')

        if comprehensive is not None:
            print("\n" + "="*70)
            print("TOP 5 COMPANIES BY RETURN ON EQUITY (ROE)")
            print("="*70)

            if 'roe' in comprehensive.columns:
                # Find company column
                company_col = None
                for col in ['company', 'Company', 'name', 'ticker']:
                    if col in comprehensive.columns:
                        company_col = col
                        break

                top_5 = comprehensive.nlargest(5, 'roe')

                if company_col:
                    print(f"\n{'Company':<20} {'ROE':<10} {'ROA':<10} {'Net Margin':<12} {'Quality Score':<10}")
                    print("-" * 70)

                    for _, row in top_5.iterrows():
                        company = row[company_col][:18]
                        roe = row.get('roe', 0)
                        roa = row.get('roa', 0)
                        net_margin = row.get('net_margin', 0)
                        quality = row.get('investment_quality_score', 0)

                        print(f"{company:<20} {roe*100:>8.2f}% {roa*100:>8.2f}% {net_margin*100:>10.2f}% {quality:>13.1f}")
                else:
                    print("\nROE values:")
                    print(top_5[['roe', 'roa', 'net_margin']].to_string())

            # Investment Quality Scores
            if 'investment_quality_score' in comprehensive.columns:
                print("\n" + "="*70)
                print("INVESTMENT QUALITY SCORES")
                print("="*70)

                scores = comprehensive['investment_quality_score']
                print(f"\nAverage Score: {scores.mean():.1f}/100")
                print(f"Median Score: {scores.median():.1f}/100")
                print(f"Best Score: {scores.max():.1f}/100")
                print(f"Lowest Score: {scores.min():.1f}/100")

        # Audit Trail
        print("\n" + "="*70)
        print("DATA PROVENANCE (Audit Trail)")
        print("="*70)

        if comprehensive is not None:
            print(f"\n📄 Source File: {comprehensive.attrs.get('source_file', 'N/A')}")
            print(f"📊 File Type: {comprehensive.attrs.get('file_type', 'N/A')}")
            print(f"⏰ Ingestion Time: {comprehensive.attrs.get('ingestion_timestamp', 'N/A')}")
            print(f"🧹 Cleaning Time: {comprehensive.attrs.get('cleaning_timestamp', 'N/A')}")
            print(f"📈 Analysis Time: {comprehensive.attrs.get('analysis_timestamp', 'N/A')}")
            print(f"✅ Data Quality: {comprehensive.attrs.get('data_quality_score', 'N/A')}/100")

        print("\n" + "="*70)
        print("✓ TEST COMPLETE - Pipeline Working Successfully!")
        print("="*70)

        print("\nNext Steps:")
        print("  1. Download full Kaggle dataset (see data/README.md)")
        print("  2. Run: python examples/quickstart_5_minutes.py")
        print("  3. Explore: jupyter notebook examples/complete_pipeline_demo.ipynb")
        print()

    except FileNotFoundError as e:
        print(f"\n✗ ERROR: {e}")
        print("\nThe sample data file was not found.")
        print("This should not happen - please check the data/sample/ directory.")

    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        print("\nSomething went wrong. Check the error above.")

if __name__ == "__main__":
    main()
