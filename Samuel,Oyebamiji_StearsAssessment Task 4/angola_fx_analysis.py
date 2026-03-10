"""
Angola FX Rate Data Cleaning and Analysis
==========================================
Assessment Task 4 - Junior Data Analyst
Author: Samuel Olatomiwa Oyebamiji
Description:
    This script performs data cleaning, missing value analysis,
    and visualisation on Angola's historical FX rate data.

Requirements:
    pip install pandas matplotlib openpyxl
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import os

# ============================================================
# STEP 1: LOAD THE DATASET
# ============================================================
# Update this path to point to your downloaded CSV file.
# Example: "angola_fx_data.csv" if it's in the same folder.
DATA_FILE = "Angola FX rates.csv"

print("=" * 60)
print("ANGOLA FX RATE DATA CLEANING & ANALYSIS")
print("=" * 60)

# Load the CSV file into a DataFrame
df = pd.read_csv(DATA_FILE)

print(f"\n[1] Dataset loaded successfully.")
print(f"    Shape: {df.shape[0]} rows × {df.shape[1]} columns")
print(f"\n    Columns: {list(df.columns)}")
print(f"\n    First 5 rows:")
print(df.head())


# ============================================================
# STEP 2: PARSE AND STANDARDISE THE DATE COLUMN
# ============================================================
# Identify the date column (adjust the name if it differs in your file)
date_col = df.columns[0]  # Assumes the first column is the date column

df[date_col] = pd.to_datetime(df[date_col], dayfirst=False, errors="coerce")
df = df.sort_values(date_col).reset_index(drop=True)

print(f"\n[2] Date column '{date_col}' parsed successfully.")
print(f"    Date range in dataset: {df[date_col].min().date()} → {df[date_col].max().date()}")


# ============================================================
# STEP 3: IDENTIFY THE CURRENCY COLUMNS
# ============================================================
# All columns except the date column are treated as currency columns
currency_cols = [col for col in df.columns if col != date_col]

print(f"\n[3] Currency columns identified: {currency_cols}")


# ============================================================
# STEP 4: IDENTIFY MISSING VALUES FOR EACH CURRENCY
# ============================================================
print("\n[4] Missing value summary per currency (full dataset):")
missing_summary = df[currency_cols].isnull().sum().reset_index()
missing_summary.columns = ["Currency", "Missing_Count"]
missing_summary["Missing_%"] = (
    (missing_summary["Missing_Count"] / len(df)) * 100
).round(2)
print(missing_summary.to_string(index=False))


# ============================================================
# STEP 5: FILTER TO ASSESSMENT DATE RANGE
#         Jan 6, 2004 → Nov 30, 2023
# ============================================================
start_date = pd.Timestamp("2004-01-06")
end_date   = pd.Timestamp("2023-11-30")

df_range = df[(df[date_col] >= start_date) & (df[date_col] <= end_date)].copy()

print(f"\n[5] Filtered to assessment date range: {start_date.date()} → {end_date.date()}")
print(f"    Rows in range: {len(df_range)}")


# ============================================================
# STEP 6: FIND DATES WHERE DATA IS MISSING FOR ANY CURRENCY
# ============================================================
missing_mask = df_range[currency_cols].isnull().any(axis=1)
dates_with_missing = df_range[missing_mask][[date_col] + currency_cols]

print(f"\n[6] Dates with missing data for ANY currency: {len(dates_with_missing)} date(s)")
if not dates_with_missing.empty:
    print(dates_with_missing.to_string(index=False))
else:
    print("    No missing dates found in the specified range.")


# ============================================================
# STEP 7: REMOVE WEEKEND DATES (Saturday=5, Sunday=6)
# ============================================================
df_range["day_of_week"] = df_range[date_col].dt.dayofweek
df_weekdays = df_range[df_range["day_of_week"] < 5].drop(columns=["day_of_week"]).copy()

removed_weekends = len(df_range) - len(df_weekdays)

print(f"\n[7] Weekend removal:")
print(f"    Rows before removal: {len(df_range)}")
print(f"    Weekend rows removed: {removed_weekends}")
print(f"    Rows after removal (weekdays only): {len(df_weekdays)}")


# ============================================================
# STEP 8: CREATE PIVOT TABLE — MISSING DATA SUMMARY
# ============================================================
# Build a pivot-style summary: for each currency, count missing
# values per year within the filtered, weekday-only dataset.

df_weekdays["Year"] = df_weekdays[date_col].dt.year

pivot_data = {}
for col in currency_cols:
    yearly_missing = (
        df_weekdays[df_weekdays[col].isnull()]
        .groupby("Year")
        .size()
    )
    pivot_data[col] = yearly_missing

pivot_table = pd.DataFrame(pivot_data).fillna(0).astype(int)
pivot_table.index.name = "Year"
pivot_table.loc["TOTAL"] = pivot_table.sum()

print("\n[8] Pivot Table — Missing Data Points by Currency and Year:")
print(pivot_table.to_string())


# ============================================================
# STEP 9: EXPORT CLEANED DATASET (weekdays only, full columns)
# ============================================================
output_csv = "angola_fx_cleaned.csv"
df_weekdays.drop(columns=["Year"], errors="ignore").to_csv(output_csv, index=False)

print(f"\n[9] Cleaned dataset exported to: '{output_csv}'")
print(f"    Shape: {df_weekdays.shape[0]} rows × {len(currency_cols)+1} columns")


# ============================================================
# STEP 10: PLOT USD → ANGOLAN KWANZA (AOA/Kz) EXCHANGE RATE
# ============================================================
# Identify the USD-Kz column — common names: 'USD', 'USD/AOA', 'Kz', etc.
# Adjust the variable below to match your actual column name.
usd_col = next(
    (c for c in currency_cols if "USD" in c.upper() or "KZ" in c.upper() or "AOA" in c.upper()),
    currency_cols[0]  # fallback: use first currency column if none matched
)

print(f"\n[10] Plotting USD–Kz exchange rate using column: '{usd_col}'")

plot_df = df_weekdays[[date_col, usd_col]].dropna()

fig, ax = plt.subplots(figsize=(14, 6))

ax.plot(
    plot_df[date_col],
    plot_df[usd_col],
    color="#1f77b4",
    linewidth=1.2,
    label="USD / Angolan Kwanza (AOA)"
)

# Shade the area under the curve for visual clarity
ax.fill_between(
    plot_df[date_col],
    plot_df[usd_col],
    alpha=0.08,
    color="#1f77b4"
)

# Format x-axis with yearly ticks
ax.xaxis.set_major_locator(mdates.YearLocator(2))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
plt.xticks(rotation=45, ha="right")

ax.set_title(
    "USD to Angolan Kwanza (AOA) Exchange Rate\n(Jan 2004 – Nov 2023)",
    fontsize=14,
    fontweight="bold",
    pad=15
)
ax.set_xlabel("Year", fontsize=11)
ax.set_ylabel("AOA per 1 USD (Kwanza)", fontsize=11)
ax.legend(fontsize=10)
ax.grid(axis="y", linestyle="--", alpha=0.5)
ax.spines[["top", "right"]].set_visible(False)

plt.tight_layout()

plot_file = "angola_usd_kz_exchange_rate.png"
plt.savefig(plot_file, dpi=150, bbox_inches="tight")
plt.show()

print(f"    Plot saved to: '{plot_file}'")


# ============================================================
# DONE
# ============================================================
print("\n" + "=" * 60)
print("ANALYSIS COMPLETE")
print("=" * 60)
print(f"  Cleaned CSV : {output_csv}")
print(f"  Plot image  : {plot_file}")
print("=" * 60)
