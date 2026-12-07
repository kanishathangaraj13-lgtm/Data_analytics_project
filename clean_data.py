import pandas as pd

# 1. Load the raw dataset
df = pd.read_csv("raw_employee_data.csv")
print("Original dataset:")
print(df)
print("\nMissing values before cleaning:")
print(df.isnull().sum())

# 2. Remove duplicate rows
df = df.drop_duplicates()

# 3. Clean text fields
df["Name"] = df["Name"].astype(str).str.strip().str.title()
df["Email"] = df["Email"].astype("string").str.strip().str.lower()
df["Department"] = df["Department"].astype(str).str.strip().str.title()

# 4. Convert invalid values to missing values
df["Age"] = pd.to_numeric(df["Age"], errors="coerce")
df["Salary"] = pd.to_numeric(df["Salary"], errors="coerce")

# 5. Standardize dates
df["Join_Date"] = pd.to_datetime(df["Join_Date"], errors="coerce", dayfirst=True)
df["Join_Date"] = df["Join_Date"].dt.strftime("%Y-%m-%d")

# 6. Handle missing values
df["Age"] = df["Age"].fillna(df["Age"].median())
df["Salary"] = df["Salary"].fillna(df["Salary"].median())
df["Email"] = df["Email"].fillna("not_provided@example.com")

# 7. Structural validation
required_columns = [
    "Record_ID", "Name", "Email", "Age",
    "Join_Date", "Department", "Salary"
]
assert list(df.columns) == required_columns, "Column structure is incorrect!"
assert df["Record_ID"].is_unique, "Record_ID values must be unique!"
assert df["Age"].between(18, 60).all(), "Age must be between 18 and 60!"
assert (df["Salary"] > 0).all(), "Salary must be positive!"

# 8. Save cleaned dataset
df.to_csv("cleaned_employee_data.csv", index=False)

print("\nCleaned dataset:")
print(df)
print("\nValidation successful. Cleaned file saved as cleaned_employee_data.csv")
