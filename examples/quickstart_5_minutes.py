"""
5-Minute Financial Pipeline Demo

Demonstrates the complete INGEST → CLEAN → ANALYZE workflow with real data.

Download dataset first (see data/README.md):
https://www.kaggle.com/datasets/shoaibzaferkhawaja/financial-statement-data-for-top-200-us-companies

Usage:
    python examples/quickstart_5_minutes.py
"""
import logging

from financial_pipeline import ingest_file, clean_financial_data, calculate_profitability_ratios


def main():
    """Run quick demonstration of the financial pipeline."""

    # Setup logging to see what's happening
    logging.basicConfig(
        level=logging.INFO,
        format='%(levelname)s - %(message)s'
    )

    print("\n" + "="*70)
    print("FINANCIAL PIPELINE - 5-MINUTE DEMO")
    print("="*70)

    # Update this path to match your downloaded dataset
    data_path = "data/financial_statements.csv"  # Adjust if needed

    try:
        # STEP 1: INGEST
        print("\n[1/3] INGESTING DATA...")
        print(f"  Reading: {data_path}")

        raw_data = ingest_file(data_path)

        print(f"  ✓ Ingested {len(raw_data)} DataFrame(s)")
        print(f"  ✓ Shape: {raw_data[0].shape[0]} rows × {raw_data[0].shape[1]} columns")

        # STEP 2: CLEAN
        print("\n[2/3] CLEANING DATA...")

        cleaned_data = clean_financial_data(raw_data, statement_type='ratios')

        quality_score = cleaned_data[0].attrs.get('data_quality_score', 'N/A')
        print(f"  ✓ Cleaning complete")
        print(f"  ✓ Data Quality Score: {quality_score}/100")

        warnings = cleaned_data[0].attrs.get('validation_warnings', [])
        if warnings:
            print(f"  ⚠  Validation warnings: {len(warnings)}")

        # STEP 3: ANALYZE
        print("\n[3/3] ANALYZING FINANCIAL METRICS...")

        results = calculate_profitability_ratios(cleaned_data[0])

        print(f"  ✓ Calculated profitability ratios")

        # Display top companies by ROE
        if 'roe' in results.columns:
            print("\n" + "="*70)
            print("TOP 10 COMPANIES BY RETURN ON EQUITY (ROE)")
            print("="*70)

            top_companies = results.nlargest(10, 'roe')

            # Identify column for company name
            company_col = None
            for col in ['company', 'name', 'ticker', 'symbol']:
                if col in top_companies.columns:
                    company_col = col
                    break

            if company_col:
                display_cols = [company_col, 'roe']
                if 'net_margin' in top_companies.columns:
                    display_cols.append('net_margin')
                if 'roa' in top_companies.columns:
                    display_cols.append('roa')

                print(top_companies[display_cols].to_string(index=False))
            else:
                print("Note: No company name column found. Showing first 10 rows with ROE:")
                print(results[['roe']].head(10).to_string())

        # Show audit trail
        print("\n" + "="*70)
        print("DATA PROVENANCE (Audit Trail)")
        print("="*70)

        print(f"  Source File: {results.attrs.get('source_file', 'N/A')}")
        print(f"  File Type: {results.attrs.get('file_type', 'N/A')}")
        print(f"  Ingestion Time: {results.attrs.get('ingestion_timestamp', 'N/A')}")
        print(f"  Cleaning Time: {results.attrs.get('cleaning_timestamp', 'N/A')}")
        print(f"  Data Quality: {results.attrs.get('data_quality_score', 'N/A')}/100")

        profitability_ratios = results.attrs.get('profitability_ratios_calculated', [])
        if profitability_ratios:
            print(f"  Ratios Calculated: {', '.join(profitability_ratios)}")

        print("\n" + "="*70)
        print("✓ DEMO COMPLETE")
        print("="*70)
        print("\nNext steps:")
        print("  • Explore examples/complete_pipeline_demo.ipynb for full analysis")
        print("  • Try running with your own financial data")
        print("  • Check data/ folder for more Kaggle datasets")
        print()

    except FileNotFoundError:
        print(f"\n✗ ERROR: Data file not found: {data_path}")
        print("\nPlease download the dataset first:")
        print("  1. See data/README.md for instructions")
        print("  2. Or visit: https://www.kaggle.com/datasets/shoaibzaferkhawaja/financial-statement-data-for-top-200-us-companies")
        print("  3. Update the 'data_path' variable in this script if needed")
        print()

    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        print("\nCheck:")
        print("  • Data file exists and is readable")
        print("  • CSV format is correct")
        print("  • All dependencies installed: pip install -r requirements.txt")
        print()


if __name__ == "__main__":
    main()
