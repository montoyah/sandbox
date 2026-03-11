
# Date: 2026-03-11
# Author: Oscar Montoya
# Nutrien Data Challenge


# My general work structure (varies across projects depending on the specifics): 
#   1. Understand the business process (operational workflow)
#   2. Explore the source data before writing transformations
        # - Variables, units, data quality, missing values, outliers, etc.
#   3. Implement transformation logic
#   4. Validate outputs (critical)
#   5. Package for production --> clean scripts, documentation of business rules, assumptions, limitations, etc. Everything needed for DE to deploy and maintain


# ===================================================================================
# ================================= Challenge =======================================
# ===================================================================================
 
# # 1. Business framing
# **Audience:** Field operations users responsible for inventory monitoring and refill planning.
# **Objective:** Estimate how many days of product remain in each tank so teams can proactively schedule refills and reduce the risk of stockouts or operational disruption.
# **Primary operational output:** Estimated **days to empty** for each tank.
# **Underlying estimated quantity:** Estimated **consumption rate** in gallons per day.
# **Core logic:** Days to empty = current tank inventory (gallons) / estimated consumption rate (gallons per day)
# **Granularity:** The forecast should be calculated primarily at the **individual tank level**, using each tank’s historical consumption behavior whenever sufficient data is available.
# **Fallback logic:** Where tank-level history is insufficient (new tank, low usage/activity)use a hierarchical fallback approach:
#     1. Tank-specific historical rate
#     2. Rate from similar tanks grouped by tank type and volume
#     3. Broader default rate based on the best available grouping
 
# Output (based on historical consumption rates): 
# - a system that calculates and displays remianing product expressed as days to depletion
# - Provide margin error for the forecast, and confidence intervals if possible.
# - Forecast calculation days to empty = Current tank inventory (gallons) / consumption rate (gallons per day)
# - Assess multiple scenarios (monthly, quarterly, trailing 30/60/90 days) to dtermine the most effective method. Present in timelines for 
# consumption rates (gallons per day) calculated per tank: 
#     a. Scenario 1: Quarterly average (in previous year)  
#     b. Scenario 2: Monthly average (in previous year)  
#     c. Scenario 3a: Trailing 30 days  
#     d. Scenario 3b: Trailing 60 days  
#     e. Scenario 3c: Trailing 90 days  
#     f. Scenario 4: Monthly average (in previous year) + Increase / Decrease of the demand in current year to predict future months demand - validate which one is most accurate  
#     g. Output show side by side for comparison: Use 2024 and 2025 Tank X Q2 for scenario 1-4  
#  - Output example - 80% (july 1) > 40% (july 30), at July 1 forecast it would take 30 days to go in half empty 
# - These scenarios should be compared to determine which approach is most effective and operationally useful.
# - The output should also include a margin of error, based on comparison between predicted and actual depletion behavior where possible.
# - If supported by the data, I could show an uncertainty range but the prompt explicitly requires margin of error. 
# Not a modeling exercise, so can't use confidence intervals straight up, for example.

# ===================================================================================
# ============= Interpretation of the business problem and requirements =============
# ===================================================================================

# Consumption-rate definition
# - I will assume the consumption rate is to be "derived from historical data" within the scope of this challenge, since the prompt defines the formula and asks for scenario comparisons.
# - "primarily at the tank level": interpreted as estimate consumption at the individual tank level whenever sufficient history exists, then fall back to broader groupings when it does not.
# - A point to confirm in a production setting would be whether consumption is inferred from dispensed volume, inventory movement, or another business-defined measure.

# ### Validation and business meaning of "accurate"
# - The prompt asks for a "reliable", "generally accurate" forecast with a "reasonable margin of error", which suggests the goal is operational usefulness rather than precise prediction.
# - In practice, this most often comes with the requirements gathered by the BA/BP person. If not, I'd look for a space to ask this question
# - Candidate metrics could include:
#   - Mean absolute error in predicted days to empty
#   - Percentage error, where appropriate
#   - Bias, to assess whether the approach systematically overestimates or underestimates remaining days
# - I would also consider the business cost of:
#   - Overestimating*days remaining, which may increase stockout risk
#   - Underestimating days remaining, which may trigger earlier-than-needed refills
# - If the data supports it, uncertainty can be communicated through error bands or forecast ranges rather than relying only on a single point estimate.

# ### Time structure of the problem
# - This appears to be a time-indexed operational forecasting use case built around rate estimation, rather than a request for complex time-series model/solutions.
# - The scenarios requested in the prompt suggest a simple and explainable approach based on historical windows and seasonal comparisons (scenarios).

