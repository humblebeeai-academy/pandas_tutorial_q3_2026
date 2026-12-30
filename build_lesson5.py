"""Build the Lesson 5 notebooks: joins and append.

Run:  python build_lesson5.py
Output:
  notebooks/lesson005_joins_append/lesson5_joins_append_participant.ipynb
  notebooks/lesson005_joins_append/lesson5_joins_append_instructor.ipynb

Same unit format as lessons 2-4. Every join uses the same tiny tables
(data/shop/), so students can check each result by eye:
  example -> orders + customers, instructor -> orders + products,
  student -> orders + deliveries.
"""

from nb_helpers import build_pair, code, exercise, fails, md, problem, unit, STUDENT_STUB

CELLS = [
    md("""
# Lesson 5 — Joining and Appending Tables

Until now all our data was in **one** table. Real data is usually split over
several. There are two ways to put tables together:

> **Join** (`merge`): add **columns** from another table, by matching a key.
>
> **Append** (`concat`): add **rows** from another table with the same columns.

**How every unit works**

- **What goes wrong?** We make a mistake on purpose: an error, or a number that
  looks fine but is wrong. Red error messages here are expected!
1. **Example:** we fix it, and see *why* the fix works.
2. **Instructor writes:** the instructor solves a similar problem live. Type
   along.
3. **Your turn:** you solve a third, slightly different problem yourself.

| Part | Unit | Idea |
|---|---|---|
| **A** | 1 | Inner join: only the matches |
| | 2 | Left join: keep my whole table |
| | 3 | Right join: keep the other whole table |
| | 4 | Outer join: keep everything |
| **B** | 5 | Cross join: every combination |
| | 6 | When a join creates extra rows |
| | 7 | Append: more rows with `concat` |
| | 8 | Append when column names differ |
"""),

    md("""
## Loading the data

An online shop. The tables are tiny, so you can check every result by eye.
Money is in so'm.
"""),
    code("""
import pandas as pd

orders = pd.read_csv("../../data/shop/orders_jan.csv")
customers = pd.read_csv("../../data/shop/customers.csv")
products = pd.read_csv("../../data/shop/products.csv")
deliveries = pd.read_csv("../../data/shop/deliveries.csv")

orders
"""),
    code("""
customers
"""),
    md("""
Look at `customer_id`. It is in **both** tables, so it can connect them. A
column like this is called a **key**.

Before you go on, find these two by eye. We need them in every unit:

- One order has a customer who is **not** in `customers`. Which order?
- Two customers have **no** order. Who?
"""),
    code("""
products
"""),
    code("""
deliveries
"""),

    md("---\n# Part A — The four main joins"),

    # Unit 1 ----------------------------------------------------------------
    *unit(
        1, "Inner join: only the matches",
        """
The orders say *who* bought (`C1`), but the city is in another table. To
answer "how much does each **city** spend?", we must bring the two together.
""",
        [
            *problem(
                md("Revenue per city. We know how to do this from Lesson 3:"),
                fails("""
orders.groupby("city")["total"].sum()
"""),
                md("""
`KeyError: 'city'`. There is no `city` column in `orders`. It is in `customers`.
"""),
            ),
            md("""
`merge` looks at each order's `customer_id`, finds the same ID in `customers`,
and puts that customer's columns next to the order:
"""),
            code("""
inner = orders.merge(customers, on="customer_id", how="inner")
inner
"""),
            md("""
Read it as: *"take orders, merge customers, matching **on** customer_id"*.

An **inner** join keeps only rows with a match in **both** tables. Now the
question works:
"""),
            code("""
inner.groupby("city")["total"].sum()
"""),
        ],
        """
How much money does each product **category** make? Join `orders` with
`products` first. Which column is the key?
""",
        """
with_products = orders.merge(products, on="product_id", how="inner")

with_products.groupby("category")["total"].sum()
""",
        """
Join `orders` with `deliveries` (inner). How many rows do you get? Then count
how many orders each **courier** delivered.
""",
        """
with_deliveries = orders.merge(deliveries, on="order_id", how="inner")

print("Rows:", len(with_deliveries))
with_deliveries.groupby("courier").size()
""",
    ),

    # Unit 2 ----------------------------------------------------------------
    *unit(
        2, "Left join: keep my whole table",
        """
An inner join **drops** rows without a match, and it doesn't tell you. If you
want to keep all your orders, you need a left join.
""",
        [
            *problem(
                md("Total January revenue, before and after the join in Unit 1:"),
                code("""
print("Before the join:", orders["total"].sum(), "in", len(orders), "orders")
print("After the join: ", inner["total"].sum(), "in", len(inner), "orders")
"""),
                md("""
We lost **250,000 so'm** and saw no error! Order 105 belongs to customer `C9`, who is not in `customers`. No match, so the inner join dropped it.
"""),
            ),
            md("""
`how="left"` keeps **every row of the left table** (the one before `.merge`).
Where there is no match, the new columns are `NaN`:
"""),
            code("""
left = orders.merge(customers, on="customer_id", how="left")
left
"""),
            code("""
print("After the left join:", left["total"].sum(), "in", len(left), "orders")
"""),
            md("""
Order 105 is back, with `NaN` for the name and city. That is honest: we have
the money, but we don't know the customer.

> **Good habit:** compare the number of rows and the total **before and
> after** every join.
"""),
        ],
        """
Join `orders` with `products`, but **keep every order**. Which order has no
product name? Check that the total is still 880,000.
""",
        """
all_orders = orders.merge(products, on="product_id", how="left")

print("Total:", all_orders["total"].sum())
all_orders[all_orders["product_name"].isna()]
""",
        """
Join `orders` with `deliveries`, keeping every order. Which orders have **no
courier**? Show only those rows.
""",
        """
order_status = orders.merge(deliveries, on="order_id", how="left")

order_status[order_status["courier"].isna()]
# Orders 103, 106 and 108 have no delivery yet.
""",
    ),

    # Unit 3 ----------------------------------------------------------------
    *unit(
        3, "Right join: keep the other whole table",
        """
Sometimes the interesting rows are the missing ones in the **other** table:
customers who never bought, products nobody wants.
""",
        [
            *problem(
                md("""
Which customers did **not** order in January? We want to send them a coupon.
Let's look in our left join:
"""),
                code("""
print(left["customer_name"].unique())
"""),
                md("""
Timur and Zarina are not here at all! A left join keeps every **order**. They have no orders, so they never appear.
"""),
            ),
            md("""
`how="right"` keeps **every row of the right table** (the one inside
`.merge(...)`):
"""),
            code("""
right = orders.merge(customers, on="customer_id", how="right")
right
"""),
            md("Customers without an order have `NaN` in the order columns:"),
            code("""
right.loc[right["order_id"].isna(), ["customer_id", "customer_name", "city"]]
"""),
            md("""
Now order 105 is gone, because `C9` is not in the right table.

*Why `101.0`?* A column of whole numbers can't hold `NaN`, so pandas turns it
into decimals. The IDs are still the same.

**Left or right?** A right join is a left join with the tables swapped.
`customers.merge(orders, on="customer_id", how="left")` keeps the same rows.
Many people only use `left` and put the table they want to keep first.
"""),
        ],
        """
Which **products** were not sold in January? Use a right join of `orders`
and `products`.
""",
        """
product_sales = orders.merge(products, on="product_id", how="right")

product_sales.loc[product_sales["order_id"].isna(), ["product_id", "product_name"]]
""",
        """
Keep **every delivery** with a right join of `orders` and `deliveries`. One
delivery has no order in our table. Which one? What could be the reason?
Answer in a comment.
""",
        """
delivery_check = orders.merge(deliveries, on="order_id", how="right")

delivery_check[delivery_check["total"].isna()]
# Delivery 120. Maybe the order is from another month, or the ID is wrong.
# order_id is the key, so it is filled in. We look at total instead.
""",
    ),

    # Unit 4 ----------------------------------------------------------------
    *unit(
        4, "Outer join: keep everything",
        """
When you check if two tables fit together, you want to see **all** the
problems: rows missing on the left *and* rows missing on the right.
""",
        [
            *problem(
                md("Is order 105 in the result? Is Timur?"),
                code("""
print("left join:   order 105:", 105 in left["order_id"].values,
      "| Timur:", "Timur" in left["customer_name"].values)
print("right join:  order 105:", 105 in right["order_id"].values,
      "| Timur:", "Timur" in right["customer_name"].values)
"""),
                md("""
Each join hides one of the two problems. If you only look at one, you think the rest is fine.
"""),
            ),
            md("""
`how="outer"` keeps every row from **both** tables. `indicator=True` adds a
column `_merge` that says where each row came from:
"""),
            code("""
outer = orders.merge(customers, on="customer_id", how="outer", indicator=True)
outer
"""),
            code("""
outer["_merge"].value_counts()
"""),
            md("""
- `both`: there was a match
- `left_only`: an order without a customer
- `right_only`: a customer without an order

Show only the rows with a problem:
"""),
            code("""
outer.loc[outer["_merge"] != "both", ["order_id", "customer_id", "customer_name", "_merge"]]
"""),
        ],
        """
Check `orders` against `products` with an outer join and `indicator=True`.
Show only the rows that did not match. What is wrong with each one?
""",
        """
product_check = orders.merge(products, on="product_id", how="outer", indicator=True)

product_check.loc[
    product_check["_merge"] != "both",
    ["order_id", "product_id", "product_name", "_merge"]
]
# P5 and P6 were not sold. Order 106 has a product that isn't in our list.
""",
        """
Check `orders` against `deliveries` the same way. How many rows are `both`,
`left_only` and `right_only`? Explain each number in a comment.
""",
        """
full_check = orders.merge(deliveries, on="order_id", how="outer", indicator=True)

full_check["_merge"].value_counts()
# both 5: delivered orders
# left_only 3: orders without a delivery
# right_only 1: a delivery without an order
""",
    ),

    md("""
### Quick check: which join?

`orders` has 8 rows, `customers` has 6.

| Join | Keeps | Rows | Order 105? | Timur and Zarina? |
|---|---|---|---|---|
| `inner` | only matches | 7 | no | no |
| `left` | every order | 8 | **yes** | no |
| `right` | every customer | 9 | no | **yes** |
| `outer` | everything | 10 | **yes** | **yes** |

**Not sure? Start with `left`,** with your main table first. You won't lose
its rows.

If you don't write `how=`, pandas uses `inner`.
"""),

    md("---\n# Part B — Cross joins, traps and append"),

    # Unit 5 ----------------------------------------------------------------
    *unit(
        5, "Cross join: every combination",
        """
Sometimes there is nothing to match. You want **every** combination: each
color in each size, each courier on each day.
""",
        [
            *problem(
                md("A T-shirt comes in 3 colors and 4 sizes. Make a list of all the T-shirts:"),
                code("""
colors = pd.DataFrame({"color": ["black", "white", "blue"]})
sizes = pd.DataFrame({"size": ["S", "M", "L", "XL"]})
"""),
                fails("""
colors.merge(sizes)
"""),
                md("""
`No common columns`: there is no key, so pandas doesn't know what to match.
"""),
            ),
            md("`how=\"cross\"` needs no key. It pairs **every** row with **every** row:"),
            code("""
tshirts = colors.merge(sizes, how="cross")
print(len(colors), "x", len(sizes), "=", len(tshirts))
tshirts
"""),
            md("""
⚠️ The row counts are **multiplied**. Two tables with 10,000 rows each would
give 100 million rows. Only use a cross join on small tables.
"""),
        ],
        """
Three couriers work Monday to Friday. Make a table with every courier on
every day. How many rows do you expect? Say it before you run it.
""",
        """
couriers = pd.DataFrame({"courier": ["Bek", "Sardor", "Olim"]})
days = pd.DataFrame({"day": ["Mon", "Tue", "Wed", "Thu", "Fri"]})

shifts = couriers.merge(days, how="cross")
print(len(shifts))  # 3 x 5 = 15
shifts.head(6)
""",
        """
The shop wants a sales target for **every product in every city**. Make a
table `cities` with Tashkent, Samarkand and Bukhara, and combine it with
`products`. How many rows do you expect?
""",
        """
cities = pd.DataFrame({"city": ["Tashkent", "Samarkand", "Bukhara"]})

targets = products.merge(cities, how="cross")
print(len(targets))  # 6 x 3 = 18
targets.head(6)
""",
    ),

    # Unit 6 ----------------------------------------------------------------
    *unit(
        6, "When a join creates extra rows",
        """
A left join never *loses* your rows. But it can **repeat** them, and then
your totals are too high. This is the most common mistake with joins.
""",
        [
            *problem(
                md("We get a newer customer list. Same left join as in Unit 2:"),
                code("""
customers_updated = pd.read_csv("../../data/shop/customers_updated.csv")

wrong = orders.merge(customers_updated, on="customer_id", how="left")

print("Before:", len(orders), "orders,", orders["total"].sum())
print("After: ", len(wrong), "orders,", wrong["total"].sum())
"""),
                md("""
We have 8 orders. Where do 10 come from? And 370,000 so'm of extra money!
"""),
            ),
            md("Look at the orders that appear twice:"),
            code("""
wrong[wrong["order_id"].duplicated(keep=False)]
"""),
            md("""
Malika (`C2`) moved from Samarkand to Tashkent, and is now in the list
**twice**. Each of her orders matches both rows, so each order is repeated.

**Check the key before you join** (Lesson 2, Unit 1):
"""),
            code("""
customers_updated[customers_updated["customer_id"].duplicated(keep=False)]
"""),
            md("""
Keep one row per customer. The new address is the last one. `subset` says
which column to compare, and `keep="last"` keeps the last row:
"""),
            code("""
customers_fixed = customers_updated.drop_duplicates(subset="customer_id", keep="last")

fixed = orders.merge(customers_fixed, on="customer_id", how="left")
print("After: ", len(fixed), "orders,", fixed["total"].sum())
"""),
        ],
        """
`price_list` has two prices for one product. Find it. Keep the **last**
(newest) price, then left join it to `orders`. Check the number of rows.
""",
        """
price_list = pd.read_csv("../../data/shop/price_list.csv")
print(price_list[price_list["product_id"].duplicated(keep=False)])

prices = price_list.drop_duplicates(subset="product_id", keep="last")
with_price = orders.merge(prices, on="product_id", how="left")

print("Rows:", len(with_price))  # still 8
""",
        """
`delivery_log` has a row for every delivery **attempt**. Left join it to
`orders` and count the rows. What went wrong? Fix it so that each order has
only its **last** attempt, and check the total.
""",
        """
delivery_log = pd.read_csv("../../data/shop/delivery_log.csv")
print("Too many rows:", len(orders.merge(delivery_log, on="order_id", how="left")))
# Orders 104 and 107 have two attempts, so they appear twice.

last_attempt = delivery_log.drop_duplicates(subset="order_id", keep="last")
result = orders.merge(last_attempt, on="order_id", how="left")
print("Rows:", len(result), "| Total:", result["total"].sum())
""",
    ),

    # Unit 7 ----------------------------------------------------------------
    *unit(
        7, "Append: more rows with `concat`",
        """
February's orders are in a new file. The columns are the same, there are just
**more rows**. We don't match anything. We put one table **under** the other.
""",
        [
            *problem(
                md("""
Python lists have `.append()`, and many old tutorials use it for tables too:
"""),
                code("""
orders_feb = pd.read_csv("../../data/shop/orders_feb.csv")
orders_feb
"""),
                fails("""
orders.append(orders_feb)
"""),
                md("""
`DataFrame.append` was **removed** in pandas 2.0. If you find it in an old tutorial or an AI answer, it no longer works.
"""),
            ),
            md("""
Use `pd.concat` with a **list** of tables:
"""),
            code("""
both_months = pd.concat([orders, orders_feb])
both_months
"""),
            md("""
Look at the index: 0–7, and then 0–4 **again**. Do you remember Lesson 3?
"Row 0" now means two rows:
"""),
            code("""
both_months.loc[0]
"""),
            md("`ignore_index=True` gives fresh labels, like `reset_index(drop=True)`:"),
            code("""
both_months = pd.concat([orders, orders_feb], ignore_index=True)

print(len(orders), "+", len(orders_feb), "=", len(both_months))
both_months.tail(3)
"""),
        ],
        """
Two new customers joined in February (`customers_feb.csv`). Add them to
`customers` as `all_customers`. How many customers are there now?
""",
        """
customers_feb = pd.read_csv("../../data/shop/customers_feb.csv")

all_customers = pd.concat([customers, customers_feb], ignore_index=True)
print(len(all_customers))  # 6 + 2 = 8
all_customers
""",
        """
Append `deliveries_feb.csv` to `deliveries`. Check the number of rows. Then
count: which **courier** made the most deliveries in the two months?
""",
        """
deliveries_feb = pd.read_csv("../../data/shop/deliveries_feb.csv")

all_deliveries = pd.concat([deliveries, deliveries_feb], ignore_index=True)
print(len(all_deliveries))  # 6 + 4 = 10

all_deliveries.groupby("courier").size().sort_values(ascending=False)
""",
    ),

    # Unit 8 ----------------------------------------------------------------
    *unit(
        8, "Append when column names differ",
        """
`concat` puts columns with the **same name** under each other. If a name is
even a little different, you get a new column, and no error.
""",
        [
            *problem(
                md("Now add March, and calculate the revenue:"),
                code("""
orders_mar = pd.read_csv("../../data/shop/orders_mar.csv")

wrong = pd.concat([orders, orders_feb, orders_mar], ignore_index=True)
print("Orders: ", len(wrong))
print("Revenue:", wrong["total"].sum())
"""),
                md("""
17 orders is right. But the revenue is only January and February. **March earned nothing?**
"""),
            ),
            code("""
wrong.tail(6)
"""),
            md("""
The March file says `Total`, not `total`. Pandas thinks these are two
different columns, and fills the gaps with `NaN`. `sum()` skips `NaN`, so the
March money disappears.

Rename the column **before** you append. `{"old name": "new name"}`:
"""),
            code("""
orders_mar = orders_mar.rename(columns={"Total": "total"})

all_orders_q1 = pd.concat([orders, orders_feb, orders_mar], ignore_index=True)
print("Orders: ", len(all_orders_q1))
print("Revenue:", all_orders_q1["total"].sum())
"""),
            md("""
> **Good habit:** after an append, check the number of columns and
> `.isna().sum()`. New columns or new gaps mean the names didn't match.
"""),
        ],
        """
Append `customers`, `customers_feb.csv` and `customers_mar.csv` into one
table. First compare the column names. Fix them if you need to.
""",
        """
customers_feb = pd.read_csv("../../data/shop/customers_feb.csv")
customers_mar = pd.read_csv("../../data/shop/customers_mar.csv")
print(list(customers.columns))
print(list(customers_mar.columns))  # "City", not "city"

customers_mar = customers_mar.rename(columns={"City": "city"})
customers_q1 = pd.concat([customers, customers_feb, customers_mar], ignore_index=True)

print(customers_q1.isna().sum())
customers_q1
""",
        """
Do the same for the deliveries: `deliveries`, `deliveries_feb.csv` and
`deliveries_mar.csv`. The result must have **13 rows, 3 columns and no
missing values**.
""",
        """
deliveries_feb = pd.read_csv("../../data/shop/deliveries_feb.csv")
deliveries_mar = pd.read_csv("../../data/shop/deliveries_mar.csv")

deliveries_mar = deliveries_mar.rename(columns={"Courier": "courier"})
deliveries_q1 = pd.concat([deliveries, deliveries_feb, deliveries_mar], ignore_index=True)

print(deliveries_q1.shape)
print(deliveries_q1.isna().sum())
""",
    ),

    # Combine ---------------------------------------------------------------
    md("""
## Putting it together

> What is the **total revenue per city** for January to March? Orders with an
> unknown customer must stay in the result as `"Unknown"`.

1. You have `all_orders_q1` from Unit 8. Append the three customer files
   (fix the column name first).
2. Is every `customer_id` in the customer table only once?
3. Join, and keep every order.
4. Fill the missing cities with `"Unknown"`, then group.
5. Check: the total must still be **2,350,000**.
"""),
    exercise(STUDENT_STUB, """
# 1. Append
customers_feb = pd.read_csv("../../data/shop/customers_feb.csv")
customers_mar = pd.read_csv("../../data/shop/customers_mar.csv").rename(columns={"City": "city"})
customers_q1 = pd.concat([customers, customers_feb, customers_mar], ignore_index=True)

# 2. Check the key
print("Repeated customers:", customers_q1["customer_id"].duplicated().sum())

# 3. Join
report = all_orders_q1.merge(customers_q1, on="customer_id", how="left")

# 4. Fill and group
report["city"] = report["city"].fillna("Unknown")
city_revenue = report.groupby("city")["total"].sum().sort_values(ascending=False)

# 5. Check
print("Total:", city_revenue.sum())
city_revenue
"""),

    md("""
## Summary

| I want… | Use |
|---|---|
| only rows that match in both tables | `how="inner"` |
| to keep all rows of my main table | `how="left"` |
| to keep all rows of the other table | `how="right"` |
| to keep everything and see what doesn't match | `how="outer", indicator=True` |
| every combination | `how="cross"` |
| to put tables with the same columns under each other | `pd.concat([...], ignore_index=True)` |

**Three checks, every time**

1. **Before a join:** is the key repeated in the other table? (`.duplicated()`)
2. **After a join:** are the row count and the total what you expect?
3. **After an append:** do you have new columns or new `NaN`s?

**Good to know:** if the key has a different name in each table, use
`left_on="customer_id", right_on="id"` instead of `on=`.
"""),
]


if __name__ == "__main__":
    build_pair(CELLS, "lesson5_joins_append")
