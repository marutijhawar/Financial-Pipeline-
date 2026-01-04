# Financial Data Sources

This directory stores financial datasets for the pipeline demo. Data files are git-ignored to keep the repository lightweight.

## Recommended Dataset (Primary)

**Financial Statement Data for Top 200 US Companies**

- **Kaggle URL**: https://www.kaggle.com/datasets/shoaibzaferkhawaja/financial-statement-data-for-top-200-us-companies
- **Format**: CSV
- **Size**: ~2-5 MB
- **Contents**: Balance sheet and income statement ratios for 200 major US companies
- **Use Case**: Profitability analysis, leverage analysis, PE deal screening

---

## Download Instructions

### Option 1: Kaggle CLI (Recommended)

1. **Install Kaggle CLI**:
   ```bash
   pip install kaggle
   ```

2. **Set up Kaggle API credentials**:
   - Go to https://www.kaggle.com/settings
   - Scroll to "API" section
   - Click "Create New API Token"
   - This downloads `kaggle.json` to your Downloads folder
   - Move it to the correct location:
     ```bash
     mkdir -p ~/.kaggle
     mv ~/Downloads/kaggle.json ~/.kaggle/
     chmod 600 ~/.kaggle/kaggle.json
     ```

3. **Download the dataset**:
   ```bash
   cd financial-pipeline-github
   kaggle datasets download -d shoaibzaferkhawaja/financial-statement-data-for-top-200-us-companies
   unzip financial-statement-data-for-top-200-us-companies.zip -d data/
   rm financial-statement-data-for-top-200-us-companies.zip
   ```

4. **Verify the download**:
   ```bash
   ls -lh data/*.csv
   ```

### Option 2: Manual Download

1. Go to the dataset page: https://www.kaggle.com/datasets/shoaibzaferkhawaja/financial-statement-data-for-top-200-us-companies
2. Click the "Download" button (requires Kaggle account)
3. Extract the ZIP file
4. Move the CSV file(s) to this `data/` directory

---

## Alternative Datasets

If the primary dataset is unavailable or you want different data:

### 1. SEC Filings (More Comprehensive)
- **URL**: https://www.kaggle.com/datasets/finnhub/reported-financials
- **Format**: ZIP archive with multiple files
- **Use Case**: Multi-period historical analysis, SEC 10-K/10-Q data

### 2. S&P 500 Company Financials
- **URL**: https://www.kaggle.com/datasets/cnic92/200-financial-indicators-of-us-stocks-20142018
- **Format**: CSV
- **Use Case**: Time series analysis, longitudinal studies

### 3. Company Fundamentals
- **URL**: https://www.kaggle.com/datasets/rish59/financial-statements-of-major-companies2009-2023
- **Format**: Excel or CSV
- **Use Case**: Multi-year panel data, bankruptcy prediction

---

## Expected File Structure

After downloading, your directory should look like:

```
data/
├── README.md (this file)
├── financial_statements.csv  (or similar name)
└── .gitkeep
```

**Note**: The actual CSV filename may vary depending on the dataset. Update your demo scripts accordingly.

---

##Quick Test

Once you've downloaded the data, test the pipeline:

```bash
python examples/quickstart_5_minutes.py
```

Or open the Jupyter notebook:

```bash
jupyter notebook examples/complete_pipeline_demo.ipynb
```

---

## Data Privacy & Ethics

- This pipeline is designed for **publicly available financial data only**
- Never commit actual proprietary financial data to git
- All demo datasets should be from public sources (SEC filings, Kaggle, etc.)
- When using real company data, ensure compliance with data usage policies

---

## Troubleshooting

**Issue**: `kaggle: command not found`
```bash
pip install --upgrade kaggle
```

**Issue**: `403 Forbidden` when downloading
- Ensure you've accepted the dataset's terms on Kaggle website
- Verify your kaggle.json credentials are correct

**Issue**: Dataset structure different than expected
- Check the actual CSV column names after download
- Update column mappings in `clean.py` if needed
- Use `standardize_columns()` with custom mapping

---

## Need Help?

If you encounter issues downloading data:
1. Check the dataset is still available on Kaggle (datasets sometimes get removed)
2. Try an alternative dataset from the list above
3. Create a small sample CSV manually for testing (see examples in tests/fixtures/)