# ### Output and business rules
# - Days to empty should always be non-negative?
# - The logic should account for real operational behavior such as sparse usage, new tanks, and likely refill/reset events.
# - A production implementation would also need clear business rules for:
#   - what counts as "empty". Is there a threshold below which a tank is considered effectively empty?
#   - how frequently the forecast should refresh
#   - what actualoutput format is needed for downstream reporting, operations use, or integration with other systems.

# ### Scenario trade-offs to assess (prior to running the numbers, derived from my experience)
# - Quarterly average (previous year): more stable, but may be too coarse to reflect recent changes.
# - Monthly average (previous year): more seasonally aligned, but may still miss current shifts in demand.
# - Trailing 30 days: most responsive to recent behavior, but may be noisy.
# - Trailing 60 days: balance between responsiveness and stability.
# - Trailing 90 days: more stable, but slower to adapt to changing conditions.
# - Previous-year monthly average adjusted by current-year demand change: potentially more realistic if there is recurring seasonality plus a current-year trend, but it introduces more assumptions and should be validated carefully.

# The goal is not only to compute each scenario, but to compare their operational performance and identify which one is most useful under different tank conditions.




# 
# ## Preliminary questions: most will be probably answered as I explored the data

# ### Data and operating context
# - How many tanks are in scope? Is it a single facility or multiple facilities?
# - Are tank capacities consistent, or do they vary by tank?
# - Is this for a single facility or multiple facilities?
# - What is the analytical grain of the source data: inventory snapshots, dispense events, daily summaries, or something else?
# - How is current inventory measured, and how frequently is it refreshed?


# 
# ## Visualization and presentation notes
# - "Start with the end in mind": provide a practical and interpretable view of estimated days to empty so field operations can use it for refill planning.
# - The exact presentation layer may evolve during development (interations with business may be needed), but the analytical output should remain simple, explainable, and easy to validate.

# ### Line chart
# - The challenge asks for a line graph showing actual vs predicted rate per day.
# - A time-based line chart seems suitable at first sight.
# - Recommended structure:
#   - **X-axis:** date
#   - **Y-axis:** consumption rate (gallons per day)
#   - **Lines:** one line for actual consumption rate, and one or more lines for predicted consumption rate under the requested scenarios, Show margin of error as a shaded area or error bars if supported by the data.

# ### Alternative or supporting view
# - If helpful, a second view could show actual inventory depletion vs. predicted depletion trajectory over time, since that connects more directly to the business question of days to empty.

# ### Useful breakdowns and annotations/facets if desired
# - Tank identifier
# - Tank type
# - Tank volume or capacity
# - Scenario used for prediction
# - Actual versus predicted values
# - Error summary or margin of error

# If uncertainty is shown, I would present it as an error band or forecast range only if the data supports it clearly, since the prompt explicitly requires margin of error rather than formal confidence intervals.

 

# 
# ## Exploratory data analysis



# Import libraries
from datetime import date
import pandas as pd
import numpy as np  
import math
import matplotlib.pyplot as plt
import seaborn as sns
import statsmodels.api as sm



data = pd.read_excel('./data/MASTER Tank Consumption Rate Data Challenge Sample.xlsx', sheet_name='in')

data.head()
data.shape
data.info()
data.describe()
data.dtypes

# After downstream analysis, ensuring checkindate is in datetime format is critical for the logic, so I will convert it early on in the EDA to avoid issues later on. I will also set errors="coerce" to handle any potential parsing issues and avoid downstream errors, but I will check for any resulting NAs in the checkindate field after the conversion.
# Convert checkindate to datetime
data["checkindate"] = pd.to_datetime(data["checkindate"], errors="coerce")

data.dtypes # done.


# total nulls per column
data.isna().sum().sort_values(ascending=False)

# A few variables with too many NAs. Apparent lower-priority fields -pending business meaning, inquire about contribution to forecasting
# branchtanktype_angle            43381
# rawdataid                       41663
# salesfullname                   41463
# contentsid                      41311
# contentsfullname                41311
# carrier                         40672
# branchtanktype_id               40618
# tilt                            36875
# customerfullname                36410
# branchtanktype_width2           36330
# branchtanktype_sku              34061
# salesid                         33947
# chosenpeak                      33085
# customerid                      28894
# branchtanktype_width1           23981


