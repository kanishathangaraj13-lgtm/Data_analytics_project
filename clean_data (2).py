"""
Data Cleaning & Structural Validation — Activity 1

Usage:
    pip install pandas numpy
    python clean_data.py

Put retail_orders_raw.csv in the same folder as this script.
The raw CSV is read only and is never overwritten.

This script profiles any CSV, removes exact duplicate rows, applies cautious
standardization to common retail-order columns when present, and records each
change in cleaning_log.csv. Review the rules and validation report against your
dataset's actual data dictionary before submitting.
"""
from pathlib import Path
import re
import pandas as pd
import numpy as np

BASE = Path(__file__).resolve().parent
RAW_FILE = BASE / "retail_orders_raw.csv"

if not RAW_FILE.exists():
    raise FileNotFoundError(
        "Missing retail_orders_raw.csv. Copy the original file from the task "
        "Project Files into this folder. Do not rename or edit its contents."
    )

# Read as strings first to preserve the original values for profiling and audit.
raw = pd.read_csv(RAW_FILE, dtype="string", keep_default_na=False)
clean = raw.copy()
log = []

def record(column, problem, rule, changed, reason):
    log.append({
        "Column": column,
        "Problem": problem,
        "Rule applied": rule,
        "Rows affected": int(changed),
        "Reason": reason,
    })

def changed_count(before, after):
    return int((before.fillna("").astype(str) != after.fillna("").astype(str)).sum())

# 1) Profile the original data before changing anything.
profile_rows = []
for col in raw.columns:
    values = raw[col].astype("string").str.strip()
    profile_rows.append({
        "Column": col,
        "Inferred type": str(pd.to_numeric(values, errors="coerce").dtype)
            if values.ne("").any() and pd.to_numeric(values, errors="coerce").notna().sum() == values.ne("").sum()
            else "text",
        "Missing or blank values": int(values.eq("").sum()),
        "Distinct nonblank values": int(values[values.ne("")].nunique()),
        "Duplicate values beyond first": int(values[values.ne("")].duplicated().sum()),
    })

profile = pd.DataFrame(profile_rows)
profile_summary = pd.DataFrame([{
    "Metric": "Raw row count", "Value": len(raw)
}, {
    "Metric": "Raw column count", "Value": len(raw.columns)
}, {
    "Metric": "Exact duplicate rows", "Value": int(raw.duplicated().sum())
}])

# 2) Remove exact duplicate rows.
before_rows = len(clean)
clean = clean.drop_duplicates(keep="first").copy()
record(
    "All columns", "Exact duplicate records",
    "Drop exact duplicate rows, keeping the first occurrence.",
    before_rows - len(clean),
    "Exact duplicate records can inflate counts and totals."
)

# 3) Standardize whitespace in text columns, without changing raw data.
for col in clean.columns:
    before = clean[col].copy()
    clean[col] = clean[col].astype("string").str.replace(r"\s+", " ", regex=True).str.strip()
    n = changed_count(before, clean[col])
    if n:
        record(col, "Leading, trailing, or repeated whitespace",
               "Trim values and collapse repeated whitespace to one space.",
               n, "Consistent whitespace prevents visually duplicate categories.")

# Helper to match column names despite spaces/case differences.
def find_column(*candidates):
    lookup = {re.sub(r"[^a-z0-9]", "", c.lower()): c for c in clean.columns}
    for candidate in candidates:
        key = re.sub(r"[^a-z0-9]", "", candidate.lower())
        if key in lookup:
            return lookup[key]
    return None

# 4) Standardize common city variants if a city column exists.
city_col = find_column("city", "customer_city", "shipping_city")
if city_col:
    before = clean[city_col].copy()
    def normalize_city(value):
        if not str(value).strip():
            return ""
        title = str(value).strip().title()
        aliases = {
            "Bangalore": "Bengaluru",
            "Bengaluru": "Bengaluru",
            "Bombay": "Mumbai",
            "Madras": "Chennai",
            "Gurgaon": "Gurugram",
        }
        return aliases.get(title, title)
    clean[city_col] = clean[city_col].map(normalize_city).astype("string")
    n = changed_count(before, clean[city_col])
    record(city_col, "City capitalization or known spelling variants",
           "Apply title case and map known aliases (e.g. Bangalore to Bengaluru).",
           n, "Consolidates known equivalent city labels; unknown names are not guessed.")

# 5) Normalize common text/category columns to title case.
for col in [find_column("customer_name", "product_name", "category", "state")]:
    if col:
        before = clean[col].copy()
        clean[col] = clean[col].map(
            lambda x: str(x).title() if str(x).strip() else ""
        ).astype("string")
        n = changed_count(before, clean[col])
        if n:
            record(col, "Inconsistent capitalization",
                   "Convert nonblank text values to title case.",
                   n, "Improves consistency for grouping and filtering.")

