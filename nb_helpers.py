"""Shared helpers for building the session notebooks from a cell list.

Each session module defines a `CELLS` list and calls `build_pair()`. Exercise
cells carry a `solution`: the participant build shows only the stub, the
instructor build shows the worked answer.
"""

import glob
import os

import nbformat as nbf

NB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "notebooks")

# Sentinel used to mark where a participant stub should go inside an exercise.
STUB = "# ---8<--- write your solution below\n"


def md(text):
    return {"type": "md", "source": text.strip("\n")}


def code(source):
    return {"type": "code", "source": source.strip("\n"), "solution": False}


def exercise(prompt_stub, solution):
    """A participant exercise: `prompt_stub` shows in both notebooks,
    `solution` only shows in the instructor build."""
    return {
        "type": "code",
        "source": prompt_stub.strip("\n"),
        "solution": solution.strip("\n"),
    }


def fails(source):
    """A code cell that is *meant* to raise an error. The tag lets
    "Run All" and nbconvert carry on past it."""
    return {**code(source), "tags": ["raises-exception"]}


def problem(*cells):
    """The "What goes wrong?" step that opens a unit: a real error or a
    believable wrong number that the unit then fixes. Must not change `df`."""
    return [md("### What goes wrong?"), *cells, md("### 1 · Example: the fix")]


INSTRUCTOR_STUB = (
    "# 👩‍🏫 The instructor writes this one live. Type along with them here."
)
STUDENT_STUB = "# ✍️ Your turn: write your solution here."


def unit(number, title, why, example, instructor_task, instructor_solution,
         student_task, student_solution):
    """One small concept taught in three steps (I do -> we do -> you do).

    0. Problem   — `example` starts with *problem(...): a mistake that gives a
                   real error or a wrong number, so students see the need.
    1. Example   — the rest of `example`: md()/code() cells that fix it, shown
                   complete in both notebooks.
    2. Instructor — a similar problem the instructor codes live. Blank in the
                   participant notebook, solved in the instructor notebook.
    3. Student   — a third variation the participants write themselves.

    Steps 2 and 3 only use what the example showed, and they never change
    `df` in a way later cells depend on, so the participant notebook still
    runs top to bottom with those cells left blank.
    """
    return [
        md(f"## Unit {number} — {title}\n\n**Why?** {why.strip()}"),
        *example,
        md(f"### 2 · Instructor writes\n\n{instructor_task.strip()}"),
        exercise(INSTRUCTOR_STUB, instructor_solution),
        md(f"### 3 · Your turn\n\n{student_task.strip()}"),
        exercise(STUDENT_STUB, student_solution),
    ]


def build(cells_spec, name, instructor):
    nb = nbf.v4.new_notebook()
    cells = []
    for c in cells_spec:
        if c["type"] == "md":
            cells.append(nbf.v4.new_markdown_cell(c["source"]))
        else:
            is_exercise = bool(c.get("solution"))
            src = c["solution"] if (is_exercise and instructor) else c["source"]
            cell = nbf.v4.new_code_cell(src)
            if c.get("tags"):
                cell["metadata"]["tags"] = c["tags"]
            cells.append(cell)
    nb["cells"] = cells
    nb["metadata"] = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python"},
    }
    os.makedirs(NB_DIR, exist_ok=True)
    path = (glob.glob(os.path.join(NB_DIR, "**", f"{name}.ipynb"), recursive=True) + [os.path.join(NB_DIR, f"{name}.ipynb")])[0]
    with open(path, "w") as f:
        nbf.write(nb, f)
    print(f"Wrote {path} ({len(cells)} cells)")


def build_pair(cells_spec, stem):
    """Write `<stem>_participant.ipynb` and `<stem>_instructor.ipynb`."""
    build(cells_spec, f"{stem}_participant", instructor=False)
    build(cells_spec, f"{stem}_instructor", instructor=True)
