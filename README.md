# Financial Pipeline

**Investor-grade data ingestion for financial diligence workflows.**

Built for private equity analysts, investment bankers, and financial professionals who need **defensively engineered** data pipelines with audit trails and validation guarantees.

---

## Key Features

### Stable Interface
- **Always returns `list[pd.DataFrame]`** regardless of source type
- Predictable contracts eliminate downstream type errors
- Single-file sources (CSV) return single-element lists
- Multi-source files (Excel, PDF) return multiple DataFrames

### Defensive Error Handling
- All I/O boundaries wrapped with context-rich error messages
- Errors include: file path, operation type, and root cause
- No silent failures

### Validation Layer
- Every ingested DataFrame validated for:
  - Non-empty datasets
  - Column presence
- Validation failures raise descriptive errors immediately

### Metadata Audit Trail
- Full data provenance tracked via `df.attrs`:
  - `source_file` - Original file path
  - `file_type` - File extension (.csv, .xlsx, .pdf)
  - `ingestion_timestamp` - ISO format timestamp
  - `row_count`, `column_count` - Dataset dimensions
  - `sheet_name` - Excel sheet or PDF table identifier
  - `is_pdf_derived` - Flag for semi-structured PDF data

### PDF Risk Mitigation
- PDF tables flagged as **semi-structured**
- Automatic warnings logged for manual verification
- Never auto-merged with clean CSV/Excel data

### Excel Multi-Sheet Intelligence
- Loads **all sheets** by default to avoid missing split financials
- Automatically filters empty or non-tabular sheets
- Preserves sheet names in metadata

### Structured Logging
- Python `logging` module integration
- **INFO**: Successful ingestion with row/column counts
- **WARNING**: PDF-derived data, skipped empty sheets
- **ERROR**: Raised as exceptions with full context

---

## Installation

```bash
pip install -r requirements.txt
```

---

## Quick Start

### Simple Ingestion

```python
from financial_pipeline import ingest_file

# Ingest any supported file type (CSV, Excel, PDF)
dataframes = ingest_file("financials.xlsx")

# Iterate through all sheets
for df in dataframes:
    print(f"Sheet: {df.attrs['sheet_name']}")
    print(f"Shape: {df.shape}")
    print(f"Source: {df.attrs['source_file']}")
    print(f"Ingested: {df.attrs['ingestion_timestamp']}")

    # Check if data came from PDF (requires manual verification)
    if df.attrs.get('is_pdf_derived', False):
        print("⚠️  WARNING: PDF-derived data - verify manually")
```

### Complete Workflow (INGEST → CLEAN → ANALYZE)

```python
from financial_pipeline import (
    ingest_file,
    clean_financial_data,
    analyze_financial_data
)

# STEP 1: INGEST - Load and validate data
raw_data = ingest_file("data/financial_statements.csv")

# STEP 2: CLEAN - Standardize and validate
cleaned_data = clean_financial_data(
    raw_data,
    statement_type='ratios',          # Validate financial logic
    missing_value_strategy='flag'      # Track missing values
)

# Check data quality
print(f"Data Quality Score: {cleaned_data[0].attrs['data_quality_score']}/100")

# STEP 3: ANALYZE - Calculate financial metrics
results = analyze_financial_data(
    cleaned_data,
    analyses=['profitability', 'leverage', 'quality_score'],
    peer_comparison=True,
    peer_metric='roe'
)

# View profitability analysis
print(results['profitability'][['company', 'roe', 'net_margin', 'roa']].head(10))

# Top investment targets by quality score
comprehensive = results['comprehensive']
top_targets = comprehensive.nlargest(10, 'investment_quality_score')
print(top_targets[['company', 'investment_quality_score', 'roe', 'debt_to_equity']])

# Complete audit trail
print(f"Source: {comprehensive.attrs['source_file']}")
print(f"Ingested: {comprehensive.attrs['ingestion_timestamp']}")
print(f"Cleaned: {comprehensive.attrs['cleaning_timestamp']}")
print(f"Analyzed: {comprehensive.attrs['analysis_timestamp']}")
```

**See `examples/complete_pipeline_demo.ipynb` for interactive demonstration with visualizations.**

---

## Real-World Demo with Kaggle Data

This project includes a complete demonstration using real company financial data.

### Download Dataset

**Recommended Dataset**: Financial Statement Data for Top 200 US Companies

```bash
# Install Kaggle CLI
pip install kaggle

# Download dataset (see data/README.md for setup instructions)
kaggle datasets download -d shoaibzaferkhawaja/financial-statement-data-for-top-200-us-companies
unzip financial-statement-data-for-top-200-us-companies.zip -d data/
```

### Run Demo

```bash
# Quick 5-minute demo
python examples/quickstart_5_minutes.py

# Interactive Jupyter notebook with visualizations
jupyter notebook examples/complete_pipeline_demo.ipynb
```

**See [data/README.md](data/README.md) for detailed download instructions and alternative datasets.**

---

## Supported File Types

