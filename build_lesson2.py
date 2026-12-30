"""Build the Lesson 2 notebooks: duplicates, data types and new columns.

Run:  python build_lesson2.py
Output:
  notebooks/lesson002_duplicates_types_columns/lesson2_duplicates_types_columns_participant.ipynb
  notebooks/lesson002_duplicates_types_columns/lesson2_duplicates_types_columns_instructor.ipynb

Finishes Session 1 (sections 11-17) in the unit format: one small concept per
unit, taught as  example -> instructor writes -> student writes.
"""

from nb_helpers import build_pair, code, fails, md, problem, unit

CELLS = [
    md("""
# Lesson 2 — Duplicates, Data Types and New Columns

Last lesson we inspected the messy sales export, filtered it, cleaned the text
and filled the missing values. Today we finish the cleaning and make the data
ready for analysis.

**How every unit works**

- **What goes wrong?** We make a mistake on purpose: an error, or a number that
  looks fine but is wrong. Red error messages here are expected!
1. **Example:** we fix it, and see *why* the fix works.
2. **Instructor writes:** the instructor solves a similar problem live. Type
   along.
3. **Your turn:** you solve a third, slightly different problem yourself.

One new idea per unit. Nothing in steps 2 and 3 needs anything the example
didn't show you.

| Unit | Idea |
|---|---|
| 1 | Finding duplicate rows |
| 2 | Removing duplicates safely |
| 3 | Turning text into numbers |
| 4 | Turning text into dates |
| 5 | Filtering with "or" (`\\|`) |
| 6 | Filtering with "not" (`~`) |
| 7 | Creating new columns |
"""),

    md("""
## Where we left off

This cell repeats everything from last lesson (loading, cleaning text, filling
missing values) so we all start from the same place. Nothing new here, just
run it.
"""),
    code("""
import pandas as pd

df = pd.read_csv("../../data/messy_sales.csv")

# Clean text (last lesson, section 8)
df["city"] = df["city"].str.strip().str.title()
df["category"] = df["category"].str.strip().str.title()
df["customer_name"] = df["customer_name"].str.strip().str.title()
df["status"] = df["status"].str.strip().str.lower()
df["status"] = df["status"].replace({"complete": "completed", "canceled": "cancelled"})

# Fill missing values (last lesson, section 10)
df["discount"] = df["discount"].fillna(0)
df["city"] = df["city"].fillna("Unknown")
df["customer_name"] = df["customer_name"].fillna("Unknown Customer")

df.shape
"""),

    # Unit 1 ----------------------------------------------------------------
    *unit(
        1, "Finding duplicate rows",
        """
If the same order appears twice, every total we calculate later counts it
twice. Before removing anything, we first need to *see* the duplicates.
""",
        [
            *problem(
                md("""
Your manager asks: "How many orders do we have?" Two people check, and both are sure they're right:
"""),
                code("""
print("Person A counts the rows:     ", len(df))
print("Person B counts the order IDs:", df["order_id"].nunique())
"""),
                md("""
Same file, two answers. Some orders must be in there **more than once**.
"""),
            ),
            md("`duplicated()` marks every row that is an exact copy of an earlier row:"),
            code("""
df.duplicated().sum()
"""),
            md("""
To look at them, use `keep=False`. It marks **both** the original and the
copy, so we can see the pairs side by side:
"""),
            code("""
df[df.duplicated(keep=False)].sort_values("order_id").head(6)
"""),
        ],
        """
`duplicated()` also works on **a single column**. How many `order_id` values
appear more than once? Show those rows next to each other. Are they exact
copies, or do some details differ?
""",
        """
print("Repeated order IDs:", df["order_id"].duplicated().sum())

df[df["order_id"].duplicated(keep=False)].sort_values("order_id").head(10)
# Some pairs are exact copies, but others have the same ID with a different
# quantity. Those aren't simple copies: someone has to check them.
""",
        """
How many `customer_name` values are duplicated? Is that a data problem?
Write your answer in a comment.
""",
        """
print("Repeated customer names:", df["customer_name"].duplicated().sum())
# Not a problem: one customer can place many orders. A duplicate is only a
# problem in a column that should be unique, like order_id.
""",
    ),

    # Unit 2 ----------------------------------------------------------------
    *unit(
        2, "Removing duplicates safely",
        """
Exact copies carry no new information, so they are safe to delete. Rows that
only *share an ID* might be two real orders with a typo in the ID. Deleting
them could lose real sales.
""",
        [
            *problem(
                md("""
We report how many units we sold:
"""),
                code("""
print("Units sold:", df["quantity"].sum())
"""),
                md("""
No error, and the number looks normal. But we just saw that some orders are in the file twice, so their units are **counted twice**. Remember this number.
"""),
            ),
            md("Remove exact copies and confirm none are left:"),
            code("""
print("Before:", df.shape)

df = df.drop_duplicates()

print("After: ", df.shape)
print("Exact duplicates left:", df.duplicated().sum())
"""),
            md("Now the units sold are no longer counted twice:"),
            code("""
print("Units sold:", df["quantity"].sum())
"""),
            md("""
`subset=` would remove rows that match on **some** columns only. Look at how
many rows it *would* delete if we did it by `order_id`. We don't assign the
result, because we don't want to do this:
"""),
            code("""
print("Rows if we de-duplicated by order_id:", df.drop_duplicates(subset=["order_id"]).shape[0])
"""),
        ],
        """
After removing exact copies, some `order_id` values are still repeated. Show
only those rows, with the columns `order_id`, `customer_name`, `product`,
`quantity`, sorted by `order_id`.
""",
        """
repeated_ids = df[df["order_id"].duplicated(keep=False)]
repeated_ids[["order_id", "customer_name", "product", "quantity"]].sort_values("order_id")
""",
        """
How many rows would `drop_duplicates(subset=["customer_name"])` keep? Why
would that be a terrible idea? Don't assign the result to `df`.
""",
        """
print("Rows kept:", df.drop_duplicates(subset=["customer_name"]).shape[0])
# It keeps only one order per customer and throws away every other sale
# they made.
""",
    ),

    # Unit 3 ----------------------------------------------------------------
    *unit(
        3, "Turning text into numbers",
        """
`unit_price` contains values like `$1,250.00`, so pandas stores the whole
column as **text**. You can't add or average text, and sorting it gives the
wrong order.
""",
        [
            *problem(
                md("""
What is our average price?
"""),
                fails("""
df["unit_price"].mean()
"""),
                md("""
Read the **last line** of the error: pandas can't average a *string*. The prices are text.

Sorting doesn't crash. It's worse: it quietly gives the wrong answer. Are these really our most expensive orders?
"""),
                code("""
df.sort_values("unit_price", ascending=False)[["product", "unit_price"]].head()
"""),
                md("""
Text is sorted letter by letter, so anything starting with `9` beats `1,494.84`.
"""),
            ),
            md("""
Fix it in two steps:
1. Remove the characters that aren't part of a number (`$`, `,`, spaces).
2. Convert with `pd.to_numeric`. `errors="coerce"` turns anything that still
   isn't a number (like `N/A`) into `NaN` instead of crashing.
"""),
            code("""
price_text = (
    df["unit_price"]
    .astype(str)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .str.strip()
)

df["unit_price"] = pd.to_numeric(price_text, errors="coerce")
df["unit_price"].dtype
"""),
        ],
        """
How many prices are `NaN` after converting? Show those rows (`order_id`,
`product`, `unit_price`). Then check: what are the **cheapest** and **most
expensive** prices now (`.min()` and `.max()`)?
""",
        """
missing_price = df[df["unit_price"].isna()]
print("Prices that are NaN:", len(missing_price))
print(missing_price[["order_id", "product", "unit_price"]].head())
# These were "N/A" in the file. read_csv already turned them into NaN.

print("Cheapest:", df["unit_price"].min())
print("Most expensive:", df["unit_price"].max())
""",
        """
Now that prices are numbers, show the **five most expensive orders**
(`product`, `unit_price`). Compare with the wrong order at the top of this
unit. Then compute the **average price of Electronics orders**.
""",
        """
print(df.sort_values("unit_price", ascending=False)[["product", "unit_price"]].head())

electronics = df[df["category"] == "Electronics"]
print("Average Electronics price:", electronics["unit_price"].mean())
""",
    ),

    # Unit 4 ----------------------------------------------------------------
    *unit(
        4, "Turning text into dates",
        """
`order_date` is text in **three formats** (`2024-06-14`, `2024/10/21`,
`08/13/2024`) plus some junk. As text, we can't ask "which orders were placed
in December?"
""",
        [
            *problem(
                md("""
When was our latest order?
"""),
                code("""
print("First order: ", df["order_date"].min())
print("Latest order:", df["order_date"].max())
"""),
                md("""
Our latest order was placed on... "not a date"? The column is **text**, so `max()` returned the last value in the alphabet.
"""),
            ),
            code("""
df["order_date"].head(8)
"""),
            md("""
**The trap:** by default pandas guesses **one** format for the whole column.
Every value in another format silently becomes `NaT` ("not a time", the date
version of `NaN`):
"""),
            code("""
wrong = pd.to_datetime(df["order_date"], errors="coerce")
print("Dates lost the default way:", wrong.isna().sum())
"""),
            md("`format=\"mixed\"` reads each value on its own. Only the real junk becomes `NaT`:"),
            code("""
df["order_date"] = pd.to_datetime(df["order_date"], format="mixed", errors="coerce")

print("Dates lost with format='mixed':", df["order_date"].isna().sum())
print("Earliest:", df["order_date"].min())
print("Latest:  ", df["order_date"].max())
"""),
            md("Real dates can be compared with a date written as text:"),
            code("""
december = df[df["order_date"] >= "2024-12-01"]
len(december)
"""),
        ],
        """
How many orders were placed in the **first quarter** (1 January to 31 March
2024)?
""",
        """
q1 = df[(df["order_date"] >= "2024-01-01") & (df["order_date"] <= "2024-03-31")]
len(q1)
""",
        """
How many **cancelled** orders were placed in **November 2024**?
""",
        """
cancelled_november = df[
    (df["status"] == "cancelled")
    & (df["order_date"] >= "2024-11-01")
    & (df["order_date"] <= "2024-11-30")
]
len(cancelled_november)
""",
    ),

    # Unit 5 ----------------------------------------------------------------
    *unit(
        5, "Filtering with \"or\" (`|`)",
        """
Until now every filter used `&` ("and"): *all* conditions must be true. Often
we want rows where *at least one* condition is true, for example "orders from
Seoul **or** Busan".
""",
        [
            *problem(
                md("""
Show all orders from Seoul and Busan. In English we say "and", so we write `&`:
"""),
                code("""
len(df[(df["city"] == "Seoul") & (df["city"] == "Busan")])
"""),
                md("""
**Zero** orders, and no error. But both cities have plenty. `&` looks for *one row* whose city is Seoul **and** Busan at the same time, which is impossible.
"""),
            ),
            md("`|` means **or**. Keep the round brackets around each condition:"),
            code("""
seoul_or_busan = df[(df["city"] == "Seoul") | (df["city"] == "Busan")]
seoul_or_busan["city"].value_counts()
"""),
            md("`.isna()` gives True/False too, so it works as a condition:"),
            code("""
len(df[df["unit_price"].isna()])
"""),
        ],
        """
Find **Books or Clothing** orders with a **quantity above 5**. Watch the
brackets: the "or" part needs its own pair, otherwise `&` is applied first.
""",
        """
books_or_clothing_bulk = df[
    ((df["category"] == "Books") | (df["category"] == "Clothing"))
    & (df["quantity"] > 5)
]
len(books_or_clothing_bulk)
""",
        """
Find all the rows we can't use in calculations: quantity is **zero or
negative**, **or** the price is missing, **or** the date is missing. How many
are there?
""",
        """
invalid = df[
    (df["quantity"] <= 0)
    | (df["unit_price"].isna())
    | (df["order_date"].isna())
]
print("Unusable rows:", len(invalid))
""",
    ),

    # Unit 6 ----------------------------------------------------------------
    *unit(
        6, "Filtering with \"not\" (`~`)",
        """
`~` flips a condition: True becomes False and False becomes True. For a simple
condition `!=` does the same job, but for a long condition like "unusable
row" it's much easier to write the condition once and then say "not that".
""",
        [
            *problem(
                md("""
How big is a typical order?
"""),
                code("""
print("Smallest order:", df["quantity"].min(), "units")
print("Average order: ", round(df["quantity"].mean(), 2), "units")
"""),
                md("""
Someone ordered **minus 3** units? That's impossible, and rows like that pull the average down too. They have to go.
"""),
            ),
            md("Two ways to say \"not Seoul\". They give the same count:"),
            code("""
print(len(df[df["city"] != "Seoul"]))
print(len(df[~(df["city"] == "Seoul")]))
"""),
            md("""
The real use: describe the bad rows once, then keep everything that is
**not** bad. This removes the rows we found in Unit 5:
"""),
            code("""
is_unusable = (
    (df["quantity"] <= 0)
    | (df["unit_price"].isna())
    | (df["order_date"].isna())
)

print("Before:", len(df))
df = df[~is_unusable]
print("After: ", len(df))
"""),
            md("The impossible order is gone, and the average is right:"),
            code("""
print("Smallest order:", df["quantity"].min(), "units")
print("Average order: ", round(df["quantity"].mean(), 2), "units")
"""),
        ],
        """
Keep only the orders where we know **both** the city and the customer: drop
rows where the city is `"Unknown"` **or** the customer is
`"Unknown Customer"`. Store them in `known` (don't overwrite `df`).
""",
        """
is_unknown = (df["city"] == "Unknown") | (df["customer_name"] == "Unknown Customer")
known = df[~is_unknown]
print("Orders with known city and customer:", len(known))
""",
        """
Find every order that is **not** a "big Electronics order" (Electronics
**and** quantity above 3). Check your answer: the "big" rows plus the "not
big" rows should add up to `len(df)`.
""",
        """
is_big_electronics = (df["category"] == "Electronics") & (df["quantity"] > 3)

not_big = df[~is_big_electronics]
big = df[is_big_electronics]

print(len(not_big), "+", len(big), "=", len(not_big) + len(big), "| len(df) =", len(df))
""",
    ),

    # Unit 7 ----------------------------------------------------------------
    *unit(
        7, "Creating new columns",
        """
The questions we actually care about ("how much did we earn?", "which month
is busiest?") aren't columns yet. We build them from the columns we have.
""",
        [
            *problem(
                md("""
What is our total revenue? There's a price column, so let's add it up:
"""),
                code("""
print("Revenue:", round(df["unit_price"].sum()))
"""),
                md("""
It looks believable, but it's wrong. An order of 10 laptops is counted as **one** laptop, and discounts are ignored.
"""),
            ),
            md("Arithmetic on columns works row by row:"),
            code("""
df["gross_total"] = df["quantity"] * df["unit_price"]
df["net_total"] = df["gross_total"] * (1 - df["discount"])

df[["quantity", "unit_price", "discount", "gross_total", "net_total"]].head()
"""),
            code("""
print("Real revenue:", round(df["net_total"].sum()))
"""),
            md("Real dates have parts we can pull out with `.dt`:"),
            code("""
df["order_month"] = df["order_date"].dt.month
df["order_day_name"] = df["order_date"].dt.day_name()

df[["order_date", "order_month", "order_day_name"]].head()
"""),
        ],
        """
Create a `discount_amount` column: how much money each discount cost us
(`gross_total` minus `net_total`). What is the total of all discounts given?
""",
        """
df["discount_amount"] = df["gross_total"] - df["net_total"]
print("Total discounts given:", round(df["discount_amount"].sum(), 2))
""",
        """
Create an `order_month_name` column with `.dt.month_name()` (it works like
`.dt.day_name()`). Which month had the most orders?
""",
        """
df["order_month_name"] = df["order_date"].dt.month_name()
df["order_month_name"].value_counts().head(3)
""",
    ),

    # Combine ---------------------------------------------------------------
    md("""
## Putting it together

> Find the **five highest-value completed orders placed on a weekend**
> (Saturday **or** Sunday). Show `order_id`, `customer_name`, `order_day_name`
> and `net_total`.

Everything you need is from today: `|` (Unit 5) and the day-name column
(Unit 7), plus filter → select → sort from last lesson.
"""),
    {"type": "code",
     "source": "# ✍️ Your turn: write your solution here.",
     "solution": """
weekend_completed = df[
    (df["status"] == "completed")
    & ((df["order_day_name"] == "Saturday") | (df["order_day_name"] == "Sunday"))
]

(
    weekend_completed[["order_id", "customer_name", "order_day_name", "net_total"]]
    .sort_values("net_total", ascending=False)
    .head(5)
)
""".strip("\n")},

    md("""
## Summary

| Unit | You can now… |
|---|---|
| 1 | find duplicates with `duplicated()` and look at them with `keep=False` |
| 2 | remove exact copies with `drop_duplicates()`, and know when *not* to |
| 3 | turn text into numbers with `str.replace` + `pd.to_numeric` |
| 4 | turn text into dates with `pd.to_datetime(format="mixed")` |
| 5 | filter with "or" using `\\|` |
| 6 | filter with "not" using `~` and drop unusable rows |
| 7 | create columns from arithmetic and from dates |

The data is now clean. You've ended up with the same 252 orders that are
saved in `data/cleaned_orders.csv`, which is where the next lesson starts.
"""),
]


if __name__ == "__main__":
    build_pair(CELLS, "lesson2_duplicates_types_columns")
