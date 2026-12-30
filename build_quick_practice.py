"""Build the 15-minute practice notebooks (inspection -> duplicates).

Run:  python build_quick_practice.py
Output:
  notebooks/quick_practice/quick_practice_15min_participant.ipynb
  notebooks/quick_practice/quick_practice_15min_instructor.ipynb

Five short tasks on data/cinema_bookings.csv. Uses only what was taught up to
Lesson 2, Unit 2 (Session 1, sections 3-11).
"""

from nb_helpers import STUDENT_STUB, build_pair, code, exercise, md

CELLS = [
    md("""
# 15-Minute Practice — Cinema Bookings

A small, messy file from a cinema chain. **One row = one booking.** Money is
in so'm.

| Task | Minutes |
|---|---|
| 1 · Look at the data | 2 |
| 2 · Clean the text | 3 |
| 3 · Fill the missing values | 3 |
| 4 · Remove the duplicates | 4 |
| 5 · Answer the question | 3 |

Do the tasks in order. Stuck for more than a minute? Use the hint.

**Columns:** `booking_id` (should be unique), `customer_name`, `city`, `genre`,
`tickets`, `ticket_total`, `snacks` (empty = bought no snacks), `status`
(paid / cancelled).
"""),
    code("""
import pandas as pd

df = pd.read_csv("../../data/cinema_bookings.csv")
df.head()
"""),

    md("""
## Task 1 — Look at the data (2 min)

1. How many rows and columns are there?
2. How many values are missing in each column?
3. Which spellings appear in `city`?

*Hint:* `.shape`, `.isna().sum()`, `.value_counts(dropna=False)`
"""),
    exercise(STUDENT_STUB, """
print(df.shape)
print(df.isna().sum())
df["city"].value_counts(dropna=False)
"""),

    md("""
## Task 2 — Clean the text (3 min)

1. `customer_name` and `city`: remove extra spaces, make **title case**.
2. `status`: remove extra spaces, make **lower case**.
3. `status` still has two spellings of "cancelled". Turn `"canceled"` into
   `"cancelled"`.

*Hint:* `.str.strip()`, `.str.title()`, `.str.lower()`, `.replace({"old": "new"})`
"""),
    exercise(STUDENT_STUB, """
df["customer_name"] = df["customer_name"].str.strip().str.title()
df["city"] = df["city"].str.strip().str.title()
df["status"] = df["status"].str.strip().str.lower()
df["status"] = df["status"].replace({"canceled": "cancelled"})

print(df["city"].value_counts(dropna=False))
print(df["status"].value_counts())
"""),

    md("""
## Task 3 — Fill the missing values (3 min)

1. An empty `snacks` means the customer bought none. Fill it with the right
   number.
2. An empty `city` is really unknown. Fill it with `"Unknown"`.
3. Check that nothing is missing any more.

*Hint:* `.fillna(...)`
"""),
    exercise(STUDENT_STUB, """
df["snacks"] = df["snacks"].fillna(0)
df["city"] = df["city"].fillna("Unknown")

df.isna().sum()
"""),

    md("""
## Task 4 — Remove the duplicates (4 min)

1. How many rows are **exact copies** of another row?
2. Remove them. How many rows are left?
3. Some `booking_id`s still appear twice. Show those rows sorted by
   `booking_id`. What is different between them? Should we delete them?
   Answer in a comment.

*Hint:* `.duplicated()`, `.drop_duplicates()`, `.duplicated(keep=False)`
"""),
    exercise(STUDENT_STUB, """
print("Exact copies:", df.duplicated().sum())

df = df.drop_duplicates()
print("Rows left:", len(df))

df[df["booking_id"].duplicated(keep=False)].sort_values("booking_id")
# Same ID, but a different number of tickets and a different total. We can't
# tell which row is right, so we ask someone instead of deleting.
"""),

    md("""
## Task 5 — Answer the question (3 min)

> Show the **five most expensive paid bookings in Tashkent**, with
> `booking_id`, `customer_name`, `tickets` and `ticket_total`.

*Hint:* filter with `&` → choose columns → `.sort_values(..., ascending=False)` → `.head(5)`
"""),
    exercise(STUDENT_STUB, """
paid_tashkent = df[(df["status"] == "paid") & (df["city"] == "Tashkent")]

(
    paid_tashkent[["booking_id", "customer_name", "tickets", "ticket_total"]]
    .sort_values("ticket_total", ascending=False)
    .head(5)
)
"""),

    md("""
## Check yourself

Run this cell when you finish.
"""),
    code("""
checks = {
    "Task 2: city is clean": set(df["city"].dropna()) <= {"Tashkent", "Samarkand", "Bukhara", "Unknown"},
    "Task 2: status is clean": set(df["status"]) == {"paid", "cancelled"},
    "Task 3: nothing is missing": df.isna().sum().sum() == 0,
    "Task 4: exact copies removed": len(df) == 83,
}
for task, passed in checks.items():
    print("✅" if passed else "❌", task)
"""),
]


if __name__ == "__main__":
    build_pair(CELLS, "quick_practice_15min")
