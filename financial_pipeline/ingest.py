"""
Investor-grade data ingestion layer.

Designed for financial diligence workflows.
All outputs require validation before analysis.
PDF-derived data is flagged as semi-structured and requires additional scrutiny.
"""
import logging
from datetime import datetime
from pathlib import Path

import pandas as pd
import pdfplumber


# Configure module logger
logger = logging.getLogger(__name__)


def validate_dataframe(df: pd.DataFrame, source: str) -> pd.DataFrame:
    """
    Validate ingested DataFrame meets minimum quality standards.

    Args:
        df: DataFrame to validate
        source: Source identifier for error messages

    Returns:
        Validated DataFrame

    Raises:
        ValueError: If validation fails
    """
    if df.shape[0] == 0:
        raise ValueError(f"Empty dataset from source: {source}")

    if df.shape[1] == 0:
        raise ValueError(f"No columns found in source: {source}")

    logger.info(f"Validated {source}: {df.shape[0]} rows, {df.shape[1]} columns")
    return df


def attach_metadata(
    df: pd.DataFrame,
    filepath: str,
    file_type: str,
    sheet_name: str | None = None,
    is_pdf_derived: bool = False
) -> pd.DataFrame:
    """
    Attach ingestion metadata to DataFrame for audit trail.

    Args:
        df: DataFrame to annotate
        filepath: Source file path
        file_type: File extension/type
        sheet_name: Excel sheet name (if applicable)
        is_pdf_derived: Flag for PDF-extracted data

    Returns:
        DataFrame with metadata attached
    """
    df.attrs["source_file"] = filepath
    df.attrs["file_type"] = file_type
    df.attrs["ingestion_timestamp"] = datetime.now().isoformat()
    df.attrs["row_count"] = df.shape[0]
    df.attrs["column_count"] = df.shape[1]
    df.attrs["is_pdf_derived"] = is_pdf_derived

    if sheet_name is not None:
        df.attrs["sheet_name"] = sheet_name

    if is_pdf_derived:
        logger.warning(
            f"PDF-derived data from {filepath} - treat as semi-structured, "
            "verify accuracy manually"
        )

    return df


def read_csv(filepath: str) -> list[pd.DataFrame]:
    """
    Read CSV file into DataFrame list.

    Args:
        filepath: Path to CSV file

    Returns:
        List containing single validated DataFrame

    Raises:
        RuntimeError: If CSV reading fails
    """
    try:
        logger.info(f"Reading CSV: {filepath}")
        df = pd.read_csv(filepath)
        df = validate_dataframe(df, filepath)
        df = attach_metadata(df, filepath, file_type=".csv")
        logger.info(f"Successfully ingested CSV: {filepath}")
        return [df]
    except Exception as e:
        raise RuntimeError(
            f"Failed to read CSV file.\n"
            f"  File: {filepath}\n"
            f"  Operation: CSV ingestion\n"
            f"  Error: {str(e)}"
        ) from e


def read_excel(filepath: str, sheet_name: str | int | None = None) -> list[pd.DataFrame]:
    """
    Read Excel file into DataFrame list.

    Loads all sheets by default to avoid missing multi-sheet financials.
    Empty or non-tabular sheets are filtered out.

    Args:
        filepath: Path to Excel file
        sheet_name: Specific sheet to load, or None for all sheets

    Returns:
        List of validated DataFrames (one per sheet)

    Raises:
        RuntimeError: If Excel reading fails
    """
    try:
        logger.info(f"Reading Excel: {filepath}")

        # Load all sheets if not specified
        if sheet_name is None:
            all_sheets = pd.read_excel(filepath, sheet_name=None)
            dataframes = []

            for name, df in all_sheets.items():
                # Filter out empty or non-tabular sheets
                if df.shape[0] > 0 and df.shape[1] > 0:
                    df = validate_dataframe(df, f"{filepath}[{name}]")
                    df = attach_metadata(df, filepath, file_type=".xlsx", sheet_name=name)
                    dataframes.append(df)
                else:
                    logger.warning(f"Skipping empty sheet '{name}' in {filepath}")

            if not dataframes:
                raise ValueError(f"No valid sheets found in {filepath}")

            logger.info(
                f"Successfully ingested Excel: {filepath} "
                f"({len(dataframes)} sheets)"
            )
            return dataframes
        else:
            # Load specific sheet
            df = pd.read_excel(filepath, sheet_name=sheet_name)
            df = validate_dataframe(df, f"{filepath}[{sheet_name}]")
            df = attach_metadata(
                df, filepath, file_type=".xlsx",
                sheet_name=str(sheet_name)
            )
            logger.info(f"Successfully ingested Excel sheet: {filepath}[{sheet_name}]")
            return [df]

    except Exception as e:
        raise RuntimeError(
            f"Failed to read Excel file.\n"
            f"  File: {filepath}\n"
            f"  Sheet: {sheet_name if sheet_name is not None else 'all'}\n"
            f"  Operation: Excel ingestion\n"
            f"  Error: {str(e)}"
        ) from e


