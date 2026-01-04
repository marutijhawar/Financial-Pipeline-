"""
Financial analysis module for calculating investment metrics.

Designed for PE analysts and investment bankers.
Calculates profitability, liquidity, leverage, and efficiency ratios.
"""
import logging
from datetime import datetime
from typing import Dict, List, Optional

import pandas as pd
import numpy as np


# Configure module logger
logger = logging.getLogger(__name__)


def calculate_profitability_ratios(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate profitability ratios.

    Ratios calculated:
    - ROE (Return on Equity) = Net Income / Shareholders' Equity
    - ROA (Return on Assets) = Net Income / Total Assets
    - Gross Margin = (Revenue - COGS) / Revenue
    - Operating Margin = Operating Income / Revenue
    - Net Margin = Net Income / Revenue

    Args:
        df: DataFrame with financial data

    Returns:
        DataFrame with profitability ratios added

    Raises:
        ValueError: If required columns are missing
    """
    result = df.copy()
    ratios_calculated = []

    # ROE - Return on Equity
    if 'net_income' in df.columns and 'shareholders_equity' in df.columns:
        result['roe'] = df['net_income'] / df['shareholders_equity']
        ratios_calculated.append('roe')
        logger.info("Calculated ROE (Return on Equity)")
    else:
        logger.warning("Cannot calculate ROE - missing net_income or shareholders_equity")

    # ROA - Return on Assets
    if 'net_income' in df.columns and 'total_assets' in df.columns:
        result['roa'] = df['net_income'] / df['total_assets']
        ratios_calculated.append('roa')
        logger.info("Calculated ROA (Return on Assets)")
    else:
        logger.warning("Cannot calculate ROA - missing net_income or total_assets")

    # Gross Margin
    if 'total_revenue' in df.columns and 'cogs' in df.columns:
        result['gross_margin'] = (df['total_revenue'] - df['cogs']) / df['total_revenue']
        ratios_calculated.append('gross_margin')
        logger.info("Calculated Gross Margin")
    elif 'gross_profit' in df.columns and 'total_revenue' in df.columns:
        result['gross_margin'] = df['gross_profit'] / df['total_revenue']
        ratios_calculated.append('gross_margin')
        logger.info("Calculated Gross Margin (using gross_profit)")

    # Operating Margin
    if 'operating_income' in df.columns and 'total_revenue' in df.columns:
        result['operating_margin'] = df['operating_income'] / df['total_revenue']
        ratios_calculated.append('operating_margin')
        logger.info("Calculated Operating Margin")

    # Net Margin
    if 'net_income' in df.columns and 'total_revenue' in df.columns:
        result['net_margin'] = df['net_income'] / df['total_revenue']
        ratios_calculated.append('net_margin')
        logger.info("Calculated Net Margin")

    # Store metadata
    result.attrs.update(df.attrs)  # Preserve previous metadata
    result.attrs['profitability_ratios_calculated'] = ratios_calculated

    logger.info(f"Profitability analysis complete: {len(ratios_calculated)} ratios calculated")

    return result


def calculate_liquidity_ratios(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate liquidity ratios for short-term financial health.

    Ratios calculated:
    - Current Ratio = Current Assets / Current Liabilities
    - Quick Ratio = (Current Assets - Inventory) / Current Liabilities
    - Cash Ratio = Cash / Current Liabilities
    - Working Capital = Current Assets - Current Liabilities

    Args:
        df: DataFrame with financial data

    Returns:
        DataFrame with liquidity ratios added
    """
    result = df.copy()
    ratios_calculated = []

    # Current Ratio
    if 'current_assets' in df.columns and 'current_liabilities' in df.columns:
        result['current_ratio'] = df['current_assets'] / df['current_liabilities']
        ratios_calculated.append('current_ratio')

        # Flag liquidity concerns
        low_liquidity = result[result['current_ratio'] < 1.0]
        if len(low_liquidity) > 0:
            logger.warning(f"Low liquidity (current ratio < 1.0) for {len(low_liquidity)} entries")

        logger.info("Calculated Current Ratio")

    # Quick Ratio (Acid Test)
    if all(col in df.columns for col in ['current_assets', 'inventory', 'current_liabilities']):
        result['quick_ratio'] = (df['current_assets'] - df['inventory']) / df['current_liabilities']
        ratios_calculated.append('quick_ratio')
        logger.info("Calculated Quick Ratio")
    elif all(col in df.columns for col in ['current_assets', 'current_liabilities']):
        # If no inventory column, use current assets directly
        result['quick_ratio'] = df['current_assets'] / df['current_liabilities']
        ratios_calculated.append('quick_ratio')
        logger.info("Calculated Quick Ratio (no inventory adjustment)")

    # Cash Ratio
    if 'cash' in df.columns and 'current_liabilities' in df.columns:
        result['cash_ratio'] = df['cash'] / df['current_liabilities']
        ratios_calculated.append('cash_ratio')
        logger.info("Calculated Cash Ratio")
    elif 'cash_and_equivalents' in df.columns and 'current_liabilities' in df.columns:
        result['cash_ratio'] = df['cash_and_equivalents'] / df['current_liabilities']
        ratios_calculated.append('cash_ratio')
        logger.info("Calculated Cash Ratio (using cash_and_equivalents)")

    # Working Capital
    if 'current_assets' in df.columns and 'current_liabilities' in df.columns:
        result['working_capital'] = df['current_assets'] - df['current_liabilities']
        ratios_calculated.append('working_capital')
        logger.info("Calculated Working Capital")

    # Store metadata
    result.attrs.update(df.attrs)
    result.attrs['liquidity_ratios_calculated'] = ratios_calculated

    logger.info(f"Liquidity analysis complete: {len(ratios_calculated)} metrics calculated")

    return result


def calculate_leverage_ratios(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate leverage ratios for debt and solvency analysis.

    Ratios calculated:
    - Debt-to-Equity = Total Debt / Shareholders' Equity
    - Debt-to-Assets = Total Debt / Total Assets
    - Equity Multiplier = Total Assets / Shareholders' Equity
    - Interest Coverage = EBIT / Interest Expense (if available)

    Args:
        df: DataFrame with financial data

    Returns:
        DataFrame with leverage ratios added
    """
    result = df.copy()
    ratios_calculated = []

    # Debt-to-Equity
    if 'total_debt' in df.columns and 'shareholders_equity' in df.columns:
        result['debt_to_equity'] = df['total_debt'] / df['shareholders_equity']
        ratios_calculated.append('debt_to_equity')

        # Flag high leverage (PE/LBO context)
        high_leverage = result[result['debt_to_equity'] > 2.0]
        if len(high_leverage) > 0:
            logger.warning(f"High leverage (D/E > 2.0) for {len(high_leverage)} entries - potential LBO targets")

        logger.info("Calculated Debt-to-Equity Ratio")

    # Debt-to-Assets
    if 'total_debt' in df.columns and 'total_assets' in df.columns:
        result['debt_to_assets'] = df['total_debt'] / df['total_assets']
        ratios_calculated.append('debt_to_assets')
        logger.info("Calculated Debt-to-Assets Ratio")

    # Equity Multiplier (DuPont Analysis component)
    if 'total_assets' in df.columns and 'shareholders_equity' in df.columns:
        result['equity_multiplier'] = df['total_assets'] / df['shareholders_equity']
        ratios_calculated.append('equity_multiplier')
        logger.info("Calculated Equity Multiplier")

    # Interest Coverage
    if 'operating_income' in df.columns and 'interest_expense' in df.columns:
        # Avoid division by zero
        result['interest_coverage'] = np.where(
            df['interest_expense'] != 0,
            df['operating_income'] / df['interest_expense'],
            np.nan
        )
        ratios_calculated.append('interest_coverage')

        # Flag low coverage
        low_coverage = result[(result['interest_coverage'] < 2.0) & (result['interest_coverage'].notna())]
        if len(low_coverage) > 0:
            logger.warning(f"Low interest coverage (< 2.0) for {len(low_coverage)} entries - debt sustainability concern")

        logger.info("Calculated Interest Coverage Ratio")

    # Store metadata
    result.attrs.update(df.attrs)
    result.attrs['leverage_ratios_calculated'] = ratios_calculated

    # Count high leverage companies (safely)
    if 'debt_to_equity' in result.columns:
        result.attrs['high_leverage_count'] = len(result[result['debt_to_equity'] > 2.0])
    else:
        result.attrs['high_leverage_count'] = 0

    logger.info(f"Leverage analysis complete: {len(ratios_calculated)} ratios calculated")

    return result


def calculate_efficiency_ratios(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate efficiency ratios for operational performance.

    Ratios calculated:
    - Asset Turnover = Revenue / Total Assets
    - Inventory Turnover = COGS / Average Inventory (if available)
    - Receivables Turnover = Revenue / Average Receivables (if available)

    Args:
        df: DataFrame with financial data

    Returns:
        DataFrame with efficiency ratios added
    """
    result = df.copy()
    ratios_calculated = []

    # Asset Turnover
    if 'total_revenue' in df.columns and 'total_assets' in df.columns:
        result['asset_turnover'] = df['total_revenue'] / df['total_assets']
        ratios_calculated.append('asset_turnover')
        logger.info("Calculated Asset Turnover")

    # Inventory Turnover
    if 'cogs' in df.columns and 'inventory' in df.columns:
        result['inventory_turnover'] = df['cogs'] / df['inventory']
        ratios_calculated.append('inventory_turnover')
        logger.info("Calculated Inventory Turnover")

    # Receivables Turnover
    if 'total_revenue' in df.columns and 'accounts_receivable' in df.columns:
        result['receivables_turnover'] = df['total_revenue'] / df['accounts_receivable']

        # Days Sales Outstanding
        result['days_sales_outstanding'] = 365 / result['receivables_turnover']
        ratios_calculated.extend(['receivables_turnover', 'days_sales_outstanding'])
        logger.info("Calculated Receivables Turnover and DSO")

    # Store metadata
    result.attrs.update(df.attrs)
    result.attrs['efficiency_ratios_calculated'] = ratios_calculated

    logger.info(f"Efficiency analysis complete: {len(ratios_calculated)} ratios calculated")

    return result


def generate_peer_comparison(
    dataframes: List[pd.DataFrame],
    metric: str = 'roe'
) -> pd.DataFrame:
    """
    Generate peer comparison analysis across companies.

    Calculates percentiles and rankings for specified metric.

    Args:
        dataframes: List of DataFrames (one per company or combined)
        metric: Metric to compare (e.g., 'roe', 'net_margin', 'debt_to_equity')

    Returns:
        DataFrame with peer comparison statistics
    """
    # Combine all dataframes
    if len(dataframes) == 1:
        combined = dataframes[0].copy()
    else:
        combined = pd.concat(dataframes, ignore_index=True)

    if metric not in combined.columns:
        raise ValueError(f"Metric '{metric}' not found in data. Available: {combined.columns.tolist()}")

    # Remove NaN values for metric
    valid_data = combined[combined[metric].notna()].copy()

    if len(valid_data) == 0:
        logger.warning(f"No valid data for metric '{metric}'")
        return pd.DataFrame()

    # Calculate percentiles
    valid_data[f'{metric}_percentile'] = valid_data[metric].rank(pct=True) * 100

    # Add quartile classification
    valid_data[f'{metric}_quartile'] = pd.qcut(
        valid_data[metric],
        q=4,
        labels=['Q1 (Bottom 25%)', 'Q2', 'Q3', 'Q4 (Top 25%)'],
        duplicates='drop'
    )

    # Calculate summary statistics
    summary = {
        'metric': metric,
        'count': len(valid_data),
        'mean': valid_data[metric].mean(),
        'median': valid_data[metric].median(),
        'std': valid_data[metric].std(),
        'min': valid_data[metric].min(),
        'max': valid_data[metric].max(),
        'p25': valid_data[metric].quantile(0.25),
        'p75': valid_data[metric].quantile(0.75),
    }

    logger.info(f"Peer comparison for '{metric}': {len(valid_data)} companies analyzed")
    logger.info(f"  Median: {summary['median']:.3f}, Mean: {summary['mean']:.3f}")

    # Store metadata
    valid_data.attrs['peer_comparison_metric'] = metric
    valid_data.attrs['peer_comparison_summary'] = summary

    return valid_data


def score_investment_quality(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate investment quality score (0-100) for PE deal screening.

    Scoring model:
    - Profitability (30%): ROE, Net Margin
    - Liquidity (20%): Current Ratio
    - Leverage (25%): Debt/Equity (inverse), Interest Coverage
    - Efficiency (15%): Asset Turnover
    - Growth (10%): Revenue growth (if available)

    Args:
        df: DataFrame with calculated financial ratios

    Returns:
        DataFrame with 'investment_quality_score' column added
    """
    result = df.copy()
    scores = pd.DataFrame(index=df.index)

    # Profitability Score (30 points max)
    profitability_score = 0
    if 'roe' in df.columns:
        # ROE > 15% is excellent, scale accordingly
        roe_score = np.clip(df['roe'] * 100 / 15, 0, 20)  # Max 20 points
        scores['roe_score'] = roe_score
        profitability_score += roe_score

    if 'net_margin' in df.columns:
        # Net margin > 10% is excellent
        margin_score = np.clip(df['net_margin'] * 100 / 10, 0, 10)  # Max 10 points
        scores['margin_score'] = margin_score
        profitability_score += margin_score

    # Liquidity Score (20 points max)
    liquidity_score = 0
    if 'current_ratio' in df.columns:
        # Current ratio of 2.0 is ideal
        liquidity_score = np.clip(df['current_ratio'] * 10, 0, 20)
        scores['liquidity_score'] = liquidity_score

    # Leverage Score (25 points max) - Lower is better
    leverage_score = 0
    if 'debt_to_equity' in df.columns:
        # D/E < 0.5 is excellent, > 2.0 is risky
        leverage_score = np.clip(25 - (df['debt_to_equity'] * 12.5), 0, 15)  # Max 15 points
        scores['leverage_score'] = leverage_score

    if 'interest_coverage' in df.columns:
        # Interest coverage > 5 is excellent
        coverage_score = np.clip(df['interest_coverage'] * 2, 0, 10)  # Max 10 points
        scores['coverage_score'] = coverage_score
        leverage_score += coverage_score

    # Efficiency Score (15 points max)
    efficiency_score = 0
    if 'asset_turnover' in df.columns:
        # Asset turnover > 1.5 is excellent
        efficiency_score = np.clip(df['asset_turnover'] * 10, 0, 15)
        scores['efficiency_score'] = efficiency_score

    # Growth Score (10 points max) - Placeholder
    growth_score = 0
    if 'revenue_growth' in df.columns:
        # Revenue growth > 10% is excellent
        growth_score = np.clip(df['revenue_growth'] * 100, 0, 10)
        scores['growth_score'] = growth_score

    # Total score - handle both Series and scalar values
    def safe_fillna(value):
        """Safely handle fillna for both Series and scalar values."""
        if hasattr(value, 'fillna'):
            return value.fillna(0)
        return value if value != 0 else 0

    total_score = (
        safe_fillna(profitability_score) +
        safe_fillna(liquidity_score) +
        safe_fillna(leverage_score) +
        safe_fillna(efficiency_score) +
        safe_fillna(growth_score)
    )

    result['investment_quality_score'] = np.clip(total_score, 0, 100)

    # Store metadata
    result.attrs.update(df.attrs)
    result.attrs['scoring_criteria'] = 'PE investment quality model v1'
    result.attrs['score_components'] = list(scores.columns)

    logger.info(f"Investment quality scoring complete")
    logger.info(f"  Mean score: {result['investment_quality_score'].mean():.1f}/100")
    logger.info(f"  Median score: {result['investment_quality_score'].median():.1f}/100")

    return result


def analyze_financial_data(
    dataframes: List[pd.DataFrame],
    analyses: List[str] = ['all'],
    peer_comparison: bool = False,
    peer_metric: str = 'roe'
) -> Dict[str, pd.DataFrame]:
    """
    Master analysis function - runs comprehensive financial analysis suite.

    Args:
        dataframes: List of cleaned DataFrames from clean module
        analyses: List of analysis types or ['all']
            Options: 'profitability', 'liquidity', 'leverage', 'efficiency', 'quality_score', 'all'
        peer_comparison: Whether to generate cross-company comparison
        peer_metric: Metric to use for peer comparison

    Returns:
        Dictionary of analysis results:
        {
            'profitability': DataFrame,
            'liquidity': DataFrame,
            'leverage': DataFrame,
            'efficiency': DataFrame,
            'quality_score': DataFrame,
            'peer_comparison': DataFrame (if enabled)
        }

    Raises:
        RuntimeError: If analysis fails
        ValueError: If required columns missing
    """
    results = {}

    logger.info(f"Starting financial analysis of {len(dataframes)} DataFrame(s)")

    # Determine which analyses to run
    run_all = 'all' in analyses
    run_profitability = run_all or 'profitability' in analyses
    run_liquidity = run_all or 'liquidity' in analyses
    run_leverage = run_all or 'leverage' in analyses
    run_efficiency = run_all or 'efficiency' in analyses
    run_quality = run_all or 'quality_score' in analyses

    try:
        # Combine dataframes for analysis
        if len(dataframes) == 1:
            combined = dataframes[0].copy()
        else:
            combined = pd.concat(dataframes, ignore_index=True)

        # Run requested analyses
        if run_profitability:
            combined = calculate_profitability_ratios(combined)
            results['profitability'] = combined.copy()

        if run_liquidity:
            combined = calculate_liquidity_ratios(combined)
            results['liquidity'] = combined.copy()

        if run_leverage:
            combined = calculate_leverage_ratios(combined)
            results['leverage'] = combined.copy()

        if run_efficiency:
            combined = calculate_efficiency_ratios(combined)
            results['efficiency'] = combined.copy()

        if run_quality:
            combined = score_investment_quality(combined)
            results['quality_score'] = combined.copy()

        # Peer comparison
        if peer_comparison and peer_metric in combined.columns:
            peer_results = generate_peer_comparison([combined], metric=peer_metric)
            results['peer_comparison'] = peer_results

        # Add analysis metadata to final result
        combined.attrs['analysis_timestamp'] = datetime.now().isoformat()
        combined.attrs['analyses_performed'] = analyses
        combined.attrs['peer_comparison_enabled'] = peer_comparison

        # Store the comprehensive result
        results['comprehensive'] = combined

        logger.info(f"Financial analysis complete: {len(results)} result sets generated")

        return results

    except Exception as e:
        source = dataframes[0].attrs.get('source_file', 'unknown') if dataframes else 'unknown'
        raise RuntimeError(
            f"Failed to analyze financial data.\n"
            f"  Source: {source}\n"
            f"  Operation: Financial analysis\n"
            f"  Analyses requested: {analyses}\n"
            f"  Error: {str(e)}"
        ) from e
