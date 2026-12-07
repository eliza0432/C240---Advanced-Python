"""COMSC240 Final Exam - autograder tests. One marker group per question: T1=Q1 ... T8=Q8.

Every expected value here was computed from the real data/ files, so a correct
answer matches exactly. Run one group at a time while you work:  pytest -m T3
"""
import matplotlib
matplotlib.use("Agg")
import pandas as pd
import pytest

import main

WIDE_COLS = ["Rank", "Male name", "Number of males", "Female name", "Number of females"]
LONG_COLS = ["Rank", "Name", "Count", "Year", "State", "Gender"]


# session-scoped so the 8 groups do not rebuild the same frames over and over
@pytest.fixture(scope="session")
def data():
    # the same dict main() builds: {(state, year): Q1 table}
    return {(st, yr): main.load_state_year(st, yr)
            for st in main.STATES for yr in main.YEARS}


@pytest.fixture(scope="session")
def wide(data):
    return main.merge_all(data)


@pytest.fixture(scope="session")
def long(wide):
    return main.reform(wide)


# -- T1 = Q1: load_state_year -------------------------------------------------
@pytest.mark.T1
def test_q1_shape_and_columns():
    df = main.load_state_year("CA", 2025)
    assert isinstance(df, pd.DataFrame), "load_state_year must return a DataFrame"
    assert df.shape == (100, 5), "expected 100 rows x 5 columns, got %s" % (df.shape,)
    assert list(df.columns) == WIDE_COLS, "columns must be %s, got %s" % (WIDE_COLS, list(df.columns))


@pytest.mark.T1
def test_q1_values():
    df = main.load_state_year("CA", 2025)
    assert df.loc[0, "Male name"] == "Liam"
    assert df.loc[0, "Number of males"] == 2624
    assert df.loc[0, "Female name"] == "Olivia"
    assert df.loc[0, "Number of females"] == 1796
    assert df.loc[99, "Rank"] == 100
    assert df.loc[99, "Male name"] == "Charles"


@pytest.mark.T1
def test_q1_dtypes():
    df = main.load_state_year("CA", 2025)
    for c in ["Rank", "Number of males", "Number of females"]:
        assert df[c].dtype == "int64", "%s must be int64, got %s" % (c, df[c].dtype)


@pytest.mark.T1
def test_q1_other_state_year():
    df = main.load_state_year("NY", 2021)
    assert df.shape == (100, 5)
    assert df["Rank"].tolist() == list(range(1, 101))


# -- T2 = Q2: merge_all -------------------------------------------------------
@pytest.mark.T2
def test_q2_shape_and_columns(wide):
    assert wide.shape == (5000, 7), "expected 5000 rows x 7 columns, got %s" % (wide.shape,)
    assert list(wide.columns) == WIDE_COLS + ["Year", "State"], \
        "columns must be the 5 original ones then Year, State - got %s" % list(wide.columns)


@pytest.mark.T2
def test_q2_covers_every_state_and_year(wide):
    assert sorted(wide["State"].unique()) == sorted(main.STATES)
    assert sorted(wide["Year"].unique()) == main.YEARS
    counts = wide.groupby(["State", "Year"]).size()
    assert (counts == 100).all(), "every state/year pair must contribute exactly 100 rows"


@pytest.mark.T2
def test_q2_year_dtype_and_values(wide):
    assert wide["Year"].dtype == "int64", "Year must be int64, got %s" % wide["Year"].dtype
    row = wide[(wide["State"] == "CA") & (wide["Year"] == 2025) & (wide["Rank"] == 1)]
    assert len(row) == 1
    assert row.iloc[0]["Male name"] == "Liam"


@pytest.mark.T2
def test_q2_adds_state_year_from_the_keys():
    # merge_all reads state/year off each key and stamps them onto that table.
    # The tables passed in are RAW Q1 output (no State/Year yet).
    d = {("CA", 2025): main.load_state_year("CA", 2025),
         ("NY", 2021): main.load_state_year("NY", 2021)}
    out = main.merge_all(d)
    assert out.shape == (200, 7), "two 100-row tables must merge to 200 rows x 7 cols"
    assert set(out["State"]) == {"CA", "NY"} and set(out["Year"]) == {2025, 2021}
    # the CA rows must be tagged CA/2025, the NY rows NY/2021 - taken from the keys
    ca = out[out["State"] == "CA"]
    assert set(ca["Year"]) == {2025} and ca.iloc[0]["Male name"] == "Liam"
    assert list(out.index) == list(range(200)), "the index must be reset (ignore_index)"


