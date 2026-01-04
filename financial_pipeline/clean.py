"""
Data cleaning module for financial datasets.

Designed for investor-grade financial diligence workflows.
Never silently modifies data - all operations are logged and tracked.
"""
import logging
import re
from datetime import datetime
from typing import Dict, List, Optional

import pandas as pd
import numpy as np


# Configure module logger
logger = logging.getLogger(__name__)


# Common financial statement column name variations
COLUMN_MAPPINGS = {
    # Revenue variations
    'total revenue': 'total_revenue',
    'revenue': 'total_revenue',
    'sales': 'total_revenue',
    'total sales': 'total_revenue',

    # Income variations
    'net income': 'net_income',
    'net profit': 'net_income',
    'earnings': 'net_income',
    'net earnings': 'net_income',

    # Assets
    'total assets': 'total_assets',
    'assets': 'total_assets',

    # Liabilities
    'total liabilities': 'total_liabilities',
    'liabilities': 'total_liabilities',

    # Equity
    'shareholders equity': 'shareholders_equity',
    'stockholders equity': 'stockholders_equity',
    'total equity': 'shareholders_equity',
    'equity': 'shareholders_equity',

    # Debt
    'total debt': 'total_debt',
    'debt': 'total_debt',
    'long term debt': 'long_term_debt',

    # Operating metrics
    'operating income': 'operating_income',
    'ebit': 'operating_income',
    'cost of goods sold': 'cogs',
    'cogs': 'cogs',
}


def to_snake_case(name: str) -> str:
    """
    Convert column name to snake_case.

    Args:
        name: Column name to convert

    Returns:
        Snake case version of name
    """
    # Remove special characters except spaces and underscores
    name = re.sub(r'[^\w\s]', '', str(name))
    # Replace spaces with underscores
    name = name.strip().lower().replace(' ', '_')
    # Remove multiple consecutive underscores
    name = re.sub(r'_+', '_', name)
    return name


def standardize_columns(
    df: pd.DataFrame,
    column_map: Optional[Dict[str, str]] = None
) -> pd.DataFrame:
    """
    Standardize column names to consistent format.

    Converts to snake_case and applies common financial statement mappings.
    Preserves original column names in df.attrs for audit trail.

    Args:
        df: DataFrame with potentially inconsistent column names
        column_map: Optional custom mapping dict (key=original, value=standard)

    Returns:
        DataFrame with standardized column names
    """
    original_columns = df.columns.tolist()

    # Start with snake_case conversion
    new_columns = {col: to_snake_case(col) for col in df.columns}

    # Apply common financial mappings
    for old_name, new_name in COLUMN_MAPPINGS.items():
        old_snake = to_snake_case(old_name)
        for col in new_columns:
            if new_columns[col] == old_snake:
                new_columns[col] = new_name

    # Apply custom mappings if provided
    if column_map:
        for old_col, new_col in column_map.items():
            if old_col in new_columns:
                new_columns[old_col] = new_col

    # Rename columns
    df = df.rename(columns=new_columns)

    # Store original names in metadata
    df.attrs['original_columns'] = original_columns
    df.attrs['column_standardization_applied'] = True

    logger.info(f"Standardized {len(original_columns)} column names")

    return df