# First-pass candidate variables:
# branchtanktype_uom                655
# branchtanktype_usecirordia        655
# pressure                          266
# branchtanktype_diameter             0
# branchtanktype_circumference        0
# id                                  0 # Preliminary: tank id
# branchtanktype_height               0
# connectiongps                       0
# checkindate                         0 # Inventory snapshot timestamp. Critical for the logic, need to ensure it is in datetime format and check for any parsing issues that may lead to NAs.
# branchtanktype_name                 0
# branchtanktype_tanktype             0 # Needed for grouping in fallback logic
# connection                          0
# hardwaredigital                     0
# isinyard                            0
# tankfillpercentage                  0 # Current fill snapshot. Useful for validation and for deriving current inventory, but not enough by itself to estimate depletion without historical observations.
# tankfullname                        0 # Human-readable tank name. Useful for QA and presentation, but not needed for the calculation logic.
# tankmissinggallons                  0 # Difference between current level and full capacity. Useful for QA and validation, but not required for the forecast formula itself.
# tankgallons                         0 # Candidate capacity field, likely nominal/manufacturer gallons; requires validation before use in calculations.
# tankrealgallons                     0 # Candidate calibrated/measured capacity field; requires validation before use in calculations.
# tankreportedgallons                 0 # Candidate current-inventory field; requires validation, but potentially one of the main inputs for days-to-empty.
# version                             0
# voltage                             0

# Percentage of nulls across dataset
(data.isna().mean()*100).round(2).sort_values(ascending=False)

# show rows with any nulls (sample)
data[data.isna().any(axis=1)].sample(10)
# What is id in dataset? Is it tank id, or something else?
# branchtanktype_* seem to be tank characteristics. I see numeric, categorical

# What' the grain of the data?

# Relevant variables for the task:



# tank type
data["branchtanktype_tanktype"].value_counts() 
# Four types: flat bottom (15722), cylindrical leg tank (12349), bubble (8259), tote (7051)  


# In the absence of a data dictionary to know with certainty what the columns are, I'll isolate some columns for further investigation.

data[["id", "branchtanktype_tanktype", "checkindate", "tankfullname", "tankfillpercentage", "tankgallons", "tankrealgallons", 
      "tankreportedgallons"]].sample(10)


# Explore what variables I can use as a proxy for current inventory.

data_exploration = data.copy()
mask = data_exploration["tankfillpercentage"].notna() & data_exploration["tankrealgallons"].notna()

# compute fill from percentage (reverse of the formula in the prompt) and store in new column "computed_fill"
data_exploration.loc[mask, "computed_fill"] = data_exploration.loc[mask].eval("tankfillpercentage / 100 * tankrealgallons")

# side-by-side sample
data_exploration.loc[mask, ["id","tankfillpercentage","tankrealgallons","computed_fill","tankgallons"]].sample(10)

# diagnostics: absolute and percent difference (avoid div-by-zero)
data_exploration["abs_diff"] = (data_exploration["computed_fill"] - data_exploration["tankgallons"]).abs()
data_exploration["pct_diff"] = (data_exploration["computed_fill"] - data_exploration["tankgallons"]) / data_exploration["tankgallons"].replace(0, np.nan) * 100

# summary stats
data_exploration[["computed_fill","tankgallons","abs_diff","pct_diff"]].describe()

# rows with large discrepancies (choose threshold e.g., 10% or absolute > 50 gal)
threshold_pct = 10
threshold_abs = 50
data_exploration.loc[(data_exploration["pct_diff"].abs() > threshold_pct) | (data_exploration["abs_diff"] > threshold_abs),
         ["id","tankfillpercentage","tankrealgallons","computed_fill","tankgallons","abs_diff","pct_diff"]].sample(20)


# Preliminary assessment:
# - `tankrealgallons` = a measured/calculated real tank capacity
# - `tankgallons` = Doesn't seem to be current fill. Perhaps is a reported capacity (check with business)
# - `tankfillpercentage` = current fill level at observation time
# - `computed_fill` (my calculation) changes accordingly with `tankfillpercentage`, so it is a reasonable estimate of current 
# inventory. I would expect more clarity from BA during requirement gathering with business
# MAGICWith that info, now I can start determining current inventory:
# current_inventory ≈ tankfillpercentage/100×tankrealgallons





data_exploration["current_inventory"] = data_exploration["tankfillpercentage"] / 100 * data_exploration["tankrealgallons"]
# After downstream inspection in this script, current_inventory (my calculated field) matches closely but not exactly tankreportedgallons, so now I have more clarity on what that is

# Assuming these are the columns we want at this stage, from gathered requirements -and possibly iterations with the business
# filtered is the subset of colummns we want to keep for this analysis. Will be later used for dowsntream and reducing dataset size for speed, pasimony, maintability, simplicity, etc.
    
