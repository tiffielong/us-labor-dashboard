import streamlit as st
import pandas as pd

# Set up dashboard
st.set_page_config(
    page_title="US Labor Market Dashboard",
    layout="wide"
)

# Dashboard title
st.title("💜 US Labor Market Dashboard")

st.markdown(
    "**Employment • Unemployment • Wages • Workforce Trends**"
)

st.caption(
    "Data Source: U.S. Bureau of Labor Statistics"
)

st.divider()


# Load the data
df = pd.read_csv(
    "data/labor_data.csv",
    parse_dates=["Date"]
)

# Organize by date
df = df.sort_values("Date")

# ---------------------------------
# INTERACTIVE DATE FILTER
# ---------------------------------

st.sidebar.header("Dashboard Filters")

start_date = st.sidebar.date_input(
    "Start Date",
    value=df["Date"].min().date(),
    min_value=df["Date"].min().date(),
    max_value=df["Date"].max().date()
)

end_date = st.sidebar.date_input(
    "End Date",
    value=df["Date"].max().date(),
    min_value=df["Date"].min().date(),
    max_value=df["Date"].max().date()
)

# Filter the data based on selected dates
filtered_df = df[
    (df["Date"].dt.date >= start_date) &
    (df["Date"].dt.date <= end_date)
]

if start_date > end_date:
    st.error("Start Date must be before End Date.")
    st.stop()

if filtered_df.empty:
    st.warning("No data is available for the selected dates.")
    st.stop()

# Get the most recent data
latest = df.iloc[-1]

# Show the latest reporting month
latest_month = df["Date"].max().strftime("%B %Y")

st.caption(
    f"Latest available reporting month: {latest_month}"
)

# ---------------------------------
# CALCULATE MONTHLY CHANGES
# ---------------------------------

# Get the previous month's data
previous = df.iloc[-2]

# Calculate changes
unemployment_change = (
    latest["Unemployment_Rate"] -
    previous["Unemployment_Rate"]
)

employment_change = (
    latest["Nonfarm_Employment"] -
    previous["Nonfarm_Employment"]
)

earnings_change = (
    latest["Hourly_Earnings"] -
    previous["Hourly_Earnings"]
)

participation_change = (
    latest["Participation_Rate"] -
    previous["Participation_Rate"]
)

# ---------------------------------
# SUMMARY CARDS
# ---------------------------------

st.subheader("Latest Labor Market Statistics")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Unemployment Rate",
        f"{latest['Unemployment_Rate']:.1f}%",
        delta=f"{unemployment_change:+.1f} pp",
        delta_color="inverse"
    )

with col2:
    st.metric(
        "Nonfarm Employment",
        f"{latest['Nonfarm_Employment']:,.0f} thousand",
        delta=f"{employment_change * 1000:+,.0f} jobs"
    )

with col3:
    st.metric(
        "Average Hourly Earnings",
        f"${latest['Hourly_Earnings']:.2f}",
        delta=f"${earnings_change:+.2f}"
    )

with col4:
    st.metric(
        "Labor Force Participation",
        f"{latest['Participation_Rate']:.1f}%",
        delta=f"{participation_change:+.1f} pp"
    )


# ---------------------------------
# UNEMPLOYMENT GRAPH
# ---------------------------------

st.subheader("Unemployment Rate Over Time")

chart_data = filtered_df.set_index("Date")[
    "Unemployment_Rate"
]

st.line_chart(
    chart_data,
    color="#7041A6"
)

# ---------------------------------
# NONFARM EMPLOYMENT GRAPH
# ---------------------------------

st.subheader("Total Nonfarm Employment Over Time")

st.line_chart(
    filtered_df.set_index("Date")["Nonfarm_Employment"],
    color="#A77BD8"
)

st.caption(
    "Total nonfarm employment is measured in thousands of jobs."
)

# ---------------------------------
# LABOR FORCE GRAPH
# ---------------------------------

st.subheader("Labor Force Participation and Employment")

st.line_chart(
    filtered_df.set_index("Date")[
        ["Participation_Rate", "Employment_Population_Ratio"]
    ],
    color=["#7041A6", "#D98DB3"]
)

st.caption(
    "Both indicators are measured as percentages."
)

# ---------------------------------
# HOURLY EARNINGS GRAPH
# ---------------------------------

st.subheader("Average Hourly Earnings Over Time")

st.line_chart(
    filtered_df.set_index("Date")["Hourly_Earnings"],
    color="#D98DB3"
)

st.caption(
    "Average hourly earnings are measured in dollars per hour."
)

# ---------------------------------
# WEEKLY HOURS GRAPH
# ---------------------------------

st.subheader("Average Weekly Hours Worked")

st.line_chart(
    filtered_df.set_index("Date")["Weekly_Hours"],
    color="#9670C3"
)

st.caption(
    "Average weekly hours are measured in hours per week."
)

# ---------------------------------
# DATA TABLE
# ---------------------------------

st.subheader("Historical Labor Market Data")

st.dataframe(filtered_df)

# ---------------------------------
# DOWNLOAD DATA
# ---------------------------------

st.download_button(
    label="Download Labor Market Data",
    data=filtered_df.to_csv(index=False),
    file_name="us_labor_statistics.csv",
    mime="text/csv"
)