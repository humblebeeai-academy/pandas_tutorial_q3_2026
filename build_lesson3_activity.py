"""Build the Lesson 3 in-class activity notebooks (.iloc, .loc, groupby).

Run:  python build_lesson3_activity.py
Output:
  notebooks/lesson003_loc_iloc_groupby/lesson3_activity_participant.ipynb
  notebooks/lesson003_loc_iloc_groupby/lesson3_activity_instructor.ipynb

A 20-25 minute pair activity on data/coffee_shop_orders.csv. Uses only what
Lesson 3 taught. Given cells never depend on student answers, so the
participant notebook runs top to bottom with the answers left blank.
"""

from nb_helpers import STUDENT_STUB, build_pair, code, exercise, md

FIX_STUB = "# 🐞 Write the fixed version here."

CELLS = [
    md("""
# In-Class Activity — The Broken Till

A coffee shop chain in Tashkent is losing money on **refunds**. The manager
thinks **one till** (cash register) is broken. Find it!

**Work in pairs.** One person types, the other reads the task and checks the
code. **Swap after every round.**

| Round | Tool | Minutes |
|---|---|---|
| Start | Meet the data | 2 |
| 1 · Look around | `.iloc[]` | 5 |
| 2 · Find the refunds | `.loc[]` | 6 |
| 3 · Compare the tills | `groupby()` | 6 |
| 4 · Close the case | all three | 5 |

That is **24 minutes** in total. Stuck past a task's time? Ask, and move on.

Rounds 1–3 each have one 🐞 **bug**: code that runs without an error but gives a
**wrong answer**. Say *why* it's wrong before you fix it.

**One row = one order.** `total` is in so'm. `status` is `paid` or `refunded`.
The data is already clean.
"""),
    code("""
import pandas as pd

df = pd.read_csv("../../data/coffee_shop_orders.csv")
print(df.shape)
df.head()
"""),

    # Round 1 ---------------------------------------------------------------
    md("""
---
## Round 1 — Look around with `.iloc[]` (5 min)

### 1A · Look at two pieces of the table (2 min)

1. Show the rows at positions **50 to 54**, with only the **first 5 columns**.
2. Show the **last 3 rows**, with all the columns.

*Hint:* `df.iloc[rows, columns]`. The end of a slice is not included.
"""),
    exercise(STUDENT_STUB, """
print(df.iloc[50:55, :5])
df.iloc[-3:]
"""),
    md("""
### 1B · 🐞 Fix the bug (3 min)

A colleague wants the **biggest order**. They say it is this one:
"""),
    code("""
by_total = df.sort_values("total", ascending=False)

by_total.loc[0]
"""),
    md("""
Is that really the biggest order? Check with `by_total.head()`. What did
`.loc[0]` find? Save the correct row as `biggest`.
"""),
    exercise(FIX_STUB, """
# .loc[0] finds the row LABELLED 0. After sorting, that row isn't at the top.
# .iloc[0] finds the row at the top.
biggest = by_total.iloc[0]
biggest
"""),

    # Round 2 ---------------------------------------------------------------
    md("""
---
## Round 2 — Find the refunds with `.loc[]` (6 min)

🔄 **Swap roles!**

### 2A · Only the refunds (3 min)

Save the **refunded** orders as `refunds`, with only the columns `order_id`,
`till`, `time_of_day` and `total`. How many refunds are there?

*Hint:* `df.loc[condition, [columns]]`
"""),
    exercise(STUDENT_STUB, """
refunds = df.loc[
    df["status"] == "refunded",
    ["order_id", "till", "time_of_day", "total"]
]
print("Refunds:", len(refunds))
refunds.head()
"""),
    md("""
### 2B · 🐞 Fix the bug (3 min)

The manager wants to check every **refund of 100,000 so'm or more**. A
colleague tried to mark those orders with `"yes"`:
"""),
    code("""
df["to_check"] = "no"

big_refund = (df["status"] == "refunded") & (df["total"] >= 100_000)
df[big_refund]["to_check"] = "yes"

df["to_check"].value_counts()
"""),
    md("""
You may see a long warning (that's expected), but the code ran, and everything
is still `"no"`! Why did nothing change? Fix it, then count again.
"""),
    exercise(FIX_STUB, """
# df[big_refund] makes a copy, so only the copy was changed.
# .loc[rows, column] = value changes df itself.
df.loc[big_refund, "to_check"] = "yes"

df["to_check"].value_counts()
"""),

    # Round 3 ---------------------------------------------------------------
    md("""
---
## Round 3 — Compare the tills with `groupby()` (6 min)

🔄 **Swap roles!**

### 3A · 🐞 Fix the bug (3 min)

How many refunds does each till have? A colleague wrote:
"""),
    code("""
df.loc[df["status"] == "refunded"].groupby("till")["order_id"].sum()
"""),
    md("""
Thousands of refunds, in a table with 150 orders? What did this code add up?
Fix it and sort from most to fewest.
"""),
    exercise(FIX_STUB, """
# It added up the order ID numbers. .size() counts the rows.
df.loc[df["status"] == "refunded"].groupby("till").size().sort_values(ascending=False)
"""),
    md("""
### 3B · Follow the money (3 min)

Now find the **total money refunded** by each till, from highest to lowest.

Compare it with 3A. Is it the same till at the top? **Which till would you
report to the manager, and why?** Discuss it with your partner, then write
your answer in a comment.
"""),
    exercise(STUDENT_STUB, """
df.loc[df["status"] == "refunded"].groupby("till")["total"].sum().sort_values(ascending=False)
# Y1 has the most refunds (11), but they are small: 220,000 so'm in total.
# S2 has only 6 refunds, but they add up to 1,352,000 so'm.
# Report S2: it loses about six times more money.
"""),

    # Round 4 ---------------------------------------------------------------
    md("""
---
## Round 4 — Close the case (5 min)

🔄 **Swap roles!**

1. Save all the refunds from **the till that loses the most money** as
   `evidence`, with the columns `order_id`, `time_of_day`, `drink`, `cups` and
   `total`. Sort by `total` from highest to lowest.
2. The report needs row numbers 0, 1, 2… Reset the index.
3. Look at the table. What do these refunds have **in common**?
4. Write **one sentence** to the manager: which till, how much money, and when
   it happens.
"""),
    exercise(STUDENT_STUB, """
evidence = df.loc[
    (df["status"] == "refunded") & (df["till"] == "S2"),
    ["order_id", "time_of_day", "drink", "cups", "total"]
].sort_values("total", ascending=False).reset_index(drop=True)
evidence
# In common: all in the evening, all big orders (7 to 10 cups).
#
# "Please check till S2 in Sergeli: it refunded 1,352,000 so'm in 6 big
# orders, all in the evening."
#
# The data shows WHERE to look. It doesn't prove why it happens.
"""),

    md("""
## Check yourself

Run this cell when you finish.
"""),
    code("""
answers = globals()  # everything you have created so far

checks = {
    "1B: biggest order": "biggest" in answers and answers["biggest"]["total"] == df["total"].max(),
    "2A: refunds": "refunds" in answers and answers["refunds"].shape == (28, 4),
    "2B: orders to check": (df["to_check"] == "yes").sum() == 7,
    "4: evidence": "evidence" in answers and list(answers["evidence"].index) == list(range(6)),
}
for task, passed in checks.items():
    print("✅" if passed else "❌", task)
"""),

    md("""
---
## ⭐ Finished early?

1. Which **branch** earns the most from **paid** orders?
2. Which **drink** sells the most **cups** in paid orders? Is it also the drink
   that earns the most money?
"""),
    exercise(STUDENT_STUB, """
paid = df.loc[df["status"] == "paid"]

print(paid.groupby("branch")["total"].sum().sort_values(ascending=False))
print(paid.groupby("drink")["cups"].sum().sort_values(ascending=False))
print(paid.groupby("drink")["total"].sum().sort_values(ascending=False))
"""),
]


if __name__ == "__main__":
    build_pair(CELLS, "lesson3_activity")