filtered = data_exploration[[
    "id", # tank identifier. When confirmed, rename to tank_id for clarity
    "branchtanktype_tanktype", # tank type
    "checkindate", # timestamped poduct inventory inspecttion
    "tankfullname", # human-readable tank name 
    "tankfillpercentage", # raw observed/reported fill level
    "tankgallons", # nominal capacity
    "tankmissinggallons", # could be useful for validation and error calculation, but not needed for core calculations. Keep for QA at least for now
    "tankrealgallons", # calibrated/effective capacity
    "tankreportedgallons", # business-reported current gallons based on nominal capacity. Appears to be fill % × nominal capacity (tankgallons)
    "current_inventory" # alternative current gallons based on calibrated capacity. Computed it is fill % × calibrated/effective capacity (tankrealgallons)
    ]].copy()


# Test for current?inventory higher than 0. Just EDA
filtered_more_than_zero = (filtered[filtered["current_inventory"] > 0]
            .drop(columns=["abs_diff","pct_diff", "computed_fill"], errors="ignore"))

filtered_more_than_zero.sample(10)

# it seems:
# tankfillpercentage = observed fill %
# tankgallons = nominal / rounded tank capacity # likely what business alrady users to report
# tankrealgallons = calibrated or geometric effective capacity. likely more physically accurate if tankrealgallons reflects calibration/geometry


# Analysis
# tankreportedgallons appears to represent the business-reported current gallons
# current_inventory is a derived alternative using calibrated capacity
# I would compare both and choose one based on consistency, interpretability, and alignment with downstream validation. 
# I would choose tankreportedgallons as it may be part of our standard process, but would present current_inventory as a potential alternative looking forward if precission is really better

tmp = filtered.copy() # to investigate what tankreportedgallons is by reverse-engineering how it was calculated
tmp["reported_from_nominal"] = (
    filtered["tankfillpercentage"] / 100 * filtered["tankgallons"]
)

tmp["reported_diff"] = (
    tmp["tankreportedgallons"] - tmp["reported_from_nominal"]
).abs()

tmp[["tankreportedgallons", "reported_from_nominal", "reported_diff"]].describe()

# Confirmed: tankreportedgallons = (tankfillpercentage /100) * tankgallons
# Observation: the min difference is -26.2. I would explore further those negative values -suspected anomaly though I don't what the process actually is and if negative numbers have a meaning (can be an exception of some kind as well)

# Inspect dupliciates after defining what variables to keep
# Get group counts by tank id
tank_counts = filtered["id"].value_counts()
filtered[filtered["id"] == "T761"]


# ======= Inspect for duplicates =======

# Deduplicate using all columns except checkindate (inspection example, not final)

# define the subset of columns to compare
deduplication_cols = [col for col in filtered.columns if col != "checkindate"]  
data_deduplication_cols = data.drop_duplicates().copy()

# inspect how many duplicates this would remove
n_before = len(filtered)
n_dupes = filtered.duplicated(subset=deduplication_cols).sum()

print(f"Rows before deduplication: {n_before}")
print(f"Duplicate rows ignoring checkindate: {n_dupes}")
# print(f"Duplicate rows: {n_dupes}")

# remove duplicates
filtered_dedup = filtered.drop_duplicates(subset=deduplication_cols).copy()

n_after = len(filtered_dedup)
print(f"Rows after deduplication: {n_after}")
print(f"Rows removed: {n_before - n_after}")


# Deduplicating without checkindate removes 39852 rows out of 43381 initial entries. Good indication of timestamped data containing 
# repeated snapshots over time, not true duplicates.

# Note: 
# Robust deduplication from a data cleansing perspective is still unresolved. However, downstream I deduplicated
# by means of keeping the last available reading per tank per day -there were multiple intraday readings per tank per day as
# tank depletion seems to be monitored every two hours.


# ========== Data completeness and quality checks ===========

# Frequncy tables (Helpful to understand the distribution of categorical variables, identify dominant categories, and assess 
# whether there are enough data points in each category to support analysis or modeling. They can also help identify data 
# quality issues such as unexpected categories or imbalances.)


# keep only the last observation per tank per day
daily_last = (
    filtered
    .sort_values(["id", "checkindate"])
    .assign(checkin_day=lambda d: d["checkindate"].dt.floor("D"))
    .groupby(["id", "checkin_day"], as_index=False)
    .last()
)

