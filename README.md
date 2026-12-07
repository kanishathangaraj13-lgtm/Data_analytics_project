# Data Cleaning & Structural Validation

## Objective
Transform a raw employee dataset into a reliable format by removing duplicate records,
handling missing and invalid values, standardizing formats, and validating the structure.

## Files
- `raw_employee_data.csv` — sample dataset containing duplicates, missing values,
  inconsistent date formats, inconsistent department capitalization, and an invalid age.
- `clean_data.py` — Python script that cleans and validates the dataset.
- `cleaned_employee_data.csv` — generated output after running the script.

## Requirements
- Python 3
- pandas

Install pandas:
```bash
pip install pandas
```

## How to run
Keep all files in the same folder, then run:
```bash
python clean_data.py
```

The script creates `cleaned_employee_data.csv`.

## Cleaning steps
1. Load the CSV file.
2. Remove duplicate rows.
3. Standardize names, emails, and department names.
4. Convert invalid age and salary values to missing values.
5. Standardize dates to YYYY-MM-DD.
6. Fill missing numeric values using the median and missing email values with a placeholder.
7. Validate required columns, unique record IDs, age range, and positive salary.
8. Save the cleaned dataset.

## Note
This is a demonstration dataset created for the internship activity. For a real dataset,
review the data rules and choose missing-value handling methods appropriate to the data.