# 6) Parse common date columns where possible; retain unparseable values as blank
# and log them. No rows are dropped automatically for date issues.
for col in [find_column("order_date", "date", "purchase_date", "delivery_date")]:
    if col:
        before = clean[col].copy()
        parsed = pd.to_datetime(clean[col].replace("", pd.NA), errors="coerce", dayfirst=True)
        valid_original = clean[col].ne("")
        invalid = valid_original & parsed.isna()
        clean[col] = parsed.dt.strftime("%Y-%m-%d").fillna("").astype("string")
        n_format = changed_count(before, clean[col]) - int(invalid.sum())
        record(col, "Mixed or inconsistent date formats",
               "Parse recognizable dates and format them as YYYY-MM-DD; unparseable nonblank dates become blank.",
               max(n_format, 0), "A single date format supports sorting and date validation.")
        if invalid.any():
            record(col, "Unparseable date values",
                   "Flag unparseable dates as blank; do not infer a date.",
                   int(invalid.sum()), "The correct date cannot be safely inferred from invalid text.")

# 7) Convert common numeric fields to numeric values only if all nonblank values parse.
numeric_candidates = {
    "quantity": ("quantity", "qty", "units"),
    "unit_price": ("unit_price", "price", "unit_cost"),
    "discount": ("discount", "discount_percent"),
    "rating": ("rating", "review_rating"),
}
for output_name, aliases in numeric_candidates.items():
    col = find_column(*aliases)
    if not col:
        continue
    before = clean[col].copy()
    text = clean[col].astype("string").str.strip()
    # Strip common currency symbols and separators for price fields.
    if output_name == "unit_price":
        text = text.str.replace(r"(?i)rs\.?|₹|inr|,", "", regex=True).str.strip()
    if output_name == "discount":
        text = text.str.replace("%", "", regex=False).str.strip()
    nums = pd.to_numeric(text.replace("", pd.NA), errors="coerce")
    nonblank = text.ne("")
    parse_failures = int((nonblank & nums.isna()).sum())
    if output_name == "discount":
        # Values greater than 1 are treated as percentages; decimals stay as-is.
        nums = nums.where(nums <= 1, nums / 100)
    clean[col] = nums
    n = changed_count(before, clean[col].map(lambda x: "" if pd.isna(x) else str(x)))
    record(col, "Number stored as text or mixed number formatting",
           "Convert parseable values to numeric; strip currency/commas for price and convert percent discounts to fractions.",
           n, "Numeric columns enable reliable calculations. Unparseable values remain missing.")
    if parse_failures:
        record(col, "Nonblank values that could not be parsed as numbers",
               "Leave unparseable values missing and record their count; do not guess replacements.",
               parse_failures, "Inventing numeric values would distort analysis.")

# 8) Save outputs and validate structural conditions.
clean_path = BASE / "retail_orders_clean.csv"
log_path = BASE / "cleaning_log.csv"
profile_path = BASE / "data_profile.csv"
validation_path = BASE / "validation_report.csv"

clean.to_csv(clean_path, index=False)
pd.DataFrame(log, columns=[
    "Column", "Problem", "Rule applied", "Rows affected", "Reason"
]).to_csv(log_path, index=False)
profile.to_csv(profile_path, index=False)
profile_summary.to_csv(BASE / "data_profile_summary.csv", index=False)

checks = [
    ("No exact duplicate rows", int(clean.duplicated().sum()) == 0,
     int(clean.duplicated().sum())),
    ("Clean row count is not greater than raw row count", len(clean) <= len(raw),
     f"{len(clean)} clean rows; {len(raw)} raw rows"),
]
# Validate standard numeric fields when they exist.
for label, aliases, condition in [
    ("Quantity is positive", ("quantity", "qty", "units"), lambda s: s.dropna().ge(1).all()),
    ("Unit price is nonnegative", ("unit_price", "price", "unit_cost"), lambda s: s.dropna().ge(0).all()),
    ("Discount is between 0 and 1", ("discount", "discount_percent"), lambda s: s.dropna().between(0, 1).all()),
    ("Rating is between 1 and 5", ("rating", "review_rating"), lambda s: s.dropna().between(1, 5).all()),
]:
    col = find_column(*aliases)
    if col and pd.api.types.is_numeric_dtype(clean[col]):
        checks.append((label, bool(condition(clean[col])), col))
validation = pd.DataFrame(checks, columns=["Validation check", "Passed", "Result"])
validation.to_csv(validation_path, index=False)

print(f"Raw rows: {len(raw)}")
print(f"Clean rows: {len(clean)}")
print(f"Exact duplicate rows removed: {before_rows - len(clean)}")
print(f"Cleaning log entries: {len(log)}")
print(f"All structural validation checks passed: {bool(validation['Passed'].all())}")
print("Review data_profile.csv, cleaning_log.csv, and validation_report.csv before submission.")