def validate_financial_data(
    df: pd.DataFrame,
    statement_type: Optional[str] = None
) -> pd.DataFrame:
    """
    Validate financial data for logical consistency.

    Args:
        df: DataFrame to validate
        statement_type: Type of financial statement
            Options: 'income_statement', 'balance_sheet', 'cash_flow', 'ratios', None

    Returns:
        Validated DataFrame with warnings in df.attrs['validation_warnings']

    Raises:
        ValueError: If critical validation fails
    """
    warnings = []

    # Check for numeric columns
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    non_numeric = set(df.columns) - set(numeric_cols) - {'company', 'ticker', 'period', 'date', 'sector', 'industry'}

    if non_numeric:
        logger.warning(f"Non-numeric columns found: {non_numeric}")
        warnings.append(f"Non-numeric columns: {list(non_numeric)}")

    # Balance sheet specific validation
    if statement_type == 'balance_sheet':
        required_cols = ['total_assets', 'total_liabilities', 'shareholders_equity']
        if all(col in df.columns for col in required_cols):
            # Check balance sheet equation: Assets = Liabilities + Equity
            df['_balance_check'] = df['total_assets'] - (df['total_liabilities'] + df['shareholders_equity'])
            tolerance = df['total_assets'].abs() * 0.01  # 1% tolerance for rounding

            unbalanced = df[df['_balance_check'].abs() > tolerance]
            if len(unbalanced) > 0:
                warning_msg = f"Balance sheet equation violated for {len(unbalanced)} rows"
                logger.warning(warning_msg)
                warnings.append(warning_msg)

            df = df.drop(columns=['_balance_check'])

    # Income statement validation
    if statement_type == 'income_statement':
        # Check for negative revenue (should be rare)
        if 'total_revenue' in df.columns:
            negative_revenue = df[df['total_revenue'] < 0]
            if len(negative_revenue) > 0:
                warning_msg = f"Negative revenue found for {len(negative_revenue)} rows"
                logger.warning(warning_msg)
                warnings.append(warning_msg)

    # General validations
    # Check for extreme outliers in ratios
    for col in numeric_cols:
        if 'ratio' in col.lower() or 'margin' in col.lower() or col in ['roe', 'roa', 'roic']:
            extreme = df[(df[col] > 10) | (df[col] < -10)]  # Ratios > 1000% unusual
            if len(extreme) > 0:
                warning_msg = f"Extreme values in {col}: {len(extreme)} rows"
                logger.warning(warning_msg)
                warnings.append(warning_msg)

    # Check for duplicate rows
    duplicates = df.duplicated()
    if duplicates.sum() > 0:
        warning_msg = f"Found {duplicates.sum()} duplicate rows"
        logger.warning(warning_msg)
        warnings.append(warning_msg)

    # Store warnings in metadata
    df.attrs['validation_warnings'] = warnings
    df.attrs['validation_applied'] = True

    if warnings:
        logger.info(f"Validation complete with {len(warnings)} warnings")
    else:
        logger.info("Validation complete - no issues found")

    return df


def handle_missing_values(
    df: pd.DataFrame,
    strategy: str = 'flag'
) -> pd.DataFrame:
    """
    Handle missing values in financial data.

    Args:
        df: DataFrame with potential missing values
        strategy: How to handle missing values
            - 'flag': Keep NaN but track in metadata (default, safest)
            - 'forward_fill': Use previous period value (for time series)
            - 'zero': Replace with 0 (use cautiously)
            - 'drop': Remove rows with missing critical values

    Returns:
        DataFrame with missing values handled according to strategy
    """
    missing_before = df.isna().sum().sum()

    if missing_before == 0:
        logger.info("No missing values found")
        df.attrs['missing_value_strategy'] = 'none_needed'
        return df

    # Track which columns have missing values
    missing_by_column = df.isna().sum()
    missing_cols = missing_by_column[missing_by_column > 0].to_dict()

    logger.info(f"Found {missing_before} missing values across {len(missing_cols)} columns")

    if strategy == 'flag':
        # Keep NaN, just log
        pass

    elif strategy == 'forward_fill':
        df = df.fillna(method='ffill')
        logger.info("Applied forward fill to missing values")

    elif strategy == 'zero':
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        df[numeric_cols] = df[numeric_cols].fillna(0)
        logger.warning("Replaced missing values with 0 - verify this is appropriate")

    elif strategy == 'drop':
        df = df.dropna()
        logger.info(f"Dropped {missing_before} rows with missing values")

    else:
        raise ValueError(f"Unknown strategy: {strategy}. Use: flag, forward_fill, zero, drop")

    missing_after = df.isna().sum().sum()

    # Store metadata
    df.attrs['missing_value_strategy'] = strategy
    df.attrs['missing_before'] = int(missing_before)
    df.attrs['missing_after'] = int(missing_after)
    df.attrs['missing_by_column'] = missing_cols

    return df


def detect_financial_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """
    Detect suspicious patterns in financial data.

    Flags potential data quality issues without modifying data.

    Args:
        df: DataFrame to check for anomalies

    Returns:
        DataFrame with df.attrs['anomalies'] containing list of flagged issues
    """
    anomalies = []

    # Revenue = 0 but Net Income > 0
    if 'total_revenue' in df.columns and 'net_income' in df.columns:
        suspicious = df[(df['total_revenue'] == 0) & (df['net_income'] > 0)]
        if len(suspicious) > 0:
            anomaly = f"Revenue=0 but Income>0: {len(suspicious)} rows"
            logger.warning(anomaly)
            anomalies.append(anomaly)

    # Negative assets (should never happen)
    if 'total_assets' in df.columns:
        negative_assets = df[df['total_assets'] < 0]
        if len(negative_assets) > 0:
            anomaly = f"Negative assets: {len(negative_assets)} rows"
            logger.warning(anomaly)
            anomalies.append(anomaly)

    # Extreme debt/equity ratios
    if 'debt_to_equity' in df.columns:
        extreme_leverage = df[df['debt_to_equity'] > 10]
        if len(extreme_leverage) > 0:
            anomaly = f"Extreme leverage (D/E > 10): {len(extreme_leverage)} rows"
            logger.warning(anomaly)
            anomalies.append(anomaly)

    # Extreme P/E ratios
    if 'pe_ratio' in df.columns:
        extreme_pe = df[(df['pe_ratio'] > 500) | (df['pe_ratio'] < -100)]
        if len(extreme_pe) > 0:
            anomaly = f"Extreme P/E ratios: {len(extreme_pe)} rows"
            logger.warning(anomaly)
            anomalies.append(anomaly)

    # Store anomalies in metadata
    df.attrs['anomalies'] = anomalies
    df.attrs['anomaly_detection_applied'] = True

    if anomalies:
        logger.info(f"Detected {len(anomalies)} types of anomalies")
    else:
        logger.info("No anomalies detected")

    return df


