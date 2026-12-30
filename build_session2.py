"""Build the Session 2 notebooks from a single source of truth.

Run:  python build_session2.py
Output:
  notebooks/lesson002_duplicates_types_columns/session2_participant.ipynb   (exercises left blank)
  notebooks/lesson002_duplicates_types_columns/session2_instructor.ipynb    (exercises filled in)

Requires data/cleaned_orders.csv — produce it with `python make_cleaned_dataset.py`.
"""

from nb_helpers import STUB, build_pair, code, exercise, md

CELLS = [
    # 1. Session Objectives --------------------------------------------------
    md("""
# Session 2 — Selection and Group-Level Analysis

**Format:** guided lab, same as last time. *I demonstrate → you code a similar
problem → we review together.*

## The whole session in one sentence

> **`loc` and `iloc` help us choose data. `groupby` helps us summarise groups.
> `transform` brings group-level information back to every original row.**

## By the end of this session you can
- Select rows and columns with `.loc[]`
- Select data by position with `.iloc[]`
- Explain the difference between labels and positions
- Group records by one or several columns
- Apply several aggregations at once with `.agg()`
- Explain why `groupby().agg()` reduces the number of rows
- Use `groupby().transform()` without reducing the dataset
- Compare an individual row against its own group
- Combine filtering, grouping, sorting and transformation
"""),

    # 2. Loading the cleaned dataset ----------------------------------------
    md("""
## 2. Loading the cleaned dataset

We continue with the orders data — but the *cleaned* version this time, so we
can go straight to analysis. Same meaning of a row: **one order**.

| column | meaning |
|---|---|
| `order_id` | identifies the order |
| `order_date` | date the order was placed |
| `customer_name` | who placed it |
| `city` | store city |
| `category` | product category |
| `product` | product name |
| `quantity` | units ordered |
| `unit_price` | price per unit |
| `discount` | fraction off, e.g. `0.15` |
| `status` | completed / cancelled / pending |
| `gross_total` | `quantity * unit_price` |
| `net_total` | `gross_total * (1 - discount)` |
"""),
    code("""
import pandas as pd

df = pd.read_csv("../../data/cleaned_orders.csv")

df["order_date"] = pd.to_datetime(df["order_date"])

df.head()
"""),

    # 3. Quick review --------------------------------------------------------
    md("""
## 3. Quick review

Last time: **Load → Inspect → Clean → Filter → Create columns**.

Two warm-up questions before we start.
"""),
    code("""
# How many rows and columns are there?
df.shape
"""),
    code("""
# Which columns are available?
df.columns
"""),
    md("""
> **Today's objective:** last time we cleaned individual rows. Today we select
> data more precisely, and analyse rows as **groups**.
"""),

    # 4. Selecting data with loc --------------------------------------------
    md("""
## 4. Selecting data with `.loc[]`

`.loc[]` selects using **index labels, column names, and boolean conditions**.

```python
df.loc[rows, columns]
```

Read it as: *which rows do I want, and which columns do I want?*
"""),
    md("### Example 1 — rows by condition, columns by name"),
    code("""
completed_orders = df.loc[
    df["status"] == "completed",
    ["order_id", "customer_name", "city", "net_total"]
]

completed_orders.head()
"""),
    md("""
The two parts of the call:

```python
df.loc[
    row_condition,      # which rows
    selected_columns    # which columns
]
```
"""),
    md("### Example 2 — updating values safely"),
    code("""
# How many orders have no recorded city?
(df["city"] == "Unknown").sum()
"""),
    code("""
df.loc[
    df["city"] == "Unknown",
    "city"
] = "Not Provided"

df["city"].value_counts()
"""),
    md("""
**Why `.loc[]` and not this?**

```python
# Avoid this — chained assignment
df[df["city"] == "Unknown"]["city"] = "Not Provided"
```

`df[...]` may hand back a **copy** rather than a view of the original data, so
the assignment can silently update the copy and leave `df` unchanged. `.loc[]`
addresses the rows and the column in a *single* operation, so pandas always
knows you mean the original DataFrame.
"""),
    md("### Example 3 — multiple conditions"),
    code("""
large_seoul_orders = df.loc[
    (df["city"] == "Seoul")
    & (df["net_total"] >= 200),
    [
        "order_id",
        "customer_name",
        "product",
        "net_total"
    ]
]

large_seoul_orders.head()
"""),
    md("""
Note the **round brackets around each condition** and `&` for *and*, `|` for
*or*. Python's `and` / `or` do not work on whole columns.
"""),

    # 5. Your turn: loc ------------------------------------------------------
    md("""
## 5. Your turn — `.loc[]`

### Exercise 1
Select **cancelled** orders and display only `order_id`, `city`, `product` and
`status`.
"""),
    exercise(
        """
cancelled_orders = df.loc[
    # Row condition
    ,
    # Columns
]

cancelled_orders.head()
""",
        """
cancelled_orders = df.loc[
    df["status"] == "cancelled",
    ["order_id", "city", "product", "status"]
]

cancelled_orders.head()
""",
    ),
    md("""
### Exercise 2
Orders with no recorded customer are stored as `"Unknown Customer"`. Use `.loc[]`
to rename them to `"Guest Customer"`, then check the result.
"""),
    exercise(
        """
df.loc[
    # Condition
    ,
    # Column
] = # New value

(df["customer_name"] == "Guest Customer").sum()
""",
        """
df.loc[
    df["customer_name"] == "Unknown Customer",
    "customer_name"
] = "Guest Customer"

(df["customer_name"] == "Guest Customer").sum()
""",
    ),
    md("""
### Exercise 3
Select **completed electronics orders with a quantity of at least 2**. Show only
the order ID, product, quantity and net total.
"""),
    exercise(
        """
electronics_orders = df.loc[
    # Conditions
    ,
    # Columns
]

electronics_orders.head()
""",
        """
electronics_orders = df.loc[
    (df["status"] == "completed")
    & (df["category"] == "Electronics")
    & (df["quantity"] >= 2),
    ["order_id", "product", "quantity", "net_total"]
]

electronics_orders.head()
""",
    ),

    # 6. Selecting data with iloc -------------------------------------------
    md("""
## 6. Selecting data with `.iloc[]`

`.iloc[]` selects by **integer position** — ignoring labels entirely.

```python
df.iloc[rows, columns]
```

| method | selects using |
|---|---|
| `.loc[]` | labels, column names, conditions |
| `.iloc[]` | integer positions |

`.iloc[]` is for *looking at* data — the first few rows, a slice in the middle.
`.loc[]` is for *asking questions of* data.
"""),
    md("### Example 1 — first five rows, first four columns"),
    code("""
df.iloc[:5, :4]
"""),
    md("""
Python slicing rules apply:

- `:5` → positions `0, 1, 2, 3, 4`
- `:4` → columns `0, 1, 2, 3`
- the end position is **excluded**
"""),
    md("### Example 2 — specific rows and columns"),
    code("""
df.iloc[
    [0, 3, 7],
    [0, 2, 5]
]
"""),
    md("### Example 3 — last rows"),
    code("""
df.iloc[-5:]
"""),

    # 7. Your turn: iloc -----------------------------------------------------
    md("""
## 7. Your turn — `.iloc[]`

1. First **ten** rows and first **five** columns
2. Last **three** rows
3. Rows at positions **2, 5 and 8**
4. All rows, but only columns at positions **0, 3 and 6**
5. Rows **10–19** and columns **2–5**
"""),
    exercise(
        "# 1. First ten rows and first five columns\n" + STUB,
        """
# 1. First ten rows and first five columns
df.iloc[:10, :5]
""",
    ),
    exercise(
        "# 2. Last three rows\n" + STUB,
        """
# 2. Last three rows
df.iloc[-3:]
""",
    ),
    exercise(
        "# 3. Rows at positions 2, 5 and 8\n" + STUB,
        """
# 3. Rows at positions 2, 5 and 8
df.iloc[[2, 5, 8]]
""",
    ),
    exercise(
        "# 4. All rows, columns at positions 0, 3 and 6\n" + STUB,
        """
# 4. All rows, columns at positions 0, 3 and 6
df.iloc[:, [0, 3, 6]]
""",
    ),
    exercise(
        "# 5. Rows 10-19 and columns 2-5\n" + STUB,
        """
# 5. Rows 10-19 and columns 2-5
df.iloc[10:20, 2:6]
""",
    ),
    md("""
### Quick check — discuss

> Which would you use to select **completed orders**?

`.loc[]` — the selection is a *condition* on named columns.

> Which would you use to inspect the **first five rows and first three columns**?

`.iloc[]` — the selection is by *position*.
"""),

    # 8. Introduction to groupby --------------------------------------------
    md("""
## 8. Introduction to `groupby()`

Three steps, always:

```text
Split  →  Apply  →  Combine
```

1. **Split** the rows into groups
2. **Apply** a calculation to each group
3. **Combine** the results into one table
"""),
    md("### Example 1 — revenue by city"),
    code("""
city_revenue = (
    df.groupby("city")["net_total"]
    .sum()
    .sort_values(ascending=False)
)

city_revenue
"""),
    md("""
Notice what changed:

- original `df` → **one row per order**
- `city_revenue` → **one row per city**

The number of rows shrank to the number of groups. Remember this — it is the
whole difference with `transform()` later.
"""),
    md("### Example 2 — counting orders by status"),
    code("""
orders_by_status = (
    df.groupby("status")
    .size()
    .sort_values(ascending=False)
)

orders_by_status
"""),
    md("The shortcut for a single column:"),
    code("""
df["status"].value_counts()
"""),
    md("""
`value_counts()` is convenient for one column. `groupby()` is the one that keeps
working once you need **several grouping columns** or **several calculations**.
"""),

    # 9. Your turn: basic grouping ------------------------------------------
    md("""
## 9. Your turn — basic grouping

### Exercise 1
Total revenue by **category**, sorted highest to lowest.
"""),
    exercise(
        """
category_revenue = (
    df.groupby(  )[  ]
    .sum()
    .sort_values(ascending=False)
)

category_revenue
""",
        """
category_revenue = (
    df.groupby("category")["net_total"]
    .sum()
    .sort_values(ascending=False)
)

category_revenue
""",
    ),
    md("""
### Exercise 2
How many orders were placed in each **city**?
"""),
    exercise(
        STUB,
        """
orders_by_city = (
    df.groupby("city")
    .size()
    .sort_values(ascending=False)
)

orders_by_city
""",
    ),

    # 10. Grouping by multiple columns --------------------------------------
    md("""
## 10. Grouping by multiple columns

Pass a **list** of columns. Each result row is then one unique *combination*.
"""),
    code("""
city_category_revenue = (
    df.groupby(
        ["city", "category"],
        as_index=False
    )["net_total"]
    .sum()
)

city_category_revenue.head()
"""),
    md("""
`as_index=False` keeps the grouping columns as ordinary columns instead of
folding them into the index — usually easier to work with afterwards.
"""),
    md("""
### Your turn
Count the number of orders for each **status within each city**.
"""),
    exercise(
        STUB,
        """
city_status_counts = (
    df.groupby(
        ["city", "status"],
        as_index=False
    )
    .size()
)

city_status_counts.head()
""",
    ),

    # 11. Multiple aggregations with agg ------------------------------------
    md("""
## 11. Multiple aggregations with `.agg()`

One pass, several statistics, each with a name you choose:

```python
new_column_name=("source_column", "aggregation")
```
"""),
    code("""
category_summary = (
    df.groupby("category")
    .agg(
        order_count=("order_id", "count"),
        total_revenue=("net_total", "sum"),
        average_order_value=("net_total", "mean"),
        largest_order=("net_total", "max")
    )
    .reset_index()
)

category_summary
"""),
    md("""
This is called **named aggregation**. It is worth preferring because every
output column arrives with a meaningful name — no `net_total_sum` guesswork.
"""),

    # 12. Your turn: summary table ------------------------------------------
    md("""
## 12. Your turn — a summary table

Build a summary **for each city** containing:

- number of orders
- total revenue
- average order value
- smallest order
- largest order
"""),
    exercise(
        """
city_summary = (
    df.groupby("city")
    .agg(
        # Add calculations here
    )
    .reset_index()
)

city_summary
""",
        """
city_summary = (
    df.groupby("city")
    .agg(
        order_count=("order_id", "count"),
        total_revenue=("net_total", "sum"),
        average_order_value=("net_total", "mean"),
        smallest_order=("net_total", "min"),
        largest_order=("net_total", "max")
    )
    .reset_index()
)

city_summary
""",
    ),
    md("Now sort it by revenue:"),
    exercise(
        STUB,
        """
city_summary.sort_values(
    "total_revenue",
    ascending=False
).head()
""",
    ),

    # 13. Understanding transform -------------------------------------------
    md("""
## 13. Understanding `transform()`

This is the key idea of the session.

### `agg()` **reduces** the rows

```python
df.groupby("city")["net_total"].mean()
```
→ one value **per city**

### `transform()` **preserves** the rows

```python
df.groupby("city")["net_total"].transform("mean")
```
→ one value **per original order**

Same calculation. Different shape of answer.
"""),
    md("### Example 1 — average order value within each city"),
    code("""
df["city_average_order"] = (
    df.groupby("city")["net_total"]
    .transform("mean")
)

df.loc[
    :,
    [
        "order_id",
        "city",
        "net_total",
        "city_average_order"
    ]
].head(10)
"""),
    md("""
Every order now carries its own city's average next to it — the row count never
changed.
"""),
    md("### Example 2 — comparing an order against its city average"),
    code("""
df["difference_from_city_average"] = (
    df["net_total"]
    - df["city_average_order"]
)

df["above_city_average"] = (
    df["net_total"]
    > df["city_average_order"]
)

df.loc[
    :,
    [
        "order_id",
        "city",
        "net_total",
        "city_average_order",
        "above_city_average"
    ]
].head(10)
"""),
    md("""
This is the thing `agg()` **cannot** do: a summary table has no place to put a
per-order comparison.
"""),
    md("### Example 3 — each order's share of its category revenue"),
    code("""
df["category_total_revenue"] = (
    df.groupby("category")["net_total"]
    .transform("sum")
)

df["category_revenue_share"] = (
    df["net_total"]
    / df["category_total_revenue"]
)

df.loc[
    :,
    [
        "order_id",
        "category",
        "net_total",
        "category_total_revenue",
        "category_revenue_share"
    ]
].head()
"""),

    # 14. agg versus transform ----------------------------------------------
    md("""
## 14. `agg()` versus `transform()`

Original data:

| order | city  | total |
| ----- | ----- | ----: |
| A     | Seoul |   100 |
| B     | Seoul |   200 |
| C     | Busan |    90 |

**Aggregation** — `df.groupby("city")["net_total"].mean()`

| city  | average |
| ----- | ------: |
| Seoul |     150 |
| Busan |      90 |

*3 rows → 2 rows.*

**Transformation** — `df.groupby("city")["net_total"].transform("mean")`

| order | city  | total | city average |
| ----- | ----- | ----: | -----------: |
| A     | Seoul |   100 |          150 |
| B     | Seoul |   200 |          150 |
| C     | Busan |    90 |           90 |

*3 rows → 3 rows.*

> Use **`agg()`** when you want a **summary table**.
> Use **`transform()`** when you want a group calculation **attached to every
> original row**.

See it in the shapes:
"""),
    code("""
print("aggregated:", df.groupby("city")["net_total"].mean().shape)
print("transformed:", df.groupby("city")["net_total"].transform("mean").shape)
print("original:", df.shape)
"""),

    # 15. Your turn: group-level features -----------------------------------
    md("""
## 15. Your turn — group-level features

### Exercise A
Add a column with the **average order value for each product**.
"""),
    exercise(
        """
df["product_average_order"] = (
    df.groupby(  )[  ]
    .transform(  )
)

df[["order_id", "product", "net_total", "product_average_order"]].head()
""",
        """
df["product_average_order"] = (
    df.groupby("product")["net_total"]
    .transform("mean")
)

df[["order_id", "product", "net_total", "product_average_order"]].head()
""",
    ),
    md("""
### Exercise B
Add a boolean column showing whether an order is **above its product's average**.
"""),
    exercise(
        STUB,
        """
df["above_product_average"] = (
    df["net_total"]
    > df["product_average_order"]
)

df["above_product_average"].value_counts()
""",
    ),
    md("""
### Exercise C
Add a column with the **number of orders made by each customer**, then find the
repeat customers.
"""),
    exercise(
        STUB,
        """
df["customer_order_count"] = (
    df.groupby("customer_name")["order_id"]
    .transform("count")
)

repeat_customers = df.loc[
    df["customer_order_count"] > 1,
    [
        "customer_name",
        "order_id",
        "customer_order_count"
    ]
]

repeat_customers.head()
""",
    ),

    # 16. Final combined challenge ------------------------------------------
    md("""
## 16. Final combined challenge

> Find the **completed orders that are above their category's average order
> value**. Keep only the order ID, customer, category, net total and category
> average. Sort from highest to lowest and show the top ten.

Everything from today in one pipeline: `transform` → `loc` → `sort_values`.
"""),
    exercise(
        """
# Step 1: category average, using transform
df["category_average_order"] =

# Step 2: filter using loc
above_average_completed = df.loc[
    # Conditions
    ,
    # Columns
]

# Step 3: sort and show the top ten
""",
        """
# Step 1: category average, using transform
df["category_average_order"] = (
    df.groupby("category")["net_total"]
    .transform("mean")
)

# Step 2: filter using loc
above_average_completed = df.loc[
    (df["status"] == "completed")
    & (df["net_total"] > df["category_average_order"]),
    [
        "order_id",
        "customer_name",
        "category",
        "net_total",
        "category_average_order"
    ]
]

# Step 3: sort and show the top ten
above_average_completed = (
    above_average_completed
    .sort_values("net_total", ascending=False)
    .head(10)
)

above_average_completed
""",
    ),

    # 17. Session summary ----------------------------------------------------
    md("""
## 17. Session summary

- **`.loc[]`** — select and update by *label and condition*; also the safe way
  to assign, because chained assignment may write to a copy
- **`.iloc[]`** — select by *position*, for quick inspection
- **`groupby()`** — split → apply → combine
- **`.agg()`** — several named statistics per group, producing a summary table
  with **one row per group**
- **`.transform()`** — the same group calculation, broadcast back to **every
  original row**, so you can compare a row against its own group

**Takeaway:** ask yourself *"do I want a summary, or do I want to enrich my
rows?"* — that question chooses between `agg()` and `transform()` every time.
"""),

    # 18. Optional homework --------------------------------------------------
    md("""
## 18. Optional homework

Same dataset. Work through these in order — each builds on the last.

1. Total and average revenue for every **category**
2. The **city with the highest average order value**
3. Each customer's **total spending**, added with `transform()`
4. Each customer's **number of orders**
5. Customers who placed **at least three orders**
6. Orders **above the customer's own average** order value
7. The **ten largest** of those above-average orders
"""),
    exercise(
        "# 1. Total and average revenue per category\n" + STUB,
        """
# 1. Total and average revenue per category
category_stats = (
    df.groupby("category")
    .agg(
        total_revenue=("net_total", "sum"),
        average_revenue=("net_total", "mean")
    )
    .reset_index()
)
print(category_stats)

# 2. City with the highest average order value
city_averages = df.groupby("city")["net_total"].mean()
print("Highest average order value:", city_averages.idxmax())

# 3. Total spending per customer
df["customer_total_spend"] = (
    df.groupby("customer_name")["net_total"].transform("sum")
)

# 4. Number of orders per customer
df["customer_order_count"] = (
    df.groupby("customer_name")["order_id"].transform("count")
)

# 5. Customers with at least three orders
frequent_customers = (
    df.loc[df["customer_order_count"] >= 3, "customer_name"].unique()
)
print("Customers with 3+ orders:", len(frequent_customers))

# 6. Orders above the customer's own average
df["customer_average_order"] = (
    df.groupby("customer_name")["net_total"].transform("mean")
)

above_own_average = df.loc[
    df["net_total"] > df["customer_average_order"],
    [
        "order_id",
        "customer_name",
        "net_total",
        "customer_average_order"
    ]
]

# 7. The ten largest of those
above_own_average.sort_values("net_total", ascending=False).head(10)
""",
    ),
]


if __name__ == "__main__":
    build_pair(CELLS, "session2")
