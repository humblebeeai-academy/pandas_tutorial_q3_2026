"""Build the Session 1 notebooks from a single source of truth.

Run:  python build_notebooks.py
Output:
  notebooks/lesson001_session1/session1_participant.ipynb   (exercises left blank)
  notebooks/lesson001_session1/session1_instructor.ipynb    (exercises filled in)

Each section is a list of cells. Exercise cells carry a `solution`; the
participant build replaces the solution body with a "# Write your solution
here" stub while the instructor build keeps it.
"""

from nb_helpers import STUB, build_pair, code, exercise, md


# ---------------------------------------------------------------------------
# Notebook content
# ---------------------------------------------------------------------------

CELLS = [
    # 1. Session Objectives -------------------------------------------------
    md("""
# Session 1 — Practical Pandas: Exploration & Cleaning

**Format:** guided lab. For each topic: *I demonstrate → you code a similar
problem → we review together.* Expect to be coding most of the hour.

## By the end of this session you can
- Inspect an unfamiliar dataset
- Select and filter relevant rows
- Spot data-quality problems
- Handle missing values and duplicates
- Clean inconsistent text values
- Fix wrong data types
- Create useful derived columns
- Produce a simple grouped summary
"""),

    # 2. Dataset Description -------------------------------------------------
    md("""
## Dataset

A **deliberately messy** sales export, `data/messy_sales.csv` (~420 rows).

| column | meaning |
|---|---|
| `order_id` | should uniquely identify an order (but doesn't, quite) |
| `order_date` | date the order was placed (stored as text) |
| `customer_name` | who placed it |
| `city` | store city |
| `category` | product category |
| `product` | product name |
| `quantity` | units ordered |
| `unit_price` | price per unit (some have `$` / commas) |
| `discount` | fraction off, e.g. `0.15` (sometimes missing) |
| `status` | Completed / Cancelled / Pending (inconsistent spelling) |

**Before writing code, discuss:**
1. What does one row represent?
2. Which column *should* uniquely identify an order?
3. Which columns are numerical?
4. What kinds of problems might a raw export like this contain?
"""),

    # 3. Importing ----------------------------------------------------------
    md("## 3. Importing the dataset"),
    code("""
import pandas as pd

df = pd.read_csv("../../data/messy_sales.csv")
df.head()
"""),

    # 4. Initial inspection -------------------------------------------------
    md("""
## 4. Initial inspection

The first thing to do with *any* new dataset: look at its shape, columns,
types, and where the gaps are.
"""),
    code("""
df.shape
"""),
    code("""
df.columns
"""),
    code("""
df.info()
"""),
    code("""
df.describe(include="all")
"""),
    md("**Where are the missing values?**"),
    code("""
df.isna().sum()
"""),
    md("**How unique are the key columns, and what values appear?**"),
    code("""
df["order_id"].nunique()
"""),
    code("""
df["status"].value_counts(dropna=False)
"""),
    code("""
df["city"].value_counts(dropna=False)
"""),
    md("""
> **Instructor question:** How many rows and columns does the dataset contain,
> and which columns have missing values?
"""),
    code("""
print("Shape:", df.shape)

missing_values = df.isna().sum()
missing_values[missing_values > 0]
"""),

    # 5. Exercise 1 ---------------------------------------------------------
    md("""
## Exercise 1 — Understanding the dataset

Using `df`, answer:

1. Which columns contain missing values?
2. How many **unique customers** are present?
3. What are the **unique values** in the `status` column?
4. Which **five cities** appear most frequently?
"""),
    exercise(
        STUB,
        """
# 1. Columns with missing values
missing = df.isna().sum()
print(missing[missing > 0])

# 2. Unique customers
print("Unique customers:", df["customer_name"].nunique())

# 3. Unique status values
print("Status values:", df["status"].unique())

# 4. Top five cities
df["city"].value_counts().head()
""",
    ),

    # 6. Selecting and filtering -------------------------------------------
    md("""
## 6. Selecting and filtering

> **Q:** Find all completed electronics orders where quantity is greater than 2.
"""),
    code("""
completed_electronics = df[
    (df["status"] == "Completed")
    & (df["category"] == "Electronics")
    & (df["quantity"] > 2)
]

completed_electronics.head()
"""),
    md("Select only the columns we care about:"),
    code("""
completed_electronics[["order_id", "product", "quantity", "unit_price"]]
"""),
    md("Sort by price, most expensive first:"),
    code("""
completed_electronics.sort_values("unit_price", ascending=False).head()
"""),

    # 7. Exercise 2 ---------------------------------------------------------
    md("""
## Exercise 2 — Filtering orders

1. Find **cancelled orders from Seoul**.
2. Find orders where `quantity` is greater than 5.
3. Find orders with a `unit_price` between 50 and 200.
4. Show the **ten most expensive** orders.
5. Select only `order_id`, `product`, `quantity`, `unit_price`.

> Heads-up: some results may look incomplete — hold that thought, it motivates
> the next section.
"""),
    exercise(
        "# 1. Cancelled orders from Seoul\n" + STUB,
        """
# 1. Cancelled orders from Seoul
cancelled_seoul = df[
    (df["status"] == "Cancelled")
    & (df["city"] == "Seoul")
]
cancelled_seoul.head()
""",
    ),
    md("""
> **Transition:** We searched for `"Seoul"` and `"Cancelled"`, but the data
> also contains `seoul`, `SEOUL`, `" Seoul "`, `Canceled`, `completed`… Our
> filters silently miss those rows. **Before analysis, we clean.**
"""),

    # 8. Cleaning text columns ---------------------------------------------
    md("## 8. Cleaning text columns"),
    code("""
df["city"].value_counts(dropna=False)
"""),
    md("Strip whitespace and normalise capitalisation:"),
    code("""
df["city"] = df["city"].str.strip().str.title()
df["city"].value_counts(dropna=False)
"""),
    md("Same idea for `category` and `status`:"),
    code("""
df["category"] = df["category"].str.strip().str.title()
df["status"] = df["status"].str.strip().str.lower()
"""),
    md("Casing alone isn't enough for status — map equivalent spellings:"),
    code("""
status_mapping = {
    "complete": "completed",
    "completed": "completed",
    "cancelled": "cancelled",
    "canceled": "cancelled",
    "pending": "pending",
}

df["status"] = df["status"].replace(status_mapping)
df["status"].value_counts(dropna=False)
"""),

    # 9. Exercise 3 ---------------------------------------------------------
    md("""
## Exercise 3 — Standardizing values

1. Remove extra spaces from `customer_name` and convert to **title case**.
2. Check that `city` values are now consistent.
3. Re-run the **cancelled orders from Seoul** filter — how many rows now?
"""),
    exercise(
        "# 1. Clean customer_name\ndf[\"customer_name\"] =\n\n" + STUB,
        """
# 1. Clean customer_name
df["customer_name"] = df["customer_name"].str.strip().str.title()

# 2. City consistency
print(df["city"].value_counts(dropna=False))

# 3. Cancelled Seoul orders — now catches every spelling
cancelled_seoul = df[
    (df["status"] == "cancelled")
    & (df["city"] == "Seoul")
]
print("Cancelled Seoul orders:", len(cancelled_seoul))
""",
    ),

    # 10. Missing values ----------------------------------------------------
    md("""
## 10. Missing values

Missing does not always mean the same thing — decide per column.
"""),
    code("""
df.isna().sum()
"""),
    md("A missing **discount** most likely means *no discount* → fill with 0:"),
    code("""
df["discount"] = df["discount"].fillna(0)
"""),
    md("For **city** and **customer_name**, use an explicit placeholder:"),
    code("""
df["city"] = df["city"].fillna("Unknown")
df["customer_name"] = df["customer_name"].fillna("Unknown Customer")
"""),

    # 11. Duplicates --------------------------------------------------------
    md("## 11. Duplicate records"),
    code("""
df.duplicated().sum()          # exact full-row duplicates
"""),
    code("""
df["order_id"].duplicated().sum()   # duplicate IDs (may be legitimate-looking)
"""),
    md("Inspect the duplicated IDs before deleting anything:"),
    code("""
df[df["order_id"].duplicated(keep=False)].sort_values("order_id").head(10)
"""),
    md("""
Remove **exact** duplicates safely. Duplicate *IDs* with differing details need
investigation, so we leave those for now.
"""),
    code("""
df = df.drop_duplicates()
df.duplicated().sum()
"""),

    # 12. Exercise 4 --------------------------------------------------------
    md("""
## Exercise 4 — Cleaning missing & duplicate data

1. Count missing values in each column (after the fills above).
2. Count exact duplicate rows.
3. Remove exact duplicates and confirm none remain.
"""),
    exercise(
        STUB,
        """
# 1. Remaining missing values
print(df.isna().sum())

# 2. Exact duplicates
duplicate_count = df.duplicated().sum()
print("Exact duplicates:", duplicate_count)

# 3. Remove and confirm
df = df.drop_duplicates()
print("After drop:", df.duplicated().sum())
""",
    ),

    # 13. Fixing data types -------------------------------------------------
    md("## 13. Fixing data types"),
    code("""
df.dtypes
"""),
    md("""
**Dates** are text, in three different formats (`2024-06-14`, `2024/10/21`,
`08/13/2024`). By default pandas guesses **one** format for the whole column,
so every row in the other formats would silently become `NaT`.
`format="mixed"` parses each value on its own, and `errors="coerce"` turns
the genuinely invalid ones into `NaT` instead of raising an error:
"""),
    code("""
df["order_date"] = pd.to_datetime(df["order_date"], format="mixed", errors="coerce")
df["order_date"].head()
"""),
    md("**unit_price** has `$` and commas — strip them, then convert:"),
    code("""
df["unit_price"] = (
    df["unit_price"]
    .astype(str)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .str.strip()
)

df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
df["unit_price"].describe()
"""),
    md("**Invalid quantities** — zero or negative:"),
    code("""
df[df["quantity"] <= 0]
"""),

    # 14. Exercise 5 --------------------------------------------------------
    md("""
## Exercise 5 — Invalid values

1. Convert `quantity` to numeric.
2. Identify rows where quantity is **zero or negative**.
3. Count how many dates failed to parse (became `NaT`).
4. Count rows with a **missing price** after conversion.

> You don't have to delete these rows — the goal is to *find and investigate*.
"""),
    exercise(
        STUB,
        """
# 1. quantity to numeric
df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")

# 2. Invalid quantities
invalid_quantity = df[(df["quantity"].isna()) | (df["quantity"] <= 0)]
print("Invalid quantity rows:", len(invalid_quantity))

# 3. Unparseable dates
print("Bad dates:", df["order_date"].isna().sum())

# 4. Missing prices after conversion
print("Missing prices:", df["unit_price"].isna().sum())
""",
    ),

    # 15. Creating new columns ---------------------------------------------
    md("## 15. Creating new columns"),
    code("""
df["gross_total"] = df["quantity"] * df["unit_price"]
df["net_total"] = df["gross_total"] * (1 - df["discount"])

df["order_month"] = df["order_date"].dt.month
df["order_day_name"] = df["order_date"].dt.day_name()

df[["quantity", "unit_price", "discount", "gross_total", "net_total"]].head()
"""),

    # 16. Grouping ----------------------------------------------------------
    md("""
## 16. Grouping and aggregation

> **Q:** What is total revenue by category?
"""),
    code("""
category_revenue = (
    df.groupby("category")["net_total"]
    .sum()
    .sort_values(ascending=False)
)
category_revenue
"""),
    md("""
### Your turn

1. Which **city** generated the highest revenue?
2. What is the **average order value** by category?
3. Which **five products** generated the most revenue?
4. How many **completed vs cancelled** orders are there?
"""),
    exercise(
        STUB,
        """
# 1. Revenue by city
city_revenue = (
    df.groupby("city")["net_total"].sum().sort_values(ascending=False)
)
print(city_revenue.head())

# 2. Average order value by category
print(df.groupby("category")["net_total"].mean())

# 3. Top five products by revenue
print(
    df.groupby("product")["net_total"].sum().sort_values(ascending=False).head()
)

# 4. Completed vs cancelled counts
print(df["status"].value_counts())
""",
    ),

    # 17. Final challenge ---------------------------------------------------
    md("""
## 17. Final challenge

> Find the **five highest-value completed orders from Seoul** after cleaning.

Combine everything: filter → select columns → sort → `head()`.
"""),
    exercise(
        STUB,
        """
top_seoul_orders = (
    df[(df["city"] == "Seoul") & (df["status"] == "completed")]
    .sort_values("net_total", ascending=False)
    .head(5)
)

top_seoul_orders[["order_id", "customer_name", "product", "net_total"]]
""",
    ),

    # 18. Summary -----------------------------------------------------------
    md("""
## 18. Summary

Today you took a raw, messy export all the way to an analysis-ready table:

- **Inspected** shape, types, missingness, uniqueness
- **Filtered & selected** the rows/columns that matter
- **Cleaned text** — whitespace, casing, and equivalent-value mapping
- **Handled missing values** with column-appropriate strategies
- **Removed exact duplicates** (and flagged ambiguous duplicate IDs)
- **Fixed data types** — dates and currency-formatted prices
- **Created features** — `net_total`, month, day name
- **Aggregated** with `groupby` to answer business questions

**Takeaway:** filtering and aggregation are only as trustworthy as the cleaning
that precedes them. Clean first, then analyse.
"""),
]


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    build_pair(CELLS, "session1")