def calculate_data_quality_score(df: pd.DataFrame) -> int:
    """
    Calculate overall data quality score (0-100).

    Based on:
    - Missing value percentage (40 points max)
    - Validation warnings (30 points max)
    - Anomalies (30 points max)

    Args:
        df: DataFrame to score

    Returns:
        Quality score from 0-100
    """
    score = 100

    # Missing values penalty
    total_cells = df.shape[0] * df.shape[1]
    missing_cells = df.isna().sum().sum()
    missing_pct = (missing_cells / total_cells) * 100 if total_cells > 0 else 0
    missing_penalty = min(40, missing_pct * 2)  # Max 40 point penalty
    score -= missing_penalty

    # Validation warnings penalty
    warnings = df.attrs.get('validation_warnings', [])
    warning_penalty = min(30, len(warnings) * 10)  # 10 points per warning, max 30
    score -= warning_penalty

    # Anomalies penalty
    anomalies = df.attrs.get('anomalies', [])
    anomaly_penalty = min(30, len(anomalies) * 10)  # 10 points per anomaly, max 30
    score -= anomaly_penalty

    return max(0, int(score))


def clean_financial_data(
    dataframes: List[pd.DataFrame],
    statement_type: Optional[str] = None,
    column_map: Optional[Dict[str, str]] = None,
    missing_value_strategy: str = 'flag'
) -> List[pd.DataFrame]:
    """
    Master cleaning function for financial data.

    Applies comprehensive cleaning pipeline:
    1. Standardize column names
    2. Validate financial logic
    3. Handle missing values
    4. Detect anomalies
    5. Calculate data quality score

    Maintains stable list[pd.DataFrame] interface and preserves ingestion metadata.

    Args:
        dataframes: List of DataFrames from ingestion
        statement_type: Type of financial statement (for validation)
        column_map: Optional custom column mappings
        missing_value_strategy: How to handle missing values

    Returns:
        List of cleaned DataFrames with metadata

    Raises:
        RuntimeError: If cleaning fails
    """
    cleaned_dataframes = []

    logger.info(f"Starting cleaning of {len(dataframes)} DataFrame(s)")

    for idx, df in enumerate(dataframes):
        try:
            # Get source info for logging
            source = df.attrs.get('source_file', f'dataframe_{idx}')
            logger.info(f"Cleaning: {source}")

            # Apply cleaning pipeline
            df = standardize_columns(df, column_map=column_map)
            df = validate_financial_data(df, statement_type=statement_type)
            df = handle_missing_values(df, strategy=missing_value_strategy)
            df = detect_financial_anomalies(df)

            # Calculate quality score
            quality_score = calculate_data_quality_score(df)

            # Add cleaning metadata
            df.attrs['cleaning_timestamp'] = datetime.now().isoformat()
            df.attrs['cleaning_operations_applied'] = [
                'standardize_columns',
                'validate_financial_data',
                'handle_missing_values',
                'detect_financial_anomalies'
            ]
            df.attrs['data_quality_score'] = quality_score

            logger.info(
                f"Cleaning complete for {source}: "
                f"Quality Score = {quality_score}/100"
            )

            cleaned_dataframes.append(df)

        except Exception as e:
            source_file = df.attrs.get('source_file', 'unknown')
            raise RuntimeError(
                f"Failed to clean financial data.\n"
                f"  Source: {source_file}\n"
                f"  DataFrame: {idx + 1} of {len(dataframes)}\n"
                f"  Operation: Data cleaning pipeline\n"
                f"  Error: {str(e)}"
            ) from e

    logger.info(f"Successfully cleaned {len(cleaned_dataframes)} DataFrame(s)")

    return cleaned_dataframes