def read_pdf_tables(filepath: str) -> list[pd.DataFrame]:
    """
    Extract tables from PDF file.

    WARNING: PDF tables are semi-structured and unreliable by nature.
    Always verify PDF-derived data manually before using in analysis.

    Args:
        filepath: Path to PDF file

    Returns:
        List of validated DataFrames (flagged as PDF-derived)

    Raises:
        RuntimeError: If PDF reading fails
    """
    try:
        logger.info(f"Reading PDF: {filepath}")
        tables = []

        with pdfplumber.open(filepath) as pdf:
            for page_num, page in enumerate(pdf.pages, start=1):
                extracted = page.extract_tables()
                for table_num, table in enumerate(extracted, start=1):
                    if table and len(table) > 1:
                        try:
                            df = pd.DataFrame(table[1:], columns=table[0])
                            source_id = f"{filepath}[page_{page_num}_table_{table_num}]"
                            df = validate_dataframe(df, source_id)
                            df = attach_metadata(
                                df, filepath, file_type=".pdf",
                                sheet_name=f"page_{page_num}_table_{table_num}",
                                is_pdf_derived=True
                            )
                            tables.append(df)
                        except Exception as table_error:
                            logger.warning(
                                f"Failed to parse table {table_num} on page {page_num} "
                                f"of {filepath}: {str(table_error)}"
                            )

        if not tables:
            raise ValueError(f"No valid tables found in PDF: {filepath}")

        logger.info(
            f"Successfully ingested PDF: {filepath} ({len(tables)} tables) - "
            "VERIFY MANUALLY"
        )
        return tables

    except Exception as e:
        raise RuntimeError(
            f"Failed to read PDF file.\n"
            f"  File: {filepath}\n"
            f"  Operation: PDF table extraction\n"
            f"  Error: {str(e)}"
        ) from e


def ingest_file(filepath: str) -> list[pd.DataFrame]:
    """
    Auto-detect file type and ingest data with validation.

    Returns a stable interface (always list[pd.DataFrame]) regardless of source.
    All DataFrames include metadata for audit trail and are validated.

    Supported formats:
    - CSV: Returns single-element list
    - Excel: Returns all sheets (or specified sheet)
    - PDF: Returns all extracted tables (flagged as semi-structured)

    Args:
        filepath: Path to data file

    Returns:
        List of validated DataFrames with metadata

    Raises:
        ValueError: If file type is unsupported
        RuntimeError: If ingestion fails
    """
    path = Path(filepath)

    if not path.exists():
        raise ValueError(f"File does not exist: {filepath}")

    suffix = path.suffix.lower()

    logger.info(f"Starting ingestion: {filepath} (type: {suffix})")

    if suffix == '.csv':
        return read_csv(filepath)
    elif suffix in ('.xlsx', '.xls'):
        return read_excel(filepath)
    elif suffix == '.pdf':
        return read_pdf_tables(filepath)
    else:
        raise ValueError(
            f"Unsupported file type: {suffix}\n"
            f"  File: {filepath}\n"
            f"  Supported types: .csv, .xlsx, .xls, .pdf"
        )
