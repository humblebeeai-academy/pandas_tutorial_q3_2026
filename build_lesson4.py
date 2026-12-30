"""Build the Lesson 4 notebooks: grouping further, .agg() and .transform().

Run:  python build_lesson4.py
Output:
  notebooks/lesson004_agg_transform/lesson4_agg_transform_participant.ipynb
  notebooks/lesson004_agg_transform/lesson4_agg_transform_instructor.ipynb

Second half of Session 2 in the unit format: one small concept per unit,
taught as  example -> instructor writes -> student writes.
"""

from nb_helpers import build_pair, code, fails, md, problem, unit

CELLS = [
    md("""
# Lesson 4 — Summary Tables and Group-Level Features

Last lesson: `.loc` / `.iloc` **choose** data, `groupby()` **summarises**
groups. Today we go one step further:

> **`agg()` turns groups into a summary table. `transform()` brings a group's
> result back to every original row.**

**How every unit works**

- **What goes wrong?** We make a mistake on purpose: an error, or a number that
  looks fine but is wrong. Red error messages here are expected!
1. **Example:** we fix it, and see *why* the fix works.
2. **Instructor writes:** the instructor solves a similar problem live. Type
   along.
3. **Your turn:** you solve a third, slightly different problem yourself.

| Unit | Idea |
|---|---|
| 1 | Grouping by several columns |
| 2 | Several summaries at once with `.agg()` |
| 3 | Bringing group results back with `.transform()` |
| 4 | Comparing a row with its group |
| 5 | `agg()` or `transform()`? |
"""),

    md("## Loading the data\n\nJust run this. Same cleaned orders as last lesson."),
    code("""
import pandas as pd

df = pd.read_csv("../../data/cleaned_orders.csv")
df["order_date"] = pd.to_datetime(df["order_date"])

print(df.shape)
df.head()
"""),

    # Unit 1 ----------------------------------------------------------------
    *unit(
        1, "Grouping by several columns",
        """
"Revenue per city" hides a lot. Maybe Seoul sells mostly Electronics and
Busan mostly Books. Grouping by **two** columns makes one group for every
combination.
""",
        [
            *problem(
                md("""
Revenue per city **and** category. Let's give `groupby` both names:
"""),
                fails("""
df.groupby("city", "category")["net_total"].sum()
"""),
                md("""
The message is confusing, but the cause is small: `groupby` expects **one** thing to group by. Two columns must be packed into one **list**.
"""),
            ),
            md("Pass a **list** of columns to `groupby()`:"),
            code("""
df.groupby(["city", "category"])["net_total"].sum()
"""),
            md("""
The result has two levels of labels. `.reset_index()` turns them back into
ordinary columns, so you get a normal table you can sort and filter:
"""),
            code("""
city_category = df.groupby(["city", "category"])["net_total"].sum().reset_index()
city_category.sort_values("net_total", ascending=False).head()
"""),
        ],
        """
How many **units** (`quantity`) were sold for every combination of **city**
and **status**? Make it a normal table, sorted from most to fewest.
""",
        """
(
    df.groupby(["city", "status"])["quantity"].sum()
    .reset_index()
    .sort_values("quantity", ascending=False)
)
""",
        """
What is the **average quantity** for every combination of **category** and
**status**? Make it a normal table.
""",
        """
df.groupby(["category", "status"])["quantity"].mean().reset_index()
""",
    ),

    # Unit 2 ----------------------------------------------------------------
    *unit(
        2, "Several summaries at once with `.agg()`",
        """
A manager rarely wants one number. They want a table: how many orders, how
much money, the average… `.agg()` calculates several summaries in one go and
lets you **name** each column.
""",
        [
            *problem(
                md("""
Which city has the best customers? Compare the average order:
"""),
                code("""
df.groupby("city")["net_total"].mean().sort_values(ascending=False)
"""),
                md("""
The winner is **"Unknown"**, which isn't even a city! How many orders is that average based on? Is it a lot of money in total? One number can't tell us. We need several, side by side.
"""),
            ),
            md("Each line reads: `new_column_name=(\"column\", \"what to calculate\")`"),
            code("""
category_summary = (
    df.groupby("category")
    .agg(
        orders=("order_id", "count"),
        revenue=("net_total", "sum"),
        average_order=("net_total", "mean"),
    )
    .reset_index()
)
category_summary
"""),
        ],
        """
Make a summary per **city** with: number of orders, total revenue, the
**smallest** order and the **largest** order (`"min"`, `"max"`).
""",
        """
(
    df.groupby("city")
    .agg(
        orders=("order_id", "count"),
        revenue=("net_total", "sum"),
        smallest_order=("net_total", "min"),
        largest_order=("net_total", "max"),
    )
    .reset_index()
)
""",
        """
Make a summary per **product** with: number of orders, total quantity sold
and total revenue. Show the **5 products with the most revenue**.
""",
        """
(
    df.groupby("product")
    .agg(
        orders=("order_id", "count"),
        quantity_sold=("quantity", "sum"),
        revenue=("net_total", "sum"),
    )
    .reset_index()
    .sort_values("revenue", ascending=False)
    .head(5)
)
""",
    ),

    # Unit 3 ----------------------------------------------------------------
    *unit(
        3, "Bringing group results back with `.transform()`",
        """
`agg()` gives **one row per group**. But sometimes we want the group's number
**on every order**, for example to put each order next to its city's
average. `.transform()` does the same calculation but returns one value **per
original row**.
""",
        [
            *problem(
                md("""
Put each city's average next to every order. We know how to get the averages, so let's store them in a column (in a copy, to keep `df` safe):
"""),
                code("""
test = df.copy()
test["city_avg"] = test.groupby("city")["net_total"].mean()

test[["order_id", "city", "net_total", "city_avg"]].head()
"""),
                md("""
Every value is **NaN**. The averages are labelled `Busan`, `Daegu`…, but our rows are labelled 0, 1, 2… Pandas matches by **label** (Lesson 3, Unit 1), and nothing matches.
"""),
            ),
            code("""
df["city_avg"] = df.groupby("city")["net_total"].transform("mean")

df[["order_id", "city", "net_total", "city_avg"]].head()
"""),
            md("Every Seoul order gets Seoul's average, every Busan order gets Busan's. The row count doesn't change:"),
            code("""
print("Rows in df:      ", len(df))
print("Values in city_avg:", df["city_avg"].count())
"""),
        ],
        """
Add a `category_total` column: the **total** revenue of each order's
category. Then add `share_of_category`: what fraction of its category's
revenue each order is (`net_total / category_total`).
""",
        """
df["category_total"] = df.groupby("category")["net_total"].transform("sum")
df["share_of_category"] = df["net_total"] / df["category_total"]

df[["order_id", "category", "net_total", "category_total", "share_of_category"]].head()
""",
        """
Add a `customer_orders` column: how many orders each customer placed (count
`order_id` per `customer_name`). How many orders come from customers with
**2 or more** orders? Leave out `"Unknown Customer"`: why?
""",
        """
df["customer_orders"] = df.groupby("customer_name")["order_id"].transform("count")

repeat = df[(df["customer_orders"] >= 2) & (df["customer_name"] != "Unknown Customer")]
print("Orders from repeat customers:", len(repeat))
# "Unknown Customer" is many different people sharing one placeholder, so it
# would look like one very loyal customer.
""",
    ),

    # Unit 4 ----------------------------------------------------------------
    *unit(
        4, "Comparing a row with its group",
        """
Is a 600 order big? In Books, yes. In Electronics, no. Once every row carries
its group's number (Unit 3), we can compare each order with **its own
group** using a normal `.loc` filter.
""",
        [
            *problem(
                md("""
Find the "big" orders in each category: everything above the average order.
"""),
                code("""
overall_avg = df["net_total"].mean()
print("Average order:", round(overall_avg))

df[df["net_total"] > overall_avg]["category"].value_counts()
"""),
                md("""
**Books is missing**, and Clothing has a single order. Is there no big book order? There is, but we compared books with laptops. That isn't fair.
"""),
            ),
            md("Orders that are above their **city's** average (`city_avg` comes from Unit 3):"),
            code("""
above_city_avg = df.loc[
    df["net_total"] > df["city_avg"],
    ["order_id", "city", "net_total", "city_avg"]
]
print("Orders above their city's average:", len(above_city_avg))
above_city_avg.head()
"""),
        ],
        """
Add a `product_avg_qty` column (the average `quantity` per product). Then
show orders whose quantity is **above** their product's average, with
`order_id`, `product`, `quantity` and `product_avg_qty`.
""",
        """
df["product_avg_qty"] = df.groupby("product")["quantity"].transform("mean")

df.loc[
    df["quantity"] > df["product_avg_qty"],
    ["order_id", "product", "quantity", "product_avg_qty"]
]
""",
        """
Find orders worth **more than double** their **category's** average
`net_total`. You'll need a `category_avg` column first.
""",
        """
df["category_avg"] = df.groupby("category")["net_total"].transform("mean")

df.loc[
    df["net_total"] > 2 * df["category_avg"],
    ["order_id", "category", "net_total", "category_avg"]
]
""",
    ),

    # Unit 5 ----------------------------------------------------------------
    *unit(
        5, "`agg()` or `transform()`?",
        """
They calculate the same numbers. The difference is the **shape** of the
answer, and that decides which one you need.
""",
        [
            *problem(
                md("""
Total revenue: calculate it per city, then add the cities up.
"""),
                code("""
city_total = df.groupby("city")["net_total"].transform("sum")

print("Sum of the city totals:", round(city_total.sum()))
print("Real revenue:          ", round(df["net_total"].sum()))
"""),
                md("""
16 million instead of 357 thousand! `transform` repeats a city's total on **every order**, so we added Seoul's total 52 times.
"""),
            ),
            code("""
aggregated = df.groupby("city")["net_total"].mean()
transformed = df.groupby("city")["net_total"].transform("mean")

print("agg       →", aggregated.shape, " one row per city")
print("transform →", transformed.shape, "one value per order")
"""),
            md("""
> Want a **summary table** (one row per group)? → **`agg()`**
>
> Want the group's number **next to every order**? → **`transform()`**
"""),
        ],
        """
The manager asks for **a table with one row per category showing its largest
order**. `agg` or `transform`? Write it.
""",
        """
# One row per category -> agg
df.groupby("category").agg(largest_order=("net_total", "max")).reset_index()
""",
        """
The manager asks for **a column on every order showing how many orders its
city has**. `agg` or `transform`? Write it.
""",
        """
# A value on every order -> transform
df["city_orders"] = df.groupby("city")["order_id"].transform("count")
df[["order_id", "city", "city_orders"]].head()
""",
    ),

    # Combine ---------------------------------------------------------------
    md("""
## Putting it together

> Find the **completed orders that are above their category's average order
> value**. Show `order_id`, `customer_name`, `category`, `net_total` and the
> category average. Sort from highest to lowest and show the top ten.

Steps: `transform` (Unit 3) → `.loc` filter (Unit 4) → sort.
"""),
    {"type": "code",
     "source": "# ✍️ Your turn: write your solution here.",
     "solution": """
df["category_avg"] = df.groupby("category")["net_total"].transform("mean")

(
    df.loc[
        (df["status"] == "completed") & (df["net_total"] > df["category_avg"]),
        ["order_id", "customer_name", "category", "net_total", "category_avg"]
    ]
    .sort_values("net_total", ascending=False)
    .head(10)
)
""".strip("\n")},

    md("""
## Summary

| Unit | You can now… |
|---|---|
| 1 | group by several columns and flatten the result with `reset_index()` |
| 2 | build a named summary table with `.agg()` |
| 3 | put a group's result on every row with `.transform()` |
| 4 | compare each row with its own group |
| 5 | choose between `agg()` (summary table) and `transform()` (every row) |

**The whole course in one line:** clean first, choose with `loc`/`iloc`,
summarise with `groupby`/`agg`, and use `transform` when every row needs to
know about its group.
"""),
]


if __name__ == "__main__":
    build_pair(CELLS, "lesson4_agg_transform")
