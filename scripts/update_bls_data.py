# ECON 8320 Semester Project
# US Labor Statistics Dashboard
# Data Collection Script

# Import packages
import os
from pathlib import Path

import requests
import pandas as pd


# ----------------------------------
# STEP 1: Identify BLS data series
# ----------------------------------

series = {
    "CES0000000001": "Nonfarm_Employment",
    "LNS14000000": "Unemployment_Rate",
    "LNS11300000": "Participation_Rate",
    "LNS12300000": "Employment_Population_Ratio",
    "CES0500000003": "Hourly_Earnings",
    "CES0500000002": "Weekly_Hours"
}


# ----------------------------------
# STEP 2: Connect to the BLS API
# ----------------------------------

url = "https://api.bls.gov/publicAPI/v2/timeseries/data/"

api_key = os.environ.get("BLS_API_KEY")

if not api_key:
    raise RuntimeError(
        "BLS_API_KEY is missing. Set your API key in the terminal."
    )

current_year = pd.Timestamp.today().year

payload = {
    "seriesid": list(series.keys()),
    "startyear": str(current_year - 3),
    "endyear": str(current_year),
    "registrationkey": api_key
}


# ----------------------------------
# STEP 3: Download the data
# ----------------------------------

print("Connecting to the BLS API...")

response = requests.post(
    url,
    json=payload,
    timeout=60
)

response.raise_for_status()

data = response.json()

if data.get("status") != "REQUEST_SUCCEEDED":
    raise RuntimeError(
        f"BLS API error: {data.get('message')}"
    )

print("Data downloaded successfully!")

# Check which BLS series were returned
print("\nSeries returned by BLS:")

for item in data["Results"]["series"]:
    print(item["seriesID"], "Observations:", len(item["data"]))


# ----------------------------------
# STEP 4: Organize the data
# ----------------------------------

records = []

for item in data["Results"]["series"]:

    series_id = item["seriesID"]

    variable_name = series[series_id]

    for observation in item["data"]:

        period = observation["period"]

        # Only keep monthly data
        if period.startswith("M") and period != "M13":

            year = observation["year"]

            month = period[1:]

            date = f"{year}-{month}-01"

            value = pd.to_numeric(
                observation["value"].replace(",", ""),
                errors="coerce")

            records.append({
                "Date": date,
                "Variable": variable_name,
                "Value": value
            })


# ----------------------------------
# STEP 5: Create a DataFrame
# ----------------------------------

df = pd.DataFrame(records)

if df.empty:
    raise RuntimeError("No monthly data was returned.")

df = df.pivot(
    index="Date",
    columns="Variable",
    values="Value"
).reset_index()

df.columns.name = None

df = df.sort_values("Date")


# ----------------------------------
# STEP 6: Save the data
# ----------------------------------

# Find the main project folder
project_folder = Path(__file__).resolve().parent.parent

# Identify where the CSV should be saved
data_folder = project_folder / "data"

data_folder.mkdir(
    parents=True,
    exist_ok=True
)

file_path = data_folder / "labor_data.csv"

# ----------------------------------
# PRESERVE HISTORICAL DATA
# ----------------------------------

if file_path.exists():

    old_data = pd.read_csv(file_path)

    # Use Date as the index for both datasets
    old_data = old_data.set_index("Date")

    new_data = df.set_index("Date")

    # Keep existing values when new data is missing
    # Use newly released values when available
    updated_data = new_data.combine_first(old_data)

    # Convert back to a regular table
    df = updated_data.reset_index()

    # Sort by date
    df = df.sort_values("Date")

# ----------------------------------
# DATA QUALITY CHECK
# ----------------------------------

# Make sure all required columns exist
required_columns = [
    "Date",
    "Nonfarm_Employment",
    "Unemployment_Rate",
    "Participation_Rate",
    "Employment_Population_Ratio",
    "Hourly_Earnings",
    "Weekly_Hours"
]

missing_columns = [
    column
    for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

# Make sure there are no duplicate months
if df["Date"].duplicated().any():
    raise ValueError(
        "Duplicate dates found in the dataset."
    )

# Make sure at least one year of data exists
if len(df) < 12:
    raise ValueError(
        "Dataset contains fewer than 12 months."
    )

print("Data quality checks passed!")

# Save CSV
df.to_csv(
    file_path,
    index=False
)


# ----------------------------------
# STEP 7: Confirm completion
# ----------------------------------

print("\nLabor statistics saved successfully!")

print("\nMost recent observations:")

print(df.tail())

print("\nFile saved to:")

print(file_path)