# monthly completeness based on one row per tank per day
monthly_completeness = (
    daily_last.loc[:, ["id", "checkin_day"]]
    .assign(month=lambda d: d["checkin_day"].dt.to_period("M").astype(str))
    .groupby(["id", "month"], as_index=False)
    .size()
    .rename(columns={"size": "n_days_with_data"})
    .sort_values(["id", "month"])
)

monthly_completeness


# Pivoted view
monthly_completeness_wide = (
    monthly_completeness
    .pivot(index="id", columns="month", values="n_days_with_data")
    .fillna(0)
    .astype(int)
)

monthly_completeness_wide

# Quite a few months without values for multiple tanks. Also, not all tanks have measurements for every day.

# ================ Matrix plots ====================
# Matrix plots and correlation analysis for numeric variables (to understand relationships, identify potential predictors, and assess multicollinearity if modeling is considered in the future)

# Computationally too intensive for my device, but keep it just as part of my exploratory workflow. Similar with boxplots and other visual EDA tools.


# =============== Frequency tables =================
# Helper function to create frequency tables cummulative for EDA -categorical variables only for now, avoiding numerics -too many permutations.

# Some varianles only. Avoiding highly granular continuous variables for now so the number of tables doesn't explode
group_vars = [
    "id",
    "branchtanktype_tanktype",
    "tankfullname",
    "tankgallons"
]

def cumulative_frequency_tables(df, vars_list, dropna=False):
    out = {}
    
    for i in range(1, len(vars_list) + 1):
        cols = vars_list[:i]
        
        freq = (
            df.groupby(cols, dropna=dropna)
              .size()
              .reset_index(name="n")
              .sort_values("n", ascending=False)
              .reset_index(drop=True)
        )
        
        out[tuple(cols)] = freq
    
    return out

freq_tables = cumulative_frequency_tables(filtered, group_vars)


# Example: first table grouped only by id
freq_tables[("id",)].head(10)
filtered["id"].unique() # 7 unique ids. fallback logic may be hard to estimate robustly at the id level, but let's see if tank type or other variables can help with grouping.

# Example: grouped by id + tank type
freq_tables[("id", "branchtanktype_tanktype")].sort_values("id")#.head(10) # a few duplicities across tank type and tank id -expected.


# Example: grouped by id + tank type + tank name
freq_tables[("id", "branchtanktype_tanktype", "tankfullname")].sort_values("id") #.head(10)
# Based on these data, tank type is the same within a given id.
# Tank type can be the same across multiple ids, and tank types contain different tank full names

freq_tables[("id", "branchtanktype_tanktype", "tankfullname", "tankgallons")].sort_values("id")
# Tank gallons is stable across id and tank type -consider to determine grain
# Analysis of stability acorss data so far: id - tank type - tank gallons. 
# tank name seems to be a human-readable idenfier so far. 

# In a use case scenario, I would do a couple more iteration combining other potentially relevant categorical variables such as checkindate (converting date to category).


# Check time structure of checkindate variable to understand how to structure the forecasting logic and scenario windows.
data["checkindate"].describe() # only 1 repeated full-date entry
filtered["checkindate"].describe()

filtered.groupby(filtered["checkindate"]) 

filtered.groupby('checkindate').size()
filtered.groupby(filtered['checkindate'].dt.year).size()
filtered.groupby(filtered['checkindate'].dt.to_period('M')).size() # 0ct-dec. may have some seasonality signal, but more years require to assess.
filtered.groupby(filtered['checkindate'].dt.to_period('D')).size()
filtered.groupby(filtered['checkindate'].dt.to_period('H')).size()
filtered.groupby(filtered['checkindate'].dt.to_period('T')).size()

# Create date-only field
filtered["checkin_day"] = filtered["checkindate"].dt.floor("d")

# Group by id and tank type, and calculate summary statistics for checkindate
datetime_summary = (
    filtered.groupby(["id", "branchtanktype_tanktype"], dropna=False)
    .agg(
        n_obs=("checkindate", "size"),
        min_datetime=("checkindate", "min"),
        max_datetime=("checkindate", "max")
    )
    .reset_index()
    .sort_values(["id", "branchtanktype_tanktype"])
)

datetime_summary

# Isolate one tank to check periodicity: tried with T761, T336 and T780
filtered[filtered["id"] == "T780"].groupby("checkindate").size() # 1 entry per date, but some dates are repeated across different tank types. This may complicate the forecasting logic and require further deduplication or clarification of the grain and meaning of the data entries.
# Data seems to be by approximately two hour intervals -some variation in it tells me it seems manual inspecion rather than sensor data. 
# The intention seems to be every two hours but there can be a ~20-minute variation across readings. 
# Some data is missing, judging by some four-hour window between some readings -need to determine how prevalent this is and whether it is random or has a pattern (e.g., more missing data on weekends, or for certain tanks, etc.)