# -- T3 = Q3: reform ----------------------------------------------------------
@pytest.mark.T3
def test_q3_shape_and_columns(long):
    assert long.shape == (10000, 6), "expected 10000 rows x 6 columns, got %s" % (long.shape,)
    assert list(long.columns) == LONG_COLS, "columns must be %s, got %s" % (LONG_COLS, list(long.columns))


@pytest.mark.T3
def test_q3_gender_split(long):
    vc = long["Gender"].value_counts().to_dict()
    assert vc == {"M": 5000, "F": 5000}, "expected 5000 M and 5000 F, got %s" % vc


@pytest.mark.T3
def test_q3_dtypes(long):
    assert long["Rank"].dtype == "int64"
    assert long["Count"].dtype == "int64"


@pytest.mark.T3
def test_q3_values_carried_over(long):
    r = long[(long["State"] == "CA") & (long["Year"] == 2025) & (long["Gender"] == "M")
             & (long["Rank"] == 1)]
    assert len(r) == 1 and r.iloc[0]["Name"] == "Liam" and r.iloc[0]["Count"] == 2624
    r = long[(long["State"] == "CA") & (long["Year"] == 2025) & (long["Gender"] == "F")
             & (long["Rank"] == 1)]
    assert len(r) == 1 and r.iloc[0]["Name"] == "Olivia" and r.iloc[0]["Count"] == 1796


@pytest.mark.T3
def test_q3_no_wide_columns_left(long):
    for c in ["Male name", "Female name", "Number of males", "Number of females"]:
        assert c not in long.columns, "%s must be gone after reform" % c


# -- T4 = Q4: top_names -------------------------------------------------------
@pytest.mark.T4
def test_q4_default_is_count_only(long):
    t = main.top_names(long)
    assert len(t) == 100, "default n=100, got %d" % len(t)
    assert list(t.columns) == LONG_COLS
    assert t.iloc[0]["Name"] == "Liam" and t.iloc[0]["Count"] == 3090 \
        and t.iloc[0]["Year"] == 2024 and t.iloc[0]["State"] == "TX"
    assert t["Count"].is_monotonic_decreasing, "rows must be sorted by Count, highest first"


@pytest.mark.T4
def test_q4_fresh_index(long):
    t = main.top_names(long, n=5)
    assert t.index.tolist() == [0, 1, 2, 3, 4], "index must be reset to 0..n-1"


@pytest.mark.T4
def test_q4_filters(long):
    t = main.top_names(long, state="CA", year=2025, gender="F", n=3)
    assert t["Name"].tolist() == ["Olivia", "Mia", "Sophia"]
    assert t["Count"].tolist() == [1796, 1788, 1685]


@pytest.mark.T4
def test_q4_one_filter_at_a_time(long):
    t = main.top_names(long, gender="F", n=1)
    assert t.iloc[0]["Gender"] == "F"
    t = main.top_names(long, year=2021, n=50)
    assert set(t["Year"]) == {2021}
    t = main.top_names(long, state="NY", n=50)
    assert set(t["State"]) == {"NY"}


# -- T5 = Q5: make_charts -----------------------------------------------------
@pytest.mark.T5
def test_q5_returns_two_figures(long):
    figs = main.make_charts(long)
    assert isinstance(figs, list), "make_charts must return a list"
    assert len(figs) == 2, "expected exactly 2 figures, got %d" % len(figs)
    for f in figs:
        assert isinstance(f, matplotlib.figure.Figure), "each item must be a matplotlib Figure"


@pytest.mark.T5
def test_q5_charts_have_data(long):
    for i, fig in enumerate(main.make_charts(long), 1):
        axes = fig.get_axes()
        assert axes, "chart %d has no axes" % i
        ax = axes[0]
        drawn = len(ax.lines) + len(ax.patches) + len(ax.collections)
        assert drawn > 0, "chart %d is empty - nothing was plotted on it" % i


@pytest.mark.T5
def test_q5_charts_are_labelled(long):
    for i, fig in enumerate(main.make_charts(long), 1):
        ax = fig.get_axes()[0]
        assert ax.get_title().strip(), "chart %d has no title" % i
        assert ax.get_xlabel().strip(), "chart %d has no x label" % i
        assert ax.get_ylabel().strip(), "chart %d has no y label" % i


@pytest.mark.T5
def test_q5_two_different_kinds(long):
    def kind(ax):
        return (bool(ax.lines), bool(ax.patches), bool(ax.collections))
    a, b = [kind(f.get_axes()[0]) for f in main.make_charts(long)]
    assert a != b, "the two charts must be different kinds (e.g. a line and a bar), not the same"


