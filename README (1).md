# Data Cleaning & Structural Validation

## Internship Activity 1 – VirtualWorks Data Analytics

### Project objective
Clean and validate the supplied VirtualWorks practice dataset, `retail_orders_raw.csv`, while keeping the original raw data unchanged. The dataset is a synthetic practice dataset supplied for the internship activity.

### Dataset
- **Source:** VirtualWorks internship Task 1 project files
- **Input file:** `retail_orders_raw.csv`
- **Original records:** 1,251 orders
- **Data type:** Synthetic online retail orders

### Project files
| File | Description |
|---|---|
| `retail_orders_raw.csv` | Original dataset, kept unchanged for comparison. |
| `data_cleaning.ipynb` | Python notebook for profiling, cleaning, and validation. |
| `cleaned_retail_orders.csv` | Cleaned dataset. |
| `cleaning_log.csv` | Log of identified issues, applied rules, affected row counts, and reasons. |
| `README.md` | Project overview and instructions. |

### Work performed
1. Profile the raw data, including row count, column types, missing values, and duplicate records.
2. Remove exact duplicate rows while retaining the first occurrence.
3. Standardize date and text formats, including city spelling variants.
4. Convert numeric fields such as quantity, unit price, discount, and rating into consistent numeric formats.
5. Handle invalid or missing values using documented rules.
6. Validate the cleaned data for duplicate records, unique order IDs, expected columns, and valid quantity values.
7. Record cleaning decisions and row counts in `cleaning_log.csv`.

### Results
- Raw dataset: **1,251 rows**
- Cleaned dataset: **1,196 rows**
- Exact duplicate rows remaining in cleaned data: **0**
- Duplicate order IDs remaining in cleaned data: **0**

Refer to `cleaning_log.csv` for individual cleaning rules and row-count details.

### How to run the notebook
1. Download or clone this repository.
2. Keep `data_cleaning.ipynb` and `retail_orders_raw.csv` in the same working folder.
3. Open `data_cleaning.ipynb` in Jupyter Notebook or Google Colab.
4. In Google Colab, upload `retail_orders_raw.csv` to the session or update the notebook's file path.
5. Run the notebook cells from top to bottom.

The notebook requires Python and the pandas library. Install pandas if needed:

```bash
pip install pandas
```

### Data integrity note
The original `retail_orders_raw.csv` is preserved unchanged. The cleaned file is a separate output so the raw and cleaned data can be compared.

### Disclaimer
This is a synthetic practice dataset supplied for the internship activity. It does not describe real customers or a real company.