# =========================================================
# ============ Implement Transformation Logic =============
# =========================================================

# Desired equation: days to empty = Current tank inventory (gallons) / consumption rate (gallons per day)

# I retained both tankreportedgallons and a derived calibrated measure of inventory for QA, but used 
# tankreportedgallons as the working inventory field for scenario development because it is present directly 
# in the source, easy to explain, and likely closest to the business-facing gallon value.

## Dertermine consumption rate in gallons/day:

# Keep the last reading per tank per day
daily_last = (
    filtered
    .sort_values(["id", "checkindate"])
    .assign(checkin_day=lambda d: d["checkindate"].dt.floor("D"))
    .groupby(["id", "checkin_day"], as_index=False)
    .last()
    .copy()
)

# Use reported gallons as the working inventory signal
daily_last["inventory_for_model"] = pd.to_numeric(
    daily_last["tankreportedgallons"], errors="coerce"
)

# Sort within tank before calculating changes
daily_last = daily_last.sort_values(["id", "checkin_day"]).copy()

# Previous reading info
daily_last["prev_day"] = daily_last.groupby("id")["checkin_day"].shift(1)
daily_last["prev_inventory"] = daily_last.groupby("id")["inventory_for_model"].shift(1)

# Days since previous reading
daily_last["days_since_prev"] = (
    (daily_last["checkin_day"] - daily_last["prev_day"]).dt.total_seconds() / 86400
)

# Change in reported inventory
daily_last["inventory_delta"] = (
    daily_last["inventory_for_model"] - daily_last["prev_inventory"]
)

# If inventory drops, treat that as consumption over the interval
daily_last["consumed_gallons"] = np.where(
    daily_last["inventory_delta"] < 0,
    -daily_last["inventory_delta"],
    np.nan
)

# Average daily consumption rate over the interval
daily_last["consumption_rate_gpd"] = (
    daily_last["consumed_gallons"] / daily_last["days_since_prev"]
)

# Simple flags to help interpret the changes
daily_last["refill_flag"] = daily_last["inventory_delta"] > 0
daily_last["depletion_flag"] = daily_last["inventory_delta"] < 0
daily_last["gap_flag"] = daily_last["days_since_prev"] > 1

daily_last[[
    "id",
    "checkin_day",
    "inventory_for_model",
    "prev_inventory",
    "days_since_prev",
    "inventory_delta",
    "consumed_gallons",
    "consumption_rate_gpd",
    "depletion_flag",
    "refill_flag",
    "gap_flag"
]].head(20)

daily_last.shape # 3,861 observations left after aggregation and NA drop.




# =========================================================
# ======= Forecasting (Specific to this use case) =========
# =========================================================

# Most likely will have to iterate with the transformation logic section

# Restrict to January 2025
jan_2025 = filtered[
    (filtered["checkindate"] >= "2025-01-01") &
    (filtered["checkindate"] < "2025-02-01")
].copy()

# 3) Sort for time-based analysis
jan_2025 = jan_2025.sort_values(["id", "checkindate"]).copy()


# id T854 is missing from jan_2025, but it's present in filtered. Why? >>> Answer: T854 only has data for april-dec 2025
pd.Index(filtered.loc[filtered['id'].notna(),'id']).difference(
    pd.Index(jan_2025.loc[jan_2025['id'].notna(),'id'])
).tolist()

# Chekc month
filtered.loc[
    (filtered['id'] == 'T854') &
    (filtered['checkindate'] >= '2025-02-01') &
    (filtered['checkindate'] <  '2025-03-01'),
    ['id','checkindate']
]

# Check all checkindate data associated with T854 to understand what else is missing
(filtered.loc[filtered["id"] == "T854", ["id", "checkindate"]]
     .assign(month=lambda d: d["checkindate"].dt.to_period("M").astype(str))
    .groupby(["id", "month"], as_index=False)
    .size()
    .rename(columns={"size": "n_obs"})
    .sort_values(["id", "month"]
                 )
)


# 4) Optional: inspect how many observations per tank in Jan 2025
jan_counts = (
    jan_2025.groupby("id")
    .size()
    .reset_index(name="n_obs_jan_2025")
    .sort_values(["n_obs_jan_2025", "id"], ascending=[False, True])
)

print(jan_counts)

# 5) Plot current inventory over time for each tank
tank_ids = jan_2025["id"].dropna().unique()
tank_ids = jan_2025["id"].dropna().unique()