# -- T6 = Q6: counts_by -------------------------------------------------------
@pytest.mark.T6
def test_q6_by_year(long):
    g = main.counts_by(long, ["Year"])
    assert isinstance(g, pd.DataFrame), "counts_by must return a DataFrame"
    assert list(g.columns) == ["Year", "Count"], "columns must be Year, Count - got %s" % list(g.columns)
    assert g["Year"].tolist() == main.YEARS
    assert g["Count"].tolist() == [683960, 675988, 651293, 656998, 651049]


@pytest.mark.T6
def test_q6_by_year_and_state(long):
    g = main.counts_by(long, ["Year", "State"])
    assert list(g.columns) == ["Year", "State", "Count"]
    assert len(g) == 50, "5 years x 10 states = 50 groups, got %d" % len(g)
    row = g[(g["Year"] == 2021) & (g["State"] == "CA")]
    assert row.iloc[0]["Count"] == 156069


@pytest.mark.T6
def test_q6_by_gender(long):
    g = main.counts_by(long, ["Gender"])
    assert g["Gender"].tolist() == ["F", "M"], "rows must be sorted by the `by` columns"
    assert g["Count"].sum() == long["Count"].sum(), "the group totals must add up to the whole"


@pytest.mark.T6
def test_q6_fresh_index(long):
    g = main.counts_by(long, ["State"])
    assert g.index.tolist() == list(range(len(g))), "index must be reset"


# -- T7 = Q7: name_trend ------------------------------------------------------
@pytest.mark.T7
def test_q7_one_state(long):
    t = main.name_trend(long, "Olivia", state="CA")
    assert list(t.columns) == ["Year", "Count"], "columns must be Year, Count - got %s" % list(t.columns)
    assert t["Year"].tolist() == main.YEARS
    assert t["Count"].tolist() == [2408, 2190, 1977, 1938, 1796]


@pytest.mark.T7
def test_q7_all_states(long):
    t = main.name_trend(long, "Olivia")
    assert len(t) == 5
    expect = (long[long["Name"] == "Olivia"].groupby("Year")["Count"].sum()
              .sort_index().tolist())
    assert t["Count"].tolist() == expect, "with state=None, sum across every state"


@pytest.mark.T7
def test_q7_case_insensitive(long):
    a = main.name_trend(long, "olivia", state="CA")
    b = main.name_trend(long, "OLIVIA", state="CA")
    c = main.name_trend(long, "Olivia", state="CA")
    assert a["Count"].tolist() == c["Count"].tolist()
    assert b["Count"].tolist() == c["Count"].tolist()


@pytest.mark.T7
def test_q7_missing_name_is_empty(long):
    t = main.name_trend(long, "Zzznotaname")
    assert isinstance(t, pd.DataFrame), "must still return a DataFrame, not None"
    assert len(t) == 0, "a name that never appears gives 0 rows"
    assert list(t.columns) == ["Year", "Count"], "the empty frame still needs both columns"


# -- T8 = Q8: compare_states --------------------------------------------------
@pytest.mark.T8
def test_q8_columns_and_outer_join(long):
    c = main.compare_states(long, "CA", "NY", 2025, gender="M")
    assert list(c.columns) == ["Name", "CA", "NY"], \
        "columns must be Name then each state - got %s" % list(c.columns)
    assert len(c) == 120, "80 shared + 20 CA-only + 20 NY-only = 120 names, got %d" % len(c)


@pytest.mark.T8
def test_q8_values_and_zero_fill(long):
    c = main.compare_states(long, "CA", "NY", 2025, gender="M")
    liam = c[c["Name"] == "Liam"].iloc[0]
    assert liam["CA"] == 2624 and liam["NY"] == 1368
    santiago = c[c["Name"] == "Santiago"].iloc[0]
    assert santiago["CA"] == 1991 and santiago["NY"] == 0, "a name missing from a state must be 0"
    assert c["CA"].dtype == "int64" and c["NY"].dtype == "int64"


@pytest.mark.T8
def test_q8_sorted_by_state1(long):
    c = main.compare_states(long, "CA", "NY", 2025, gender="M")
    assert c["CA"].is_monotonic_decreasing, "rows must be sorted by the first state, descending"
    assert c.iloc[0]["Name"] == "Liam"
    assert c.index.tolist() == list(range(len(c))), "index must be reset"


@pytest.mark.T8
def test_q8_both_genders_and_order_swap(long):
    both = main.compare_states(long, "CA", "NY", 2025)
    assert len(both) > 120, "gender=None must include female names too"
    swapped = main.compare_states(long, "NY", "CA", 2025, gender="M")
    assert list(swapped.columns) == ["Name", "NY", "CA"]
    assert swapped["NY"].is_monotonic_decreasing
