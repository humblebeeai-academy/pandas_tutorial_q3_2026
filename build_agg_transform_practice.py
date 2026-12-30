"""Build the 20-minute agg/transform practice notebooks.

Run:  python build_agg_transform_practice.py
Output:
  notebooks/lesson004_agg_transform/agg_transform_practice_20min_participant.ipynb
  notebooks/lesson004_agg_transform/agg_transform_practice_20min_instructor.ipynb

Five tasks on data/taxi_rides.csv. Uses only what Lesson 4 taught. Given
cells never depend on student answers, so the participant notebook runs top
to bottom with the answers left blank.
"""

from nb_helpers import STUDENT_STUB, build_pair, code, exercise, md

CELLS = [
    md("""
# 20-Minute Practice — The Strange Taxi Fares

A taxi company gets complaints: *"My ride was far too expensive!"* Your job is
to find the strange rides. **One row = one ride.** Fares are in so'm, and the
data is already clean.

| Task | From Lesson 4 | Minutes |
|---|---|---|
| Start | | 1 |
| 1 · Two columns at once | Unit 1 | 3 |
| 2 · A table for the manager | Unit 2 | 4 |
| 3 · The usual fare on every ride | Unit 3 | 4 |
| 4 · Find the strange rides | Unit 4 | 5 |
| 5 · `agg` or `transform`? | Unit 5 | 3 |

Stuck for more than a minute? Use the hint.

**Columns:** `ride_id`, `driver`, `district`, `car_class` (economy / comfort /
business), `km`, `fare`.
"""),
    code("""
import pandas as pd

df = pd.read_csv("../../data/taxi_rides.csv")
print(df.shape)
df.head()
"""),

    md("""
## Task 1 — Two columns at once (3 min)

What is the **total fare** for every combination of `district` and
`car_class`? Make it a normal table, sorted from highest to lowest.

Which combination earns the most?

*Hint:* `groupby([..., ...])` → `.sum()` → `.reset_index()` → `.sort_values()`
"""),
    exercise(STUDENT_STUB, """
(
    df.groupby(["district", "car_class"])["fare"].sum()
    .reset_index()
    .sort_values("fare", ascending=False)
)
# Business rides in Yunusobod: 1,184,000 so'm
"""),

    md("""
## Task 2 — A table for the manager (4 min)

Make a table called `drivers` with **one row per driver** and these columns:

- `rides`: how many rides
- `earned`: the total fare
- `average_fare`: the average fare
- `longest_km`: the longest ride

Sort by `earned`, highest first. Is the driver who **earned the most** also the
one with the **highest average fare**?

*Hint:* `.agg(new_name=("column", "what to calculate"))`
"""),
    exercise(STUDENT_STUB, """
drivers = (
    df.groupby("driver")
    .agg(
        rides=("ride_id", "count"),
        earned=("fare", "sum"),
        average_fare=("fare", "mean"),
        longest_km=("km", "max"),
    )
    .reset_index()
    .sort_values("earned", ascending=False)
)
drivers
# No. Otabek earned the most by driving the most rides (27).
# Dilshod has the highest average fare.
"""),

    md("""
## Task 3 — The usual fare on every ride (4 min)

To know if a ride is strange, we need to know what is **usual** for its class.

1. Add a column `class_avg`: the average fare of the ride's `car_class`.
2. Show `ride_id`, `car_class`, `fare` and `class_avg` for the first 5 rows.
3. How many rows does `df` have now? Did it change?

*Hint:* `groupby(...)[...].transform("mean")`
"""),
    exercise(STUDENT_STUB, """
df["class_avg"] = df.groupby("car_class")["fare"].transform("mean")

print("Rows:", len(df))  # still 120: transform keeps every row
df[["ride_id", "car_class", "fare", "class_avg"]].head()
"""),

    md("""
## Task 4 — 🐞 Find the strange rides (5 min)

A colleague looked for fares that are more than **double the average**:
"""),
    code("""
df[df["fare"] > 2 * df["fare"].mean()]["car_class"].value_counts()
"""),
    md("""
Most of these are business rides. But business rides are *supposed* to be
expensive!

1. What is unfair about this comparison? Answer in a comment.
2. Find the rides that cost more than **double their own class's average**.
   Save them as `strange` with the columns `ride_id`, `driver`, `district`,
   `car_class`, `fare` and `class_avg`.
3. How many are there? Which **district** do most of them come from?

*Hint:* `df.loc[condition, [columns]]` with your `class_avg` column
"""),
    exercise(STUDENT_STUB, """
# It compares every ride with one average for all classes. Business is always
# above it, and a very expensive economy ride can hide below it.
strange = df.loc[
    df["fare"] > 2 * df["class_avg"],
    ["ride_id", "driver", "district", "car_class", "fare", "class_avg"]
]
print("Strange rides:", len(strange))
print(strange["district"].value_counts())  # 5 of the 7 are in Chilonzor
strange
# They are strange, not proven wrong: these rides are also very long.
"""),

    md("""
## Task 5 — `agg` or `transform`? (3 min)

Decide first, then write the code.

1. The manager wants **a small table**: the highest fare in each district.
2. The manager wants **a new column on every ride**: how many rides that
   ride's driver made in total. Call it `driver_rides`.

*Hint:* one row per group, or one value per ride?
"""),
    exercise(STUDENT_STUB, """
# 1. One row per district -> agg
print(df.groupby("district").agg(highest_fare=("fare", "max")).reset_index())

# 2. One value on every ride -> transform
df["driver_rides"] = df.groupby("driver")["ride_id"].transform("count")
df[["ride_id", "driver", "driver_rides"]].head()
"""),

    md("""
## Check yourself

Run this cell when you finish.
"""),
    code("""
answers = globals()  # everything you have created so far

checks = {
    "Task 2: one row per driver": "drivers" in answers and len(answers["drivers"]) == 6,
    "Task 3: class_avg on every ride": "class_avg" in df and df["class_avg"].nunique() == 3,
    "Task 4: strange rides": "strange" in answers and len(answers["strange"]) == 7,
    "Task 5: driver_rides": "driver_rides" in df and df["driver_rides"].max() == 27,
}
for task, passed in checks.items():
    print("✅" if passed else "❌", task)
"""),
]


if __name__ == "__main__":
    build_pair(CELLS, "agg_transform_practice_20min")