# unique tanks
tank_ids = sorted(jan_2025["id"].dropna().unique())


# layout
n = len(tank_ids)
ncols = 2
nrows = math.ceil(n / ncols)

fig, axes = plt.subplots(nrows=nrows, ncols=ncols, figsize=(14, 4 * nrows), sharex=False)
axes = axes.flatten()

for ax, tank_id in zip(axes, tank_ids):
    tank_df = jan_2025[jan_2025["id"] == tank_id].copy()
    
    ax.plot(tank_df["checkindate"], tank_df["tankfillpercentage"], marker="o")
    ax.set_title(f"Tank {tank_id}")
    ax.set_xlabel("Date")
    ax.set_ylabel("Tank Fill Percentage")
    ax.tick_params(axis="x", rotation=45)

# remove empty panels if any
for ax in axes[len(tank_ids):]:
    fig.delaxes(ax)

plt.tight_layout()
plt.show()

filtered[filtered["id"] == "T780"] # 1 entry per date, but some dates are repeated across different tank types. This may complicate the forecasting logic and require further deduplication or clarification of the grain and meaning of the data entries.

# Filter ids where tankreportedgallons is NA

filtered[filtered["tankreportedgallons"].notna()]
filtered[filtered["tankfillpercentage"].notna()]

filtered[filtered["id"] == "T780"]

# Note:
# The raw data contains multiple intraday readings per tank, often at ~2-hour intervals.
# For this challenge, I aggregate to one observation per tank per day using the last
# available reading of the day. This reduces (sensor) noise and aligns the data to the
# day-level forecasting horizons requested in the prompt (monthly, quarterly, trailing 30/60/90 days).
# If intraday behavior shows evidence of affecting depletion estimates meaningfuly, a finer
# aggregation, e.g., morning vs afternoon, could be evaluated as further-refinement alternative.


# using last reading of the day as it may be more reflective of what's left.

# create date-only field
filtered["checkin_day"] = filtered["checkindate"].dt.floor("D")

# sort so "last" means last reading within the day
filtered = filtered.sort_values(["id", "checkindate"]).copy()

# keep last reading per tank per day
daily_tank = (
    filtered.groupby(["id", "checkin_day"], as_index=False)
    .last()
)

daily_tank.head() # WIll use this to continue exploratory towards forcasting


# =============  Testing again jan only after keeping only the last reading per day. =============

# Restrict to January 2025
jan_2025 = daily_tank[
    (daily_tank["checkindate"] >= "2025-01-01") &
    (daily_tank["checkindate"] < "2025-02-01")
].copy()

# Sort for time-based analysis
jan_2025 = jan_2025.sort_values(["id", "checkindate"]).copy()

# Optional: inspect how many observations per tank in Jan 2025
jan_counts = (
    jan_2025.groupby("id")
    .size()
    .reset_index(name="n_obs_jan_2025")
    .sort_values(["n_obs_jan_2025", "id"], ascending=[False, True])
)

print(jan_counts)

# Plot current inventory over time for each tank
tank_ids = jan_2025["id"].dropna().unique()


# unique tanks
tank_ids = sorted(jan_2025["id"].dropna().unique())

# layout
n = len(tank_ids)
ncols = 2
nrows = math.ceil(n / ncols)

fig, axes = plt.subplots(nrows=nrows, ncols=ncols, figsize=(14, 4 * nrows), sharex=False)
axes = axes.flatten()

for ax, tank_id in zip(axes, tank_ids):
    tank_df = jan_2025[jan_2025["id"] == tank_id].copy()
    
    ax.plot(tank_df["checkindate"], tank_df["tankfillpercentage"], marker="o")
    ax.set_title(f"Tank {tank_id}")
    ax.set_xlabel("Date")
    ax.set_ylabel("Tank Fill Percentage")
    ax.tick_params(axis="x", rotation=45)

# remove empty panels if any
for ax in axes[len(tank_ids):]:
    fig.delaxes(ax)

plt.tight_layout()
plt.show()

# At this point I'd explore how other variables ineract with checkindate / _day. This can be done faster with matrix pair plots, but it's compute intensice
# so I'd most likely require spark for that, better compute resources.


# ============= Scenario 1: Quarterly average (in previous year) =============

# I won't built in the transformation in the dataset per se, as this will only be used in a by-scenarrio basis, so no need to make the dataser larger for dowsntream analysis.

# Scenario 1 uses the same quarter in the previous year as the demand baseline.
# For each tank in 2025 Q2, I estimate consumption rate from 2024 Q2 and then
# apply days_to_empty = current_inventory / consumption_rate.
 
 # Calculations
