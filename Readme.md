# COMSC240 Final Exam - Data Analysis of Popular Baby Names by State

Complete the **8 functions** in `main.py`. Each question is graded by its own test group
(Q1 -> T1, Q2 -> T2, ... Q8 -> T8). Full details on Canvas.

Write your code between the `# === BEGIN SOLUTION ===` and `# === END SOLUTION ===` markers.
Keep the `def` lines, the docstrings and `main()` as they are.

## The data - already in this repo

`data/` holds 50 files: the **top-100 baby names** for 10 states x 5 years.

| | |
|---|---|
| States | CA, TX, FL, NY, PA, IL, OH, GA, NC, MI |
| Years | 2021, 2022, 2023, 2024, 2025 |
| File | `data/<STATE>_<YEAR>.csv` - 100 rows |
| Columns | `Rank`, `Male name`, `Number of males`, `Female name`, `Number of females` |

Each file is exactly the table published at
<https://www.ssa.gov/oact/babynames/state/index.html> - you do not need to download anything.

## The 8 questions

| Q | Function | What it does |
|---|---|---|
| 1 | `load_state_year(state, year)` | read one file into a DataFrame |
| 2 | `merge_all(data)` | merge a dict of tables into one, add State/Year |
| 3 | `reform(df)` | wide -> long: one row per name, add `Gender` |
| 4 | `top_names(df, year, state, gender, n)` | the n biggest counts |
| 5 | `make_charts(df)` | two different charts |
| 6 | `counts_by(df, by)` | totals grouped by column(s) |
| 7 | `name_trend(df, name, state)` | one name across the years |
| 8 | `compare_states(df, s1, s2, year, gender)` | two states side by side |

## Run it

```
python3 main.py
```

## Test it - the same checks the autograder runs

One question at a time, as you finish each:

```
pytest -m T3
```

All of them at once:

```
pytest
```

If pandas or matplotlib are missing:

```
python3 -m pip install pandas matplotlib pytest
```

## Submit

**Commit after every question** - a commit per question, plus a commit whenever you fix an error.
Your commit history is part of your grade: it is how your work is shown to be your own.

1. Push until the autograder shows a green check on GitHub.
2. On Canvas submit: the link to your `main.py`, the link to your **commit history**, your
   autograder result, and your elaboration (what each chart shows, the errors you hit, and how
   you fixed them).
