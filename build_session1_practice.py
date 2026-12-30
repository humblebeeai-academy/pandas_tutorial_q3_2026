"""Build the Session 1 practice-exercise notebooks.

Run:  python build_session1_practice.py
Output:
  notebooks/lesson001_session1/session1_practice_participant.ipynb   (tasks left blank)
  notebooks/lesson001_session1/session1_practice_instructor.ipynb    (tasks filled in)

One end-to-end exercise on a new dataset (data/food_delivery_orders.csv) that
reuses everything in Session 1 up to and including section 10:
inspection -> selecting & filtering -> cleaning text -> missing values.
It uses no technique introduced after section 10 (no de-duplication, type
conversion, derived columns or groupby), so it works as homework or a
second lab right after the first half of Session 1.
"""

from nb_helpers import STUB, build_pair, code, exercise, md

CELLS = [
    # Intro -----------------------------------------------------------------
    md("""
# Session 1 — Practice Exercise: Food Delivery Orders

This exercise practises **Session 1, sections 3–10** on a dataset you haven't
seen before:

| Session 1 section | Used in |
|---|---|
| 3–4 · Importing & initial inspection (Exercise 1) | Task 1 |
| 6 · Selecting & filtering (Exercise 2) | Tasks 2, 4, 6 |
| 8 · Cleaning text columns (Exercise 3) | Task 3 |
| 10 · Missing values | Task 5 |

Everything you need was covered in those sections. Work top to bottom: later
tasks depend on earlier ones.
"""),

    md("""
## The scenario

You've just joined the analytics team of a food-delivery app operating in five
Uzbek cities. Your manager sends you the raw export from last month and two
questions:

1. **How many delivered orders in Tashkent were worth more than 200,000 so'm?**
2. **What is our average customer rating?**

Sounds like five minutes of work. Let's see.
"""),

    md("""
## Dataset

`data/food_delivery_orders.csv` — one row per delivery order, 300 rows.
Money is in Uzbek so'm (UZS).

| column | meaning |
|---|---|
| `delivery_id` | unique order ID |
| `order_date` | date the order was placed (`YYYY-MM-DD`) |
| `customer_name` | who ordered |
| `city` | delivery city |
| `restaurant` | restaurant that cooked the order |
| `cuisine` | type of food |
| `items` | number of dishes in the order |
| `order_value` | food total in so'm, before fees and tip |
| `delivery_fee` | fee charged; **empty means a free-delivery promo** |
| `tip` | tip for the courier; **empty means no tip** |
| `rating` | customer rating 1–5; **empty means the customer didn't rate** |
| `payment_method` | Cash / Card / Payme / Click |
| `status` | Delivered / Cancelled / Refunded |

**Before writing code, think about:**
1. What does one row represent?
2. Three columns have empty values with a *known business meaning*. Should
   they all be treated the same way?
3. The cities are Tashkent, Samarkand, Bukhara, Namangan and Andijan. Uzbek
   spells some of them differently (Toshkent, Samarqand, Buxoro, Andijon).
   What could that do to a filter like `df["city"] == "Tashkent"`?
"""),

    code("""
import pandas as pd

df = pd.read_csv("../../data/food_delivery_orders.csv")
df.head()
"""),

    # Task 1 ----------------------------------------------------------------
    md("""
## Task 1 — Inspect the data  *(sections 3–4, Exercise 1)*

1. How many rows and columns are there?
2. Which columns have missing values, and how many in each?
3. There are only **5** real cities. How many *distinct* values does the
   `city` column contain right now?
4. What are the unique values in `status`?
5. Which **three cuisines** appear most often, according to `value_counts()`?
   Does that answer look trustworthy?
"""),
    exercise(
        "# 1. Shape\n\n# 2. Missing values per column\n\n"
        "# 3. Distinct city values\n\n# 4. Unique status values\n\n"
        "# 5. Top three cuisines\n" + STUB,
        """
# 1. Shape
print("Shape:", df.shape)

# 2. Missing values per column (only the columns that have some)
missing = df.isna().sum()
print(missing[missing > 0])

# 3. Distinct city values (5 real cities, many spellings)
print("Distinct city values:", df["city"].nunique())

# 4. Unique status values
print("Status values:", df["status"].unique())

# 5. Top three cuisines. Not trustworthy yet: "Uzbek", "uzbek", "UZBEK" and
#    "Uzbek " are counted as four separate cuisines.
df["cuisine"].value_counts().head(3)
""",
    ),

    # Task 2 ----------------------------------------------------------------
    md("""
## Task 2 — A first attempt at the manager's question  *(section 6, Exercise 2)*

Work on the raw data for now.

1. Find **delivered** orders (`status == "Delivered"`) in **Tashkent**
   (`city == "Tashkent"`) with `order_value` **greater than 200,000**. Store
   the result in `big_tashkent_raw` and print how many rows it has.
2. From that result, keep only `delivery_id`, `customer_name`, `restaurant`,
   `order_value`, sorted from most to least expensive.
3. Show the **ten most expensive orders** in the whole dataset.
4. Find orders with **5 or more items** paid with **Payme**
   (`payment_method == "Payme"`). Store the row count in `payme_big_raw`.

Write down the counts. You'll compare them in Task 4.
"""),
    exercise(
        "# 1. Delivered Tashkent orders over 200,000\nbig_tashkent_raw =\n\n"
        "# 2. Selected columns, sorted\n\n# 3. Ten most expensive orders\n\n"
        "# 4. 5+ items paid with Payme\npayme_big_raw =\n" + STUB,
        """
# 1. Delivered Tashkent orders over 200,000
big_tashkent_raw = df[
    (df["status"] == "Delivered")
    & (df["city"] == "Tashkent")
    & (df["order_value"] > 200_000)
]
print("Big delivered Tashkent orders (raw):", len(big_tashkent_raw))

# 2. Selected columns, sorted
print(
    big_tashkent_raw[["delivery_id", "customer_name", "restaurant", "order_value"]]
    .sort_values("order_value", ascending=False)
)

# 3. Ten most expensive orders overall
print(df.sort_values("order_value", ascending=False).head(10))

# 4. 5+ items paid with Payme
payme_big_raw = len(df[(df["items"] >= 5) & (df["payment_method"] == "Payme")])
print("5+ item Payme orders (raw):", payme_big_raw)
""",
    ),
    md("""
> **Pause:** Look back at Task 1. Your filter matched `"Tashkent"` and
> `"Delivered"` exactly. How many spellings of each did you see? How many
> rows do you think your filter **silently skipped**?
"""),

    # Task 3 ----------------------------------------------------------------
    md("""
## Task 3 — Clean the text columns  *(section 8, Exercise 3)*

1. Strip whitespace and convert to **title case**: `city`, `cuisine`,
   `customer_name`.
2. Strip whitespace and convert to **lower case**: `status`,
   `payment_method`.
3. `.str.title()` turns `"toshkent"` into `"Toshkent"`, but it's still not
   `"Tashkent"`. Build a `city_mapping` dictionary that maps the Uzbek
   spellings to the English ones and apply it with `.replace()`.
4. Do the same for `status` with a `status_mapping`. Look at the unique
   values first: there are typos and alternative spellings. The final values
   should be exactly `delivered`, `cancelled`, `refunded`.
5. Check your work with `value_counts(dropna=False)` on `city`, `cuisine`,
   `status` and `payment_method`.
"""),
    exercise(
        "# 1. Title-case columns\n\n# 2. Lower-case columns\n\n"
        "# 3. City spellings\ncity_mapping = {\n\n}\n\n"
        "# 4. Status spellings\nstatus_mapping = {\n\n}\n\n"
        "# 5. Check\n" + STUB,
        """
# 1. Title-case columns
df["city"] = df["city"].str.strip().str.title()
df["cuisine"] = df["cuisine"].str.strip().str.title()
df["customer_name"] = df["customer_name"].str.strip().str.title()

# 2. Lower-case columns
df["status"] = df["status"].str.strip().str.lower()
df["payment_method"] = df["payment_method"].str.strip().str.lower()

# 3. City spellings that survive title-casing
city_mapping = {
    "Toshkent": "Tashkent",
    "Samarqand": "Samarkand",
    "Buxoro": "Bukhara",
    "Andijon": "Andijan",
}
df["city"] = df["city"].replace(city_mapping)

# 4. Status typos and alternative spellings
status_mapping = {
    "delivered": "delivered",
    "delivred": "delivered",
    "cancelled": "cancelled",
    "canceled": "cancelled",
    "refunded": "refunded",
    "refund": "refunded",
}
df["status"] = df["status"].replace(status_mapping)

# 5. Check
for col in ["city", "cuisine", "status", "payment_method"]:
    print(df[col].value_counts(dropna=False), "\\n")
""",
    ),
    md("**Check your work.** Run this cell. If it prints ✅, your cleaning is complete."),
    code("""
assert set(df["city"].dropna()) == {"Tashkent", "Samarkand", "Bukhara", "Namangan", "Andijan"}, df["city"].unique()
assert set(df["cuisine"]) == {"Uzbek", "Fast Food", "Korean", "Turkish", "Italian"}, df["cuisine"].unique()
assert set(df["status"]) == {"delivered", "cancelled", "refunded"}, df["status"].unique()
assert set(df["payment_method"]) == {"cash", "card", "payme", "click"}, df["payment_method"].unique()
assert (df["customer_name"].dropna() == df["customer_name"].dropna().str.strip().str.title()).all()
print("✅ Text columns are clean")
"""),

    # Task 4 ----------------------------------------------------------------
    md("""
## Task 4 — Answer the manager again  *(section 6, on clean data)*

1. Re-run the Task 2 filter (delivered, Tashkent, `order_value > 200_000`)
   using the **clean** values. Store it in `big_tashkent_clean`.
2. Re-run the 5+ items / Payme filter. Store the row count in
   `payme_big_clean`.
3. Print both counts next to the raw counts from Task 2. How many orders did
   the first attempt miss, and **what percentage of the real answer** is
   that?
"""),
    exercise(
        "# 1. Clean Tashkent filter\nbig_tashkent_clean =\n\n"
        "# 2. Clean Payme filter\npayme_big_clean =\n\n"
        "# 3. Compare\n" + STUB,
        """
# 1. Clean Tashkent filter
big_tashkent_clean = df[
    (df["status"] == "delivered")
    & (df["city"] == "Tashkent")
    & (df["order_value"] > 200_000)
]

# 2. Clean Payme filter
payme_big_clean = len(df[(df["items"] >= 5) & (df["payment_method"] == "payme")])

# 3. Compare
raw, clean = len(big_tashkent_raw), len(big_tashkent_clean)
print(f"Big Tashkent orders: raw={raw}, clean={clean}, "
      f"missed={clean - raw} ({(clean - raw) / clean:.0%} of the real answer)")
print(f"5+ item Payme orders: raw={payme_big_raw}, clean={payme_big_clean}, "
      f"missed={payme_big_clean - payme_big_raw}")
""",
    ),

    # Task 5 ----------------------------------------------------------------
    md("""
## Task 5 — Missing values  *(section 10)*

Missing doesn't always mean the same thing. Use the data dictionary at the top.

1. Count the missing values in each column (after Task 3).
2. Fill each column with the right value, or decide **not** to fill it:

   | column | what an empty cell means | your decision |
   |---|---|---|
   | `delivery_fee` | free-delivery promo | ? |
   | `tip` | no tip | ? |
   | `city` | genuinely unknown | ? |
   | `customer_name` | genuinely unknown | ? |
   | `rating` | customer didn't rate | ? |

3. Your manager's second question: **what is the average rating?** Calculate
   it with `df["rating"].mean()`. Then calculate what it *would* have been if
   someone had filled the missing ratings with `0`
   (`df["rating"].fillna(0).mean()`). Which number would you report, and why?
"""),
    exercise(
        "# 1. Missing values per column\n\n# 2. Fill (or don't)\n\n"
        "# 3. Average rating: right vs wrong\n" + STUB,
        """
# 1. Missing values per column
print(df.isna().sum())

# 2. Fill (or don't)
df["delivery_fee"] = df["delivery_fee"].fillna(0)        # promo -> fee was 0
df["tip"] = df["tip"].fillna(0)                          # no tip -> 0
df["city"] = df["city"].fillna("Unknown")                # explicit placeholder
df["customer_name"] = df["customer_name"].fillna("Unknown Customer")
# rating: leave as NaN. "Didn't rate" is not a score of 0. Pandas skips NaN
# in .mean(), which is exactly what we want.

# 3. Average rating: right vs wrong
print(f"Average rating (NaN skipped):  {df['rating'].mean():.2f}")
print(f"Average rating (NaN filled 0): {df['rating'].fillna(0).mean():.2f}")
# Report the first one. Filling with 0 turns "no answer" into the worst
# possible score and drags the average down by more than a full star.
""",
    ),
    md("**Check your work.**"),
    code("""
remaining = df.isna().sum()
assert list(remaining[remaining > 0].index) == ["rating"], remaining[remaining > 0]
assert (df["delivery_fee"] >= 0).all() and (df["tip"] >= 0).all()
print("✅ Only `rating` still has missing values, on purpose")
"""),

    # Task 6 ----------------------------------------------------------------
    md("""
## Task 6 — Final challenge

> Your manager now wants the **five highest-value delivered orders from
> Samarkand that were paid with Payme**, showing `delivery_id`,
> `customer_name`, `restaurant`, `cuisine`, `order_value` and `rating`.

Combine everything: filter → select columns → sort → `head()`.

*Bonus:* do the same for orders where the customer **didn't leave a rating**.
Which method from Task 1 finds missing values?
"""),
    exercise(
        STUB,
        """
top_samarkand_payme = (
    df[
        (df["status"] == "delivered")
        & (df["city"] == "Samarkand")
        & (df["payment_method"] == "payme")
    ]
    [["delivery_id", "customer_name", "restaurant", "cuisine", "order_value", "rating"]]
    .sort_values("order_value", ascending=False)
    .head(5)
)
print(top_samarkand_payme)

# Bonus: highest-value delivered Samarkand Payme orders with no rating
print(
    df[
        (df["status"] == "delivered")
        & (df["city"] == "Samarkand")
        & (df["payment_method"] == "payme")
        & (df["rating"].isna())
    ]
    [["delivery_id", "customer_name", "restaurant", "order_value"]]
    .sort_values("order_value", ascending=False)
    .head(5)
)
""",
    ),

    # Wrap-up ---------------------------------------------------------------
    md("""
## Wrap-up

Answer in a sentence or two each:

1. Your first answer to the manager in Task 2 was wrong. If you hadn't
   inspected the data first, **would you have noticed?**
2. Why couldn't `.str.title()` alone fix the city column?
3. Why is filling `tip` with 0 correct, but filling `rating` with 0 wrong?

**Takeaway:** the code in Task 2 and Task 4 is almost identical. What changed
the answer was the cleaning in between. Clean first, then analyse.
"""),
]


if __name__ == "__main__":
    build_pair(CELLS, "session1_practice")