s1 = daily_last.copy()

# Calendar fields
s1["year"] = s1["checkin_day"].dt.year
s1["quarter"] = s1["checkin_day"].dt.quarter

# Treat inventory drops as dispensed product
s1["dispensed_gallons"] = np.where(
    s1["inventory_delta"] < 0,
    -s1["inventory_delta"],
    0
)

# Quarter start date for plotting
s1["quarter_start"] = pd.to_datetime(
    s1["year"].astype(str) + "-" +
    ((s1["quarter"] - 1) * 3 + 1).astype(str).str.zfill(2) + "-01",
    utc=True
)

# Quarterly actual rate per tank
quarter_actual = (
    s1.groupby(["id", "year", "quarter", "quarter_start"], as_index=False)
      .agg(
          total_dispensed_gallons=("dispensed_gallons", "sum"),
          days_observed=("checkin_day", "nunique")
      )
)

quarter_actual["actual_rate_gpd"] = (
    quarter_actual["total_dispensed_gallons"] / quarter_actual["days_observed"]
)

# Scenario 1 prediction:
# previous year's same-quarter actual rate becomes current year's predicted rate
quarter_pred = quarter_actual[[
    "id", "year", "quarter", "actual_rate_gpd"
]].copy()

quarter_pred["year"] = quarter_pred["year"] + 1
quarter_pred = quarter_pred.rename(columns={"actual_rate_gpd": "predicted_rate_gpd_s1"})

# Join actual + predicted
scenario1_quarterly = quarter_actual.merge(
    quarter_pred,
    on=["id", "year", "quarter"],
    how="left"
)

scenario1_quarterly = scenario1_quarterly.sort_values(["id", "year", "quarter"]).copy()

scenario1_quarterly.head()


# plot prep

tank_ids = ["T761", "T767"]

plot_s1 = scenario1_quarterly.loc[
    scenario1_quarterly["id"].isin(tank_ids)
].copy()

plot_s1 = plot_s1[[
    "id",
    "year",
    "quarter",
    "quarter_start",
    "actual_rate_gpd",
    "predicted_rate_gpd_s1"
]].sort_values(["id", "quarter_start"])

plot_s1.head(10)

# Byplot, quarterly for only two tanks
fig, axes = plt.subplots(1, 2, figsize=(16, 5), sharey=True)

for ax, tank_id in zip(axes, tank_ids):
    tank_df = plot_s1.loc[plot_s1["id"] == tank_id].sort_values("quarter_start").copy()

    ax.plot(
        tank_df["quarter_start"],
        tank_df["actual_rate_gpd"],
        marker="o",
        label="Actual quarterly rate"
    )

    ax.plot(
        tank_df["quarter_start"],
        tank_df["predicted_rate_gpd_s1"],
        marker="o",
        linestyle="--",
        label="Predicted quarterly rate - Scenario 1"
    )

    ax.set_title(f"Tank {tank_id}")
    ax.set_xlabel("Quarter")
    ax.tick_params(axis="x", rotation=45)

axes[0].set_ylabel("Gallons per day")
axes[0].legend()
plt.suptitle("Scenario 1: Actual vs Predicted Quarterly Consumption Rate")
plt.tight_layout()
plt.show()

# With the forecasting done, compared through the different time-based scenarios, the next step is to show the 
# user how much product is left in each tank so refilling can be planned accordingly. A reliable error margin also needs to be deviced here.
# Stopping here the forecast/product left 
# excerise

# =========================================================
# ========= Considerations for Productionization ==========
# =========================================================

# Confirm source-data contract and schema stability, including field names, data types, timestamp behavior, and expected 
# refresh cadence.

# Convert the exploratory preparation logic in this script into a reusable cleaning/transformation pipeline with 
# explicit input/output definitions.

# Add validation checks at each major transformation step, including nulls, duplicate behavior, timestamp parsing, 
# tank-level grain consistency, and inventory-field plausibility.

# Define error handling and logging for malformed records, missing required fields, unexpected schema changes, and 
# failed transformations.

# Document assumptions, business rules, and transformation logic so the pipeline is maintainable and traceable 
# by analytics/data engineering teams.

# Package dependencies and runtime instructions to support reproducibility across development, testing, and 
# production environments.

# Add test cases and sample validation outputs to confirm that forecast inputs are stable and consistent before 
# downstream scenario calculations are run.

# Version the solution in source control with clear commit history and supporting documentation for deployment 
# and future iteration.