| Format | Extension | Returns | Notes |
|--------|-----------|---------|-------|
| CSV | `.csv` | Single DataFrame in list | Most reliable |
| Excel | `.xlsx`, `.xls` | All non-empty sheets | Preserves sheet names |
| PDF | `.pdf` | All extracted tables | **Semi-structured** - requires verification |

---

## Usage Examples

### CSV Ingestion
```python
from financial_pipeline import ingest_file

# Returns single-element list
dataframes = ingest_file("revenue.csv")
df = dataframes[0]

print(df.attrs['source_file'])  # 'revenue.csv'
print(df.attrs['file_type'])     # '.csv'
```

### Excel Multi-Sheet
```python
# Load all sheets from Excel file
dataframes = ingest_file("model.xlsx")

for df in dataframes:
    sheet = df.attrs['sheet_name']
    print(f"Processing {sheet}: {df.shape[0]} rows")
```

### PDF Table Extraction
```python
# Extract tables from PDF (semi-structured)
dataframes = ingest_file("statement.pdf")

for df in dataframes:
    if df.attrs['is_pdf_derived']:
        print("⚠️  Manual verification required")
        print(f"Table: {df.attrs['sheet_name']}")  # e.g., 'page_1_table_1'
```

### Error Handling
```python
from financial_pipeline import ingest_file

try:
    dataframes = ingest_file("missing.csv")
except ValueError as e:
    print(f"File error: {e}")
except RuntimeError as e:
    print(f"Ingestion failed: {e}")
```

---

## Logging Configuration

Enable logging to track ingestion events:

```python
import logging

# Configure root logger
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Now ingestion will log to console
from financial_pipeline import ingest_file
dataframes = ingest_file("data.xlsx")
```

**Example output:**
```
2026-01-03 10:15:23 - financial_pipeline.ingest - INFO - Reading Excel: data.xlsx
2026-01-03 10:15:24 - financial_pipeline.ingest - INFO - Validated data.xlsx[Sheet1]: 1000 rows, 15 columns
2026-01-03 10:15:24 - financial_pipeline.ingest - INFO - Successfully ingested Excel: data.xlsx (3 sheets)
```

---

## API Reference

### `ingest_file(filepath: str) -> list[pd.DataFrame]`

Auto-detect file type and ingest data with validation.

**Parameters:**
- `filepath` (str): Path to data file

**Returns:**
- `list[pd.DataFrame]`: List of validated DataFrames with metadata

**Raises:**
- `ValueError`: File doesn't exist or unsupported type
- `RuntimeError`: Ingestion or validation failed

---

### `validate_dataframe(df: pd.DataFrame, source: str) -> pd.DataFrame`

Validate DataFrame meets minimum quality standards.

**Parameters:**
- `df` (pd.DataFrame): DataFrame to validate
- `source` (str): Source identifier for error messages

**Returns:**
- `pd.DataFrame`: Validated DataFrame

**Raises:**
- `ValueError`: Empty dataset or no columns

---

## Design Philosophy

This pipeline follows the principle: **INGEST → VALIDATE → CLEAN → ANALYZE**

- **Ingestion** reads raw data with defensive error handling
- **Validation** ensures minimum quality standards
- **Cleaning** (separate module) normalizes and transforms
- **Analysis** (separate module) performs calculations

**Never skip validation.** Bad data leads to bad investment decisions.

---

## Breaking Changes from Naive Implementations

### Before (Unreliable)
```python
# Returns different types based on input
result = ingest_file("data.csv")  # Could be DataFrame or list
```

### After (Stable)
```python
# Always returns list[pd.DataFrame]
dataframes = ingest_file("data.csv")  # Always list
df = dataframes[0]  # Extract single DataFrame
```

---

## What This Unlocks

You can credibly state:

> "I've built a **defensively engineered financial data pipeline** suitable for investor analytics with:
> - Stable contracts (predictable return types)
> - Audit trails (full data provenance)
> - Validation guardrails (no silent failures)
> - PDF risk mitigation (semi-structured data flagged)"

This matters in interviews, portfolio demonstrations, and production systems.

---

## Roadmap

### Completed ✓
- Stable interface (always `list[pd.DataFrame]`)
- Defensive error handling
- Validation layer
- Metadata audit trail
- Excel multi-sheet support
- PDF semi-structured flagging
- Structured logging

### Recommended Next Steps
- [ ] Unit tests (CSV, Excel, PDF, edge cases)
- [ ] Extended validation (column requirements, numeric sanity, date validation)
- [ ] Cleaning module (separate from ingestion)
- [ ] Analysis module (financial calculations)

---

## License

MIT License - See LICENSE file for details

---

## Contributing

This is a portfolio/educational project demonstrating professional data engineering practices for financial workflows.

If you use this code:
1. Understand the validation requirements for your use case
2. Extend `validate_dataframe()` with domain-specific checks
3. Never auto-trust PDF-derived data
4. Maintain the INGEST → VALIDATE → CLEAN → ANALYZE separation

---

## Author

Built as a demonstration of institutional-grade financial data engineering practices.

**Target audience:** PE analysts, investment bankers, quantitative researchers, financial engineers

**Standards:** Designed to meet diligence workflow requirements with audit trails and defensive programming.
