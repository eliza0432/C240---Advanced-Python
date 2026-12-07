"""COMSC240 Final Assignment Data Analysis of Popular Baby Names by State.

Data source: https://www.ssa.gov/oact/babynames/state/index.html
The data/ folder already holds the tables for you: the top-100 names for
10 states (CA, TX, FL, NY, PA, IL, OH, GA, NC, MI) x 5 years (2021-2025).
Each file data/<STATE>_<YEAR>.csv is exactly the table shown on that website.

Complete the 8 functions below. Each is graded by its own test group
(Q1 -> T1, Q2 -> T2, ... Q8 -> T8). Commit after each question.
"""
import os

import matplotlib
matplotlib.use("Agg")            # no display in the autograder - keep this line
import matplotlib.pyplot as plt
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
STATES = ["CA", "TX", "FL", "NY", "PA", "IL", "OH", "GA", "NC", "MI"]
YEARS = [2021, 2022, 2023, 2024, 2025]

WIDE_COLUMNS = ["Rank", "Male name", "Number of males", "Female name", "Number of females"]  # Q1, Q2
LONG_COLUMNS = ["Rank", "Name", "Count", "Year", "State", "Gender"]                            # Q3 onward


# -- Q1 -----------------------------------------------------------------------
def load_state_year(state, year):
    filename = f"{state}_{year}.csv"
    filepath = os.path.join(DATA_DIR, filename) 
    df = pd.read_csv(filepath)
    return df
    



# -- Q2 -----------------------------------------------------------------------
def merge_all(data):
        dfs=[]
        
        for(state, year), df in data.items():
            df_copy = df.copy()
            df_copy["Year"] = year  #Capitalize Year
            df_copy["State"] = state
            
            dfs.append(df_copy)  ## add dfS (missing the S)
        
        merged_dfs = pd.concat(dfs, ignore_index=True)
            
        return merged_dfs
       
# -- Q3 -----------------------------------------------------------------------
def reform(df):
    ###males
    males = df[["Rank", "Male name", "Number of males", "Year", "State"]]
    males = males.rename(columns={
        "Male name": "Name",
        "Number of males": "Count"
    })
    males["Gender"] = "M"
    
    ###females
    females = df[["Rank", "Female name", "Number of females", "Year", "State"]].copy()
    females = females.rename(columns={
        "Female name": "Name",
        "Number of females": "Count"
    })
    females["Gender"] = "F"

   ###concat
    long_df = pd.concat([males, females], ignore_index = True)
    
    long_df = long_df[LONG_COLUMNS]
    
    return long_df


#WIDE_COLUMNS = ["Rank", "Male name", "Number of males", "Female name", "Number of females"]  # Q1, Q2
#LONG_COLUMNS = ["Rank", "Name", "Count", "Year", "State", "Gender"]                            # Q3 onward


# -- Q4 -----------------------------------------------------------------------
def top_names(df, year=None, state=None, gender=None, n=100):
    result = df
    if year is not None:
        result = result[result["Year"] == year]
    if state is not None:
        result = result[result["State"] == state]
    if gender is not None:
        result = result[result["Gender"] == gender]
    
    return result.sort_values("Count", ascending=False).head(n).reset_index(drop=True)


# -- Q5 -----------------------------------------------------------------------
def make_charts(df):
    
    ###chart 1 line plot
    by_year = df.groupby("Year")["Count"].sum()

    fig1, ax1 = plt.subplots()
    ax1.plot(by_year.index, by_year.values)
    ax1.set_title("Total Top 100 Births per Year")
    ax1.set_xlabel("Year")
    ax1.set_ylabel("Total Count")
    
    ###chart 2 bar chart
    state_totals = df.groupby("State")["Count"].sum()
        
    fig2, ax2 = plt.subplots()
    ax2.bar(state_totals.index, state_totals.values, color="coral")
    ax2.set_title("Total top 100 Births Per State")
    ax2.set_xlabel("State")
    ax2.set_ylabel("Total Count")
        
    return [fig1, fig2]


# -- Q6 -----------------------------------------------------------------------
def counts_by(df, by):
    result = (
        df.groupby(by)["Count"]
        .sum()
        .reset_index()
        .sort_values(by)
        .reset_index(drop=True)
    )
    return result

# -- Q7 -----------------------------------------------------------------------
def name_trend(df, name, state=None):
    matches = df[df["Name"].str.lower() == name.lower()]
    
    if state is not None:
        matches = matches[matches["State"] == state]
        
    result = (
        matches.groupby("Year")["Count"]
        .sum()
        .reset_index()
        .sort_values("Year")
        .reset_index(drop=True)
    )

    return result


# -- Q8 -----------------------------------------------------------------------
def compare_states(df, state1, state2, year, gender=None):
    filtered_df = df.copy()
    filtered_df = filtered_df[filtered_df["Year"] == year]
    
    if gender is not None:
        filtered_df = filtered_df[filtered_df["Gender"] == gender]
    
    left = filtered_df[filtered_df["State"] == state1][["Name", "Count"]]
    left = left.rename(columns={"Count": state1})
    
    right = filtered_df[filtered_df["State"] == state2][["Name", "Count"]]
    right = right.rename(columns={"Count": state2}) ##fixed KeyError here
    
    merged = pd.merge(left, right, on="Name", how="outer")
    merged = merged.fillna(0)
    merged[state1] = merged[state1].astype("int64")
    merged[state2] = merged[state2].astype("int64")
    
    result = merged.sort_values(
        by=[state1, "Name"],
        ascending=[False, True]
    ).reset_index(drop=True)
    
    return result
    
    

def main():
    """Runs your work end to end. The autograder runs this to check it does not crash.

    This wiring is PROVIDED - it shows how the questions connect. You do not edit
    main(); you only fill in the 8 functions it calls.
    """
    # Build a dict of the 50 tables using YOUR load_state_year (Q1). The key is the
    # (state, year) pair, so merge_all (Q2) can read the state and year off each key.
    data = {}
    for st in STATES:
        for yr in YEARS:
            data[(st, yr)] = load_state_year(st, yr)   # Q1: one file -> a 100 x 5 DataFrame

    # Q2: merge the dict into one big table (adds State / Year from each key)
    wide = merge_all(data)
    # Q3: reshape it to one row per name - every question after this uses `df`
    df = reform(wide)
    print("Q2 merged :", wide.shape)
    print("Q3 reform :", df.shape)
    print("Q4 top 5  :")
    print(top_names(df, n=5).to_string(index=False))
    print("Q6 by year:")
    print(counts_by(df, ["Year"]).to_string(index=False))
    print("Q7 Olivia in CA:")
    print(name_trend(df, "Olivia", state="CA").to_string(index=False))
    print("Q8 CA vs NY 2025 (M), top 5:")
    print(compare_states(df, "CA", "NY", 2025, gender="M").head().to_string(index=False))
    print("Q5 charts :", len(make_charts(df)))


if __name__ == "__main__":
    main()
