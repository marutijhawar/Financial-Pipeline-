"""
Financial Pipeline - Investor-grade data ingestion for financial diligence workflows.

Complete pipeline: INGEST → CLEAN → ANALYZE → VISUALIZE
"""

__version__ = "2.0.0"

from .ingest import ingest_file, read_csv, read_excel, read_pdf_tables, validate_dataframe
from .clean import clean_financial_data, standardize_columns, validate_financial_data, handle_missing_values
from .analyze import (
    analyze_financial_data,
    calculate_profitability_ratios,
    calculate_liquidity_ratios,
    calculate_leverage_ratios,
    calculate_efficiency_ratios,
    generate_peer_comparison,
    score_investment_quality,
)

__all__ = [
    # Ingestion
    "ingest_file",
    "read_csv",
    "read_excel",
    "read_pdf_tables",
    "validate_dataframe",
    # Cleaning
    "clean_financial_data",
    "standardize_columns",
    "validate_financial_data",
    "handle_missing_values",
    # Analysis
    "analyze_financial_data",
    "calculate_profitability_ratios",
    "calculate_liquidity_ratios",
    "calculate_leverage_ratios",
    "calculate_efficiency_ratios",
    "generate_peer_comparison",
    "score_investment_quality",
]
