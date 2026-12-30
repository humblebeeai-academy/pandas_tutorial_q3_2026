"""Build the Lesson 3 notebooks: the index, .loc, .iloc and a first groupby.

Run:  python build_lesson3.py
Output:
  notebooks/lesson003_loc_iloc_groupby/lesson3_loc_iloc_groupby_participant.ipynb
  notebooks/lesson003_loc_iloc_groupby/lesson3_loc_iloc_groupby_instructor.ipynb

First half of Session 2 in the unit format: one small concept per unit,
taught as  example -> instructor writes -> student writes.
"""

from nb_helpers import build_pair, code, fails, md, problem, unit

CELLS = [
    md("""
# Lesson 3 — Choosing Data and a First Look at Groups

Today we work with the **cleaned** orders, the result of the last two lessons.
One row is still **one order**.

**How every unit works**

- **What goes wrong?** We make a mistake on purpose: an error, or a number that
  looks fine but is wrong. Red error messages here are expected!
1. **Example:** we fix it, and see *why* the fix works.
2. **Instructor writes:** the instructor solves a similar problem live. Type
   along.
3. **Your turn:** you solve a third, slightly different problem yourself.

| Unit | Idea |
|---|---|
| 1 | The index: labels vs positions |
| 2 | Choosing rows and columns with `.loc[]` |
| 3 | Changing values with `.loc[]` |
| 4 | Choosing by position with `.iloc[]` |
| 5 | Summarising groups with `groupby()` |
| 6 | Counting rows per group |
"""),

    md("""
## Loading the data

Just run this. A CSV file only stores text, so we convert `order_date` back
into real dates after loading (Lesson 2, Unit 4).
"""),
    code("""
import pandas as pd

df = pd.read_csv("../../data/cleaned_orders.csv")
df["order_date"] = pd.to_datetime(df["order_date"])

print(df.shape)
df.head()
"""),

    # Unit 1 ----------------------------------------------------------------
    *unit(
        1, "The index: labels vs positions",
        """
The bold numbers on the left of every table are the **index**: a *label* for
each row. Right after loading, label and position are the same (0, 1, 2…).
After a filter they stop matching. The next units depend on this difference.
""",
        [
            *problem(
                md("""
Take the Seoul orders and ask for the first one, row 0. (`.loc[0]` means "give
me row 0". We'll learn it properly in the next unit.)
"""),
                code("""
seoul = df[df["city"] == "Seoul"]
print("Seoul orders:", len(seoul))
"""),
                fails("""
seoul.loc[0]
"""),
                md("""
`KeyError: 0` means "there is no row called 0". But there are 52 Seoul orders! How can the first one not exist?
"""),
            ),
            md("Look at the index of the full table. The labels run from 0 to 251 with no gaps:"),
            code("""
df.index
"""),
            md("Now look at the labels on the left of `seoul`. They are **not** 0, 1, 2…"),
            code("""
seoul.head()
"""),
            md("""
Each row kept its **original label** from `df`. The first Seoul row is at
*position* 0, but its *label* is 1. No row is labelled 0, so asking for 0
failed.

`reset_index(drop=True)` gives fresh labels 0, 1, 2… (`drop=True` throws the
old labels away instead of keeping them as a column). Now the same line works:
"""),
            code("""
seoul = seoul.reset_index(drop=True)
seoul.loc[0]
"""),
            md("""
**So when should I reset?**

| Situation | Reset? | Reason |
|---|---|---|
| You filtered or removed rows, and will keep working with the result as its **own table** | ✅ Yes | labels have gaps, so "row 0" may not exist |
| You sorted, and want the row numbers to show the **new order** (a top 5) | ✅ Yes | labels still show the old order |
| You're only **looking** at a filtered result | ❌ No need | nothing uses the labels |
| You want to find the same rows in the **original `df`** later | ❌ No | the old label is the link back to `df` |
"""),
        ],
        """
Filter the **Busan** orders into `busan`. What is the **label** of its
first row? Then reset the index and check the first label again.
""",
        """
busan = df[df["city"] == "Busan"]
print("First label before:", busan.index[0])

busan = busan.reset_index(drop=True)
print("First label after: ", busan.index[0])
""",
        """
Filter the **cancelled** orders into `cancelled`. How many rows does it have,
and what is the **largest label** in its index (`.index.max()`)? Why is the
largest label bigger than the number of rows?

Then decide: you want to look these same orders up in `df` later. Should you
reset the index? Answer in a comment.
""",
        """
cancelled = df[df["status"] == "cancelled"]
print("Rows:", len(cancelled))
print("Largest label:", cancelled.index.max())
# The labels come from df. We kept only some rows, so the labels have gaps.

# Don't reset: the old labels tell us which rows of df these orders are.
""",
    ),

    # Unit 2 ----------------------------------------------------------------
    *unit(
        2, "Choosing rows and columns with `.loc[]`",
        """
So far we filtered with `df[condition]` and then picked columns separately.
`.loc[]` does both in one step and reads like a question: *which rows, which
columns?*

```python
df.loc[rows, columns]
```
""",
        [
            *problem(
                md("""
We want completed orders, but only two columns. Let's put both inside `df[...]`:
"""),
                fails("""
df[df["status"] == "completed", ["order_id", "city"]]
"""),
                md("""
A long, scary error, but the reason is simple: `df[...]` accepts **one** thing, either a condition or columns. We gave it both.
"""),
            ),
            md("Rows by a condition, columns by name:"),
            code("""
completed = df.loc[
    df["status"] == "completed",                       # which rows
    ["order_id", "customer_name", "city", "net_total"]  # which columns
]
completed.head()
"""),
            md("One row by its **label**, one column by name, gives a single value:"),
            code("""
df.loc[5, "product"]
"""),
        ],
        """
Show **Seoul** orders with a `net_total` above **500**. Keep only
`order_id`, `product` and `net_total`.
""",
        """
df.loc[
    (df["city"] == "Seoul") & (df["net_total"] > 500),
    ["order_id", "product", "net_total"]
]
""",
        """
Show **cancelled Electronics** orders with the columns `order_id`,
`customer_name` and `net_total`, sorted from largest to smallest `net_total`.
""",
        """
df.loc[
    (df["status"] == "cancelled") & (df["category"] == "Electronics"),
    ["order_id", "customer_name", "net_total"]
].sort_values("net_total", ascending=False)
""",
    ),

    # Unit 3 ----------------------------------------------------------------
    *unit(
        3, "Changing values with `.loc[]`",
        """
To change only *some* rows, we need to say which rows **and** which column in
one step.
""",
        [
            *problem(
                md("""
Rename the city `"Unknown"` to `"Not recorded"`:
"""),
                code("""
df[df["city"] == "Unknown"]["city"] = "Not recorded"

print("Not recorded:", (df["city"] == "Not recorded").sum())
print("Unknown:     ", (df["city"] == "Unknown").sum())
"""),
                md("""
We may get a warning, but the code ran, and **nothing changed**. The filter made a **copy**, we changed the copy, and `df` stayed the same.
"""),
            ),
            md("`.loc[rows, column] = value` changes `df` itself, not a copy.\n\nGive every order a size label. Start everyone as `\"small\"`, then change only the big ones:"),
            code("""
df["order_size"] = "small"
df.loc[df["net_total"] > 500, "order_size"] = "large"

df["order_size"].value_counts()
"""),
        ],
        """
Create a `priority` column: `"normal"` for every order, then `"bulk"` for
orders with a **quantity of 5 or more**. How many bulk orders are there?
""",
        """
df["priority"] = "normal"
df.loc[df["quantity"] >= 5, "priority"] = "bulk"

df["priority"].value_counts()
""",
        """
Orders with no recorded customer say `"Unknown Customer"`. Change them to
`"Guest"` using `.loc[]`, then check that no `"Unknown Customer"` is left.
""",
        """
df.loc[df["customer_name"] == "Unknown Customer", "customer_name"] = "Guest"

print("Guests:", (df["customer_name"] == "Guest").sum())
print("Unknown left:", (df["customer_name"] == "Unknown Customer").sum())
""",
    ),

    # Unit 4 ----------------------------------------------------------------
    *unit(
        4, "Choosing by position with `.iloc[]`",
        """
`.iloc[]` ignores labels and counts **positions**, like a Python list. It's
handy for *looking at* a piece of the table: the first rows, the last rows, a
block in the middle.

```python
df.iloc[row_positions, column_positions]
```

Same slicing rules as Python lists: counting starts at 0, and the end is
**not included**.
""",
        [
            *problem(
                md("""
What is our biggest order? Sort from high to low and take row 0:
"""),
                code("""
top = df.sort_values("net_total", ascending=False)

top.loc[0]["net_total"]
"""),
                md("""
No error. But look at the table:
"""),
                code("""
top[["order_id", "product", "net_total"]].head(3)
"""),
                md("""
The biggest order is over 13,000! `.loc[0]` found the row **labelled** 0, which is now somewhere in the middle. We wanted the row at the **top**.
"""),
            ),
            md("`.iloc[0]` always means \"the row at the top\", whatever its label is:"),
            code("""
top.iloc[0]["net_total"]
"""),
            md("It also takes slices. First 5 rows, first 4 columns (positions 0–4 and 0–3):"),
            code("""
df.iloc[:5, :4]
"""),
            md("Last 3 rows (negative positions count from the end):"),
            code("""
df.iloc[-3:]
"""),
            md("Specific positions, given as a list:"),
            code("""
df.iloc[[0, 10, 20], [0, 4, 11]]
"""),
        ],
        """
Show rows at positions **10 to 19** and columns at positions **2 to 5**.
Then show the **last 5 rows** with only the **first 3 columns**.
""",
        """
print(df.iloc[10:20, 2:6])
print(df.iloc[-5:, :3])
""",
        """
Show rows **100 to 104** with only the **last 2 columns**. Then get the
single value at row position 2, column position 5.
""",
        """
print(df.iloc[100:105, -2:])
print(df.iloc[2, 5])
""",
    ),

    md("""
### Quick check: `.loc` or `.iloc`?

| I want… | Use |
|---|---|
| completed orders from Seoul | `.loc`: a **condition** on named columns |
| the first five rows and three columns | `.iloc`: **positions** |
| to change the city of some rows | `.loc`: condition + column name |

Rule of thumb: **`.iloc` to look at the data, `.loc` to ask it questions.**
"""),

    # Unit 5 ----------------------------------------------------------------
    *unit(
        5, "Summarising groups with `groupby()`",
        """
"Which city earns the most?" is a question about **groups** of rows, not
single rows. `groupby()` puts the rows into groups, and then we summarise
each group with one number.
""",
        [
            *problem(
                md("""
Revenue per city, one city at a time:
"""),
                code("""
print("Seoul:", df[df["city"] == "Seoul"]["net_total"].sum())
print("Busan:", df[df["city"] == "Bussan"]["net_total"].sum())
"""),
                md("""
Busan sold **nothing**? Look closely: there's a typo, `"Bussan"`. No row matches, so the sum is 0, with no error. Typing every city by hand is slow and easy to get wrong.
"""),
            ),
            code("""
city_revenue = (
    df.groupby("city")["net_total"]   # group by city, look at net_total
    .sum()                            # one number per city
    .sort_values(ascending=False)
)
city_revenue
"""),
            md("Notice how the number of rows **shrinks** to one per group:"),
            code("""
print("Rows in df:          ", len(df))
print("Rows in city_revenue:", len(city_revenue))
"""),
        ],
        """
What is the **average** `net_total` per **category**? Which category has the
most valuable orders on average?
""",
        """
df.groupby("category")["net_total"].mean().sort_values(ascending=False)
""",
        """
What is the **total quantity** sold per **product**? Show the top 5.
""",
        """
df.groupby("product")["quantity"].sum().sort_values(ascending=False).head(5)
""",
    ),

    # Unit 6 ----------------------------------------------------------------
    *unit(
        6, "Counting rows per group",
        """
Often the question is just "how many orders per group?". `.size()` counts the
rows in each group. For a single column it gives the same numbers as
`value_counts()`, but it fits into `groupby`, which we'll build on next
lesson.
""",
        [
            *problem(
                md("""
How many orders per status? We know `groupby` and `sum`, so:
"""),
                code("""
df.groupby("status")["order_id"].sum()
"""),
                md("""
Over 100,000 completed orders, in a table with 252 rows? We **added up the ID numbers** instead of counting the rows.
"""),
            ),
            code("""
df.groupby("status").size()
"""),
            md("Same numbers, different order: `value_counts()` sorts by count."),
            code("""
df["status"].value_counts()
"""),
        ],
        """
How many orders does each **city** have? Sort from most to fewest.
""",
        """
df.groupby("city").size().sort_values(ascending=False)
""",
        """
Which **category** has the **most orders**? Is it also the category with
the most **revenue** (sum of `net_total`)? Show both.
""",
        """
print(df.groupby("category").size().sort_values(ascending=False))
print(df.groupby("category")["net_total"].sum().sort_values(ascending=False))
# Most orders isn't the same as most money: a few expensive orders can
# earn more than many cheap ones.
""",
    ),

    # Combine ---------------------------------------------------------------
    md("""
## Putting it together

> Using **only completed orders**, what is the **total revenue per city**,
> from highest to lowest?

Choose the rows with `.loc` (Unit 2), then group them (Unit 5).
"""),
    {"type": "code",
     "source": "# ✍️ Your turn: write your solution here.",
     "solution": """
completed = df.loc[df["status"] == "completed"]

completed.groupby("city")["net_total"].sum().sort_values(ascending=False)
""".strip("\n")},

    md("""
## Summary

| Unit | You can now… |
|---|---|
| 1 | explain labels vs positions, and know when (and when not) to use `reset_index(drop=True)` |
| 2 | choose rows and columns in one step with `.loc[rows, columns]` |
| 3 | change only some rows with `.loc[rows, column] = value` |
| 4 | look at parts of the table by position with `.iloc[]` |
| 5 | summarise groups with `groupby(...)[col].sum()` / `.mean()` |
| 6 | count rows per group with `.size()` |

Next lesson: groups on **several** columns, several summaries at once, and
bringing group results back to every row.
"""),
]


if __name__ == "__main__":
    build_pair(CELLS, "lesson3_loc_iloc_groupby")
