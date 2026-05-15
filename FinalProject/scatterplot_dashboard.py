from pathlib import Path
import json
import re

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# DATA SOURCES:
# - Scatterplot & Maps: data-table.csv (suicide rates), fbi_state_crime-2010-2024.csv (homicide rates), raw_data-2.csv (healthcare coverage)
# - Line Chart: data-table (1).csv (national suicide trend) and data-table.csv (state suicide trend)
# - Bar Chart (Domestic Violence): ENDGBV__The_Intersection_of_Domestic_Violence,_Race_Ethnicity_and_Sex_20260430.xlsx (optional, Excel file)


OUTPUT_HTML = Path(__file__).with_name("scatterplot_dashboard.html")
DATA_DIR = Path(__file__).with_name("data")
SCATTER_DIV_ID = "violence-exposure-scatter"
LINE_DIV_ID = "us-suicide-rates-line"
PIE_DIV_ID = "insurance-mix-pie"
STATE_YEAR_MAP_DIV_ID = "us-state-year-scroll-map"
COUNTY_MAP_DIV_ID = "county-map"
SUMMARY_DIV_ID = "dashboard-selection-summary"

STATE_ABBREV_TO_NAME = {
  "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California", "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware", "DC": "District of Columbia",
  "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas",
  "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi",
  "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York",
  "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina",
  "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington", "WV": "West Virginia",
  "WI": "Wisconsin", "WY": "Wyoming",
}

STATE_NAME_TO_ABBREV = {state.upper(): abbrev for abbrev, state in STATE_ABBREV_TO_NAME.items()}

STATE_FIPS_MAP = {
    1: "AL", 2: "AK", 4: "AZ", 5: "AR", 6: "CA", 8: "CO", 9: "CT", 10: "DE", 11: "DC",
    12: "FL", 13: "GA", 15: "HI", 16: "ID", 17: "IL", 18: "IN", 19: "IA", 20: "KS",
    21: "KY", 22: "LA", 23: "ME", 24: "MD", 25: "MA", 26: "MI", 27: "MN", 28: "MS",
    29: "MO", 30: "MT", 31: "NE", 32: "NV", 33: "NH", 34: "NJ", 35: "NM", 36: "NY",
    37: "NC", 38: "ND", 39: "OH", 40: "OK", 41: "OR", 42: "PA", 44: "RI", 45: "SC",
    46: "SD", 47: "TN", 48: "TX", 49: "UT", 50: "VT", 51: "VA", 53: "WA", 54: "WV",
    55: "WI", 56: "WY", 72: "PR",
}


def data_file(name: str) -> Path:
  path = DATA_DIR / name
  if path.exists():
    return path
  return Path(__file__).with_name(name)


def build_data() -> pd.DataFrame:
  suicide_df = pd.read_csv(data_file("data-table.csv"))
  suicide_df["Year"] = pd.to_numeric(suicide_df["Year"], errors="coerce")
  latest_year = suicide_df["Year"].max()
  suicide_df = suicide_df[(suicide_df["Year"] == latest_year) & (suicide_df["Location"] != "District of Columbia")].copy()
  suicide_df["Location"] = suicide_df["Location"].astype(str).str.strip()
  suicide_df["state_abbrev"] = suicide_df["Location"].str.upper().map(STATE_NAME_TO_ABBREV)
  suicide_df = suicide_df[suicide_df["state_abbrev"].notna()].copy()
  suicide_df["Suicide Rate"] = pd.to_numeric(suicide_df["Age-Adjusted Death Rate"], errors="coerce")
  suicide_df = suicide_df[["state_abbrev", "Suicide Rate"]]

  homicide_df = pd.read_csv(data_file("fbi_state_crime-2010-2024.csv"))
  homicide_df["state_abbrev"] = homicide_df["state"].astype(str).str.strip().str.upper().map(STATE_NAME_TO_ABBREV)
  homicide_df = homicide_df[homicide_df["year"] == 2024][["state_abbrev", "murder_rate"]].dropna().copy()
  homicide_df = homicide_df.rename(columns={"murder_rate": "Homicide Rate"})

  coverage_df = pd.read_csv(
    data_file("raw_data-2.csv"),
    skiprows=2,
    usecols=[0, 1],
    names=["State", "Employer"],
    encoding="utf-8-sig",
  )
  coverage_df["State"] = coverage_df["State"].astype(str).str.strip().str.upper()
  coverage_df = coverage_df[coverage_df["State"].isin(STATE_NAME_TO_ABBREV)].copy()
  coverage_df["state_abbrev"] = coverage_df["State"].map(STATE_NAME_TO_ABBREV)
  coverage_df["Healthcare Coverage"] = pd.to_numeric(coverage_df["Employer"], errors="coerce") * 100
  coverage_df = coverage_df[["state_abbrev", "Healthcare Coverage"]].dropna()

  uninsured_df = pd.read_csv(data_file("HealthinsurancecoverageUS.csv"))
  uninsured_df = uninsured_df[uninsured_df["Location"].notna()].copy()
  uninsured_df["Location"] = uninsured_df["Location"].astype(str).str.strip().str.upper()
  uninsured_df = uninsured_df[uninsured_df["Location"] != "DISTRICT OF COLUMBIA"].copy()
  uninsured_df["state_abbrev"] = uninsured_df["Location"].map(STATE_NAME_TO_ABBREV)
  uninsured_df = uninsured_df[uninsured_df["state_abbrev"].notna()].copy()

  uninsured_cols = [
    col for col in uninsured_df.columns
    if re.match(r"^\d{4}__Uninsured$", str(col))
  ]
  if uninsured_cols:
    latest_uninsured_col = max(uninsured_cols, key=lambda col: int(str(col).split("__", 1)[0]))
    uninsured_df["Uninsured Rate"] = pd.to_numeric(uninsured_df[latest_uninsured_col], errors="coerce") * 100
  else:
    uninsured_df["Uninsured Rate"] = pd.NA
  uninsured_df = uninsured_df[["state_abbrev", "Uninsured Rate"]].drop_duplicates(subset=["state_abbrev"])

  merged = (
    suicide_df
    .merge(homicide_df, on="state_abbrev", how="inner")
    .merge(coverage_df, on="state_abbrev", how="inner")
    .merge(uninsured_df, on="state_abbrev", how="left")
  )
  merged["State"] = merged["state_abbrev"].map(STATE_ABBREV_TO_NAME)
  merged = merged[["State", "state_abbrev", "Healthcare Coverage", "Uninsured Rate", "Homicide Rate", "Suicide Rate"]].sort_values("State").reset_index(drop=True)
  merged = merged.rename(columns={"state_abbrev": "State Code"})
  return merged


def build_figure(df: pd.DataFrame) -> go.Figure:
  fig = px.scatter(
    df,
    x="Homicide Rate",
    y="Suicide Rate",
    color="Healthcare Coverage",
    size="Healthcare Coverage",
    hover_name="State",
    hover_data={
      "State Code": True,
      "Healthcare Coverage": ":.1f",
      "Uninsured Rate": ":.1f",
      "Homicide Rate": ":.2f",
      "Suicide Rate": ":.2f",
    },
    custom_data=["State", "State Code", "Healthcare Coverage", "Homicide Rate", "Suicide Rate", "Uninsured Rate"],
    color_continuous_scale="Blues",
    title="Violence Exposure and Suicide Burden Across U.S. States",
  )

  fig.update_layout(
    legend_title_text="Healthcare Coverage (%)",
    margin=dict(l=10, r=10, t=60, b=18),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="#0f172a",
    font=dict(family="Georgia, serif", color="#f3f4f6"),
    title_font=dict(color="#f3f4f6", family="Georgia, serif", size=18),
    hoverlabel=dict(bgcolor="#111827", font=dict(color="#f3f4f6")),
    hovermode="closest",
    clickmode="event+select",
  )
  fig.update_traces(
    marker=dict(line=dict(width=1, color="#f3f4f6")),
    selected=dict(marker=dict(color="#1f6feb", opacity=1.0)),
    unselected=dict(marker=dict(opacity=0.25)),
  )

  fig.update_xaxes(
    gridcolor='rgba(255,255,255,0.08)',
    zerolinecolor='rgba(255,255,255,0.15)',
    title_text="Homicide Rate",
  )

  fig.update_yaxes(
    gridcolor='rgba(255,255,255,0.08)',
    zerolinecolor='rgba(255,255,255,0.15)',
    title_text="Suicide Rate",
  )

  return fig


def _float_or_none(value) -> float | None:
  if pd.isna(value):
    return None
  return float(value)


def build_line_trend_data() -> dict[str, object]:
  national_df = pd.read_csv(data_file("data-table (1).csv"))
  national_df["Year"] = pd.to_numeric(national_df["Year"], errors="coerce")
  national_df["Rate per 100,000"] = pd.to_numeric(national_df["Rate per 100,000"], errors="coerce")
  national_window = national_df[national_df["Year"].between(2014, 2023)].sort_values("Year").copy()

  gini_df = pd.read_csv(data_file("suicide-rate-vs-income-inequality.csv"))
  gini_us = gini_df[gini_df["Entity"] == "United States"].copy()
  gini_us["Year"] = pd.to_numeric(gini_us["Year"], errors="coerce")
  gini_us["Gini coefficient"] = pd.to_numeric(gini_us["Gini coefficient"], errors="coerce")
  gini_window = gini_us[gini_us["Year"].between(2014, 2023)].sort_values("Year").copy()

  state_df = pd.read_csv(data_file("data-table.csv"))
  state_df["Year"] = pd.to_numeric(state_df["Year"], errors="coerce")
  state_df["Age-Adjusted Death Rate"] = pd.to_numeric(state_df["Age-Adjusted Death Rate"], errors="coerce")
  state_df["Location"] = state_df["Location"].astype(str).str.strip().str.upper()
  state_df = state_df[state_df["Location"] != "District of Columbia"].copy()
  state_df["state_abbrev"] = state_df["Location"].map(STATE_NAME_TO_ABBREV)
  state_df = state_df[state_df["state_abbrev"].notna()].copy()
  state_df = state_df[state_df["Year"].between(2014, 2023)].copy()

  years = [int(year) for year in national_window["Year"].tolist()]
  state_pivot = (
    state_df.pivot_table(index="Year", columns="state_abbrev", values="Age-Adjusted Death Rate", aggfunc="mean")
    .reindex(years)
  )

  state_trends = {
    code: [_float_or_none(value) for value in state_pivot[code].tolist()] if code in state_pivot.columns else [None] * len(years)
    for code in STATE_ABBREV_TO_NAME
  }

  return {
    "years": years,
    "national": [_float_or_none(value) for value in national_window["Rate per 100,000"].tolist()],
    "gini": [_float_or_none(value) for value in gini_window["Gini coefficient"].tolist()],
    "states": state_trends,
    "yaxis_range": [
      float(pd.concat([national_window["Rate per 100,000"], state_pivot.stack()]).min()) - 1,
      float(pd.concat([national_window["Rate per 100,000"], state_pivot.stack()]).max()) + 1,
    ],
    "yaxis2_range": [
      float(gini_window["Gini coefficient"].min()) - 0.01,
      float(gini_window["Gini coefficient"].max()) + 0.01,
    ],
  }


def build_line_figure(trend_data: dict[str, object]) -> go.Figure:
  years = list(trend_data.get("years", []))
  national = list(trend_data.get("national", []))
  gini = list(trend_data.get("gini", []))
  yaxis_range = trend_data.get("yaxis_range", None)
  yaxis2_range = trend_data.get("yaxis2_range", None)

  fig = go.Figure()
  fig.add_trace(
    go.Scatter(
      x=years,
      y=national,
      mode="lines+markers",
      name="National Suicide Rate",
      line=dict(color="crimson", width=3),
      marker=dict(size=7),
      opacity=0.35,
      hovertemplate="Year %{x}<br>National rate: %{y:.1f}<extra></extra>",
    )
  )
  fig.add_trace(
    go.Scatter(
      x=years,
      y=gini,
      mode="lines+markers",
      name="Gini Coefficient",
      line=dict(color="darkorange", width=3),
      marker=dict(size=7),
      yaxis="y2",
      hovertemplate="Year %{x}<br>Gini coefficient: %{y:.3f}<extra></extra>",
    )
  )
  fig.add_trace(
    go.Scatter(
      x=years,
      y=[None] * len(years),
      mode="lines+markers",
      name="Selected States Average",
      line=dict(color="#60a5fa", width=4, dash="dot"),
      marker=dict(size=7),
      visible=False,
      opacity=0,
      hovertemplate="Year %{x}<br>Selected states average: %{y:.1f}<extra></extra>",
    )
  )
  fig.update_layout(
    title="National Suicide Trends Compared to Income Inequality",
    xaxis_title="Year",
    yaxis=dict(
      title=dict(text="Suicide Rate (per 100,000)", font=dict(color="crimson")),
      tickfont=dict(color="crimson"),
      range=yaxis_range,
      fixedrange=True,
      autorange=False,
    ),
    yaxis2=dict(
      title=dict(text="Gini Coefficient (Income Inequality)", font=dict(color="darkorange")),
      tickfont=dict(color="darkorange"),
      overlaying="y",
      side="right",
      range=yaxis2_range,
      fixedrange=True,
      autorange=False,
    ),
    template="plotly_white",
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=0.98, xanchor="left", x=0),
    height=380,
    margin=dict(l=8, r=8, t=58, b=12),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="#0f172a",
    font=dict(family="Georgia, serif", color="#f3f4f6"),
    title_font=dict(color="#f3f4f6", family="Georgia, serif", size=16),
    hoverlabel=dict(bgcolor="#111827", font=dict(color="#f3f4f6")),
  )
  fig.update_xaxes(
    gridcolor='rgba(255,255,255,0.08)',
    zerolinecolor='rgba(255,255,255,0.15)'
  )

  fig.update_yaxes(
    gridcolor='rgba(255,255,255,0.08)',
    zerolinecolor='rgba(255,255,255,0.15)'
  )

  return fig


def build_state_suicide_heatmap() -> go.Figure:
  """
  Build a heatmap showing suicide rates by state over time.
  Years on x-axis, states on y-axis, with color representing suicide rate.
  """
  df = pd.read_csv(data_file("data-table.csv"))
  df["Year"] = pd.to_numeric(df["Year"], errors="coerce")
  df["Age-Adjusted Death Rate"] = pd.to_numeric(df["Age-Adjusted Death Rate"], errors="coerce")
  df["Location"] = df["Location"].astype(str).str.strip()
  
  # Exclude District of Columbia
  df = df[df["Location"] != "District of Columbia"].copy()
  
  # Convert state names to abbreviations
  df["location_upper"] = df["Location"].str.upper()
  df["state_abbrev"] = df["location_upper"].map(STATE_NAME_TO_ABBREV)
  df = df[df["state_abbrev"].notna()].copy()
  
  # Filter for years 2010 and forward to show meaningful trends
  df = df[df["Year"] >= 2010].copy()
  df = df.dropna(subset=["Year", "Age-Adjusted Death Rate"])
  
  # Pivot to create matrix: states as rows, years as columns
  pivot_df = df.pivot_table(
    index="state_abbrev",
    columns="Year",
    values="Age-Adjusted Death Rate",
    aggfunc="mean"
  )
  
  # Sort states alphabetically
  pivot_df = pivot_df.sort_index()
  
  if pivot_df.empty:
    # Return empty figure if no data
    fig = go.Figure()
    fig.update_layout(
      title="U.S. Suicide Rates by State Over Time",
      xaxis_title="Year",
      yaxis_title="State",
      margin=dict(l=60, r=8, t=58, b=8),
      height=600,
      paper_bgcolor="rgba(0,0,0,0)",
      plot_bgcolor="#0f172a",
      font=dict(family="Georgia, serif", color="#f3f4f6"),
      title_font=dict(color="#f3f4f6", family="Georgia, serif", size=16),
    )
    return fig
  
  # Create heatmap
  fig = go.Figure(data=go.Heatmap(
    z=pivot_df.values,
    x=pivot_df.columns,
    y=pivot_df.index,
    colorscale="YlOrRd",
    colorbar=dict(
      title="Suicide Rate<br>(per 100k)",
      thickness=15,
      len=0.7,
      tickfont=dict(size=10),
    ),
    hovertemplate="<b>%{y}</b><br>Year: %{x}<br>Suicide Rate: %{z:.1f} per 100k<extra></extra>",
  ))
  
  fig.update_layout(
    title="U.S. Suicide Rates by State Over Time",
    xaxis_title="Year",
    yaxis_title="State",
    margin=dict(l=60, r=8, t=58, b=8),
    height=600,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="#0f172a",
    font=dict(family="Georgia, serif", color="#f3f4f6"),
    title_font=dict(color="#f3f4f6", family="Georgia, serif", size=16),
    hoverlabel=dict(bgcolor="#111827", font=dict(color="#f3f4f6")),
    xaxis=dict(
      tickfont=dict(size=10),
      side="bottom",
    ),
    yaxis=dict(
      tickfont=dict(size=9),
    ),
  )
  
  return fig


def build_state_year_scroll_figure() -> go.Figure:
  df = pd.read_csv(data_file("data-table-2.csv"))
  df = df[df["Location"] != "District of Columbia"].copy()
  df["YEAR"] = pd.to_numeric(df["YEAR"], errors="coerce")
  df["Death Rate"] = pd.to_numeric(df["Death Rate"], errors="coerce")
  df["Deaths"] = pd.to_numeric(df.get("Deaths"), errors="coerce")
  df["location_clean"] = df["Location"].astype(str).str.strip()
  df["location_upper"] = df["location_clean"].str.upper()
  df["state_abbrev"] = df["location_upper"].map(STATE_NAME_TO_ABBREV)
  df.loc[df["state_abbrev"].isna() & df["location_upper"].isin(STATE_ABBREV_TO_NAME), "state_abbrev"] = df["location_upper"]
  df = df.dropna(subset=["YEAR", "Death Rate", "state_abbrev"]).copy()
  df = df[df["state_abbrev"].isin(STATE_ABBREV_TO_NAME)].copy()

  if df.empty:
    empty = go.Figure()
    empty.update_layout(
      title="U.S. Suicide Rates by State Over Time",
      margin=dict(l=8, r=8, t=60, b=8),
      paper_bgcolor="rgba(0,0,0,0)",
      plot_bgcolor="#0f172a",
      font=dict(family="Georgia, serif", color="#f3f4f6"),
    )
    return empty

  fig = px.choropleth(
    df,
    locations="state_abbrev",
    locationmode="USA-states",
    color="Death Rate",
    scope="usa",
    color_continuous_scale="YlOrRd",
    range_color=(float(df["Death Rate"].min()), float(df["Death Rate"].max())),
    hover_name="state_abbrev",
    hover_data={"YEAR": True, "Deaths": ":,.0f", "Death Rate": ":.1f", "state_abbrev": False},
    labels={"Death Rate": "Suicide rate per 100k"},
    title="U.S. Suicide Rates by State (Latest Year)",
  )
  fig.update_layout(
    margin=dict(l=8, r=8, t=58, b=8),
    height=430,
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Georgia, serif", color="#f3f4f6"),
    title_font=dict(color="#f3f4f6", family="Georgia, serif", size=14),
    hoverlabel=dict(bgcolor="#111827", font=dict(color="#f3f4f6")),
    geo=dict(showlakes=True, lakecolor="#111827", bgcolor="#0f172a"),
    coloraxis_colorbar=dict(title="Rate"),
  )
  return fig


def build_state_pie_data() -> dict:
  """
  Build a lookup dict: {location_key: {year: {category: value, ...}, ...}, ...}
  location_key is 'US' for United States and the 2-letter abbreviation for states.
  """
  STATE_NAME_TO_ABBREV = {
    "United States": "US",
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR",
    "California": "CA", "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE",
    "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID",
    "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS",
    "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME", "Maryland": "MD",
    "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS",
    "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV",
    "New Hampshire": "NH", "New Jersey": "NJ", "New Mexico": "NM", "New York": "NY",
    "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK",
    "Oregon": "OR", "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC",
    "South Dakota": "SD", "Tennessee": "TN", "Texas": "TX", "Utah": "UT",
    "Vermont": "VT", "Virginia": "VA", "Washington": "WA", "West Virginia": "WV",
    "Wisconsin": "WI", "Wyoming": "WY",
  }
  coverage_df = pd.read_csv(data_file("HealthinsurancecoverageUS.csv"))
  coverage_df = coverage_df[coverage_df["Location"].notna()].copy()
  coverage_df["Location"] = coverage_df["Location"].astype(str).str.strip()
  pattern = re.compile(r"^(\d{4})__(.+)$")
  category_order = ["Employer", "Non-Group", "Medicaid", "Medicare", "Military", "Uninsured"]

  result: dict = {}
  for _, row in coverage_df.iterrows():
    loc = str(row["Location"])
    key = STATE_NAME_TO_ABBREV.get(loc)
    if key is None:
      continue
    year_data: dict = {}
    for col in coverage_df.columns:
      m = pattern.match(str(col))
      if not m:
        continue
      year, cat = m.groups()
      if cat.strip().lower() == "total":
        continue
      val = pd.to_numeric(pd.Series([row[col]]), errors="coerce").iloc[0]
      if pd.isna(val):
        continue
      year_data.setdefault(year, {})[cat] = round(float(val), 6)
    # sort categories
    for year, cats in year_data.items():
      ordered = {c: cats[c] for c in category_order if c in cats}
      ordered.update({c: cats[c] for c in cats if c not in category_order})
      year_data[year] = ordered
    result[key] = year_data
  return result


def build_insurance_pie_figure() -> go.Figure:
  """
  Build a year-switchable pie chart for U.S. insurance coverage mix.
  """
  coverage_df = pd.read_csv(data_file("HealthinsurancecoverageUS.csv"))
  coverage_df = coverage_df[coverage_df["Location"].notna()].copy()
  coverage_df["Location"] = coverage_df["Location"].astype(str).str.strip()

  selected_location = "United States"
  if selected_location not in coverage_df["Location"].values:
    selected_location = str(coverage_df["Location"].iloc[0])

  row = coverage_df.loc[coverage_df["Location"] == selected_location].iloc[0]
  pattern = re.compile(r"^(\d{4})__(.+)$")
  coverage_by_year: dict[str, list[tuple[str, float]]] = {}

  for col in coverage_df.columns:
    match = pattern.match(str(col))
    if not match:
      continue

    year, coverage_type = match.groups()
    if coverage_type.strip().lower() == "total":
      continue

    value = pd.to_numeric(pd.Series([row[col]]), errors="coerce").iloc[0]
    if pd.isna(value):
      continue

    coverage_by_year.setdefault(year, []).append((coverage_type, float(value)))

  category_order = ["Employer", "Non-Group", "Medicaid", "Medicare", "Military", "Uninsured"]
  years = sorted(coverage_by_year.keys(), key=lambda year: int(year))

  if not years:
    fig = go.Figure()
    fig.update_layout(
      title="Health Insurance Breakdown (National)",
      paper_bgcolor="rgba(0,0,0,0)",
      plot_bgcolor="#0f172a",
      font=dict(family="Georgia, serif", color="#f3f4f6"),
    )
    return fig

  latest_year = years[-1]
  items = coverage_by_year[latest_year]
  ordered = [item for cat in category_order for item in items if item[0] == cat]
  extras = [item for item in items if item[0] not in category_order]
  ordered_items = ordered + extras

  fig = go.Figure(go.Pie(
    labels=[item[0] for item in ordered_items],
    values=[item[1] for item in ordered_items],
    name=latest_year,
    textinfo="label+percent",
    sort=False,
    hole=0.28,
    hovertemplate="%{label}<br>%{percent}<extra></extra>",
  ))

  fig.update_layout(
    title=f"Health Insurance Breakdown (National) - {latest_year}",
    margin=dict(l=8, r=8, t=58, b=8),
    height=420,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="#0f172a",
    font=dict(family="Georgia, serif", color="#f3f4f6"),
    title_font=dict(color="#f3f4f6", family="Georgia, serif", size=14),
    hoverlabel=dict(bgcolor="#111827", font=dict(color="#f3f4f6")),
    showlegend=False,
  )

  return fig


def build_map_figures() -> tuple[go.Figure, go.Figure, go.Figure]:
    state_abbrev = {
        "ALABAMA": "AL", "ALASKA": "AK", "ARIZONA": "AZ", "ARKANSAS": "AR",
        "CALIFORNIA": "CA", "COLORADO": "CO", "CONNECTICUT": "CT", "DELAWARE": "DE",
        "FLORIDA": "FL", "GEORGIA": "GA", "HAWAII": "HI", "IDAHO": "ID",
        "ILLINOIS": "IL", "INDIANA": "IN", "IOWA": "IA", "KANSAS": "KS",
        "KENTUCKY": "KY", "LOUISIANA": "LA", "MAINE": "ME", "MARYLAND": "MD",
        "MASSACHUSETTS": "MA", "MICHIGAN": "MI", "MINNESOTA": "MN", "MISSISSIPPI": "MS",
        "MISSOURI": "MO", "MONTANA": "MT", "NEBRASKA": "NE", "NEVADA": "NV",
        "NEW HAMPSHIRE": "NH", "NEW JERSEY": "NJ", "NEW MEXICO": "NM", "NEW YORK": "NY",
        "NORTH CAROLINA": "NC", "NORTH DAKOTA": "ND", "OHIO": "OH", "Oklahoma": "OK",
        "OREGON": "OR", "PENNSYLVANIA": "PA", "RHODE ISLAND": "RI", "SOUTH CAROLINA": "SC",
        "SOUTH DAKOTA": "SD", "TENNESSEE": "TN", "TEXAS": "TX", "UTAH": "UT",
        "VERMONT": "VT", "VIRGINIA": "VA", "WASHINGTON": "WA", "WEST VIRGINIA": "WV",
        "WISCONSIN": "WI", "WYOMING": "WY",
    }
    name_to_abbrev = {
        "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR",
        "California": "CA", "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE",
        "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID",
        "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS",
        "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME", "Maryland": "MD",
        "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS",
        "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV",
        "New Hampshire": "NH", "New Jersey": "NJ", "New Mexico": "NM", "New York": "NY",
        "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK",
        "Oregon": "OR", "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC",
        "South Dakota": "SD", "Tennessee": "TN", "Texas": "TX", "Utah": "UT",
        "Vermont": "VT", "Virginia": "VA", "Washington": "WA", "West Virginia": "WV",
        "Wisconsin": "WI", "Wyoming": "WY",
    }

    df_suicide = pd.read_csv(data_file("data-table-2.csv"))
    df_suicide = df_suicide[df_suicide["Location"] != "District of Columbia"].copy()
    df_suicide["Death Rate"] = pd.to_numeric(df_suicide["Death Rate"], errors="coerce")
    df_suicide = df_suicide.rename(columns={"Location": "state_abbrev", "Death Rate": "Suicide_Rate", "YEAR": "year"})
    df_suicide_2024 = df_suicide[df_suicide["year"] == 2024][["state_abbrev", "Suicide_Rate"]].copy()

    df_fbi = pd.read_csv(data_file("fbi_state_crime-2010-2024.csv"))
    df_fbi["state_abbrev"] = df_fbi["state"].map(state_abbrev)
    df_fbi_2024 = df_fbi[df_fbi["year"] == 2024][["state_abbrev", "murder_rate"]].dropna().copy()

    df_kff = pd.read_csv(data_file("raw_data-2.csv"), skiprows=2, usecols=[0, 1], names=["State", "Employer_Coverage"], encoding="utf-8-sig")
    df_kff = df_kff[df_kff["State"].isin(name_to_abbrev.keys())].copy()
    df_kff["state_abbrev"] = df_kff["State"].map(name_to_abbrev)
    df_kff["Employer_Coverage"] = pd.to_numeric(df_kff["Employer_Coverage"], errors="coerce")
    df_kff["Employer_Coverage_Pct"] = (df_kff["Employer_Coverage"] * 100).round(1)
    df_kff_2024 = df_kff[["state_abbrev", "Employer_Coverage_Pct"]].dropna().copy()

    merged = df_suicide_2024.merge(df_fbi_2024, on="state_abbrev", how="inner").merge(df_kff_2024, on="state_abbrev", how="inner")
    common_geo = dict(scope="usa", showlakes=True, lakecolor="lightblue")
    common_layout = dict(
      margin=dict(l=6, r=6, t=40, b=6),
      paper_bgcolor="rgba(0,0,0,0)",
      font=dict(family="Georgia, serif", color="#f3f4f6"),
      title_font=dict(color="#f3f4f6", family="Georgia, serif", size=14),
      hoverlabel=dict(bgcolor="#111827", font=dict(color="#f3f4f6")),
    )

    fig_suicide = go.Figure(data=go.Choropleth(locations=merged["state_abbrev"], z=merged["Suicide_Rate"], locationmode="USA-states", colorscale="YlOrRd", colorbar=dict(title="Rate", len=0.75), hovertemplate="<b>%{location}</b><br>Suicide Rate: %{z:.1f} per 100k<extra></extra>"))
    fig_suicide.update_geos(**common_geo)
    fig_suicide.update_layout(title="Regional Suicide Burden", **common_layout)

    fig_murder = go.Figure(data=go.Choropleth(locations=merged["state_abbrev"], z=merged["murder_rate"], locationmode="USA-states", colorscale="Purples", colorbar=dict(title="Rate", len=0.75), hovertemplate="<b>%{location}</b><br>Murder Rate: %{z:.2f} per 100k<extra></extra>"))
    fig_murder.update_geos(**common_geo)
    fig_murder.update_layout(title="Violence Exposure", **common_layout)

    fig_coverage = go.Figure(data=go.Choropleth(locations=merged["state_abbrev"], z=merged["Employer_Coverage_Pct"], locationmode="USA-states", colorscale="Blues", colorbar=dict(title="%", len=0.75), hovertemplate="<b>%{location}</b><br>Employer Coverage: %{z:.1f}%<extra></extra>"))
    fig_coverage.update_geos(**common_geo)
    fig_coverage.update_layout(title="Healthcare Access", **common_layout)
    
    for fig in [fig_suicide, fig_murder, fig_coverage]:
      fig.update_geos(
        bgcolor='#0f172a',
        lakecolor='#111827'
      )
    return fig_suicide, fig_murder, fig_coverage


def build_domestic_violence_figure() -> go.Figure | None:
    path = data_file("ENDGBV__The_Intersection_of_Domestic_Violence,_Race_Ethnicity_and_Sex_20260430.xlsx")
    if not path.exists():
        return None

    try:
        df = pd.read_excel(path, sheet_name="Data")
        race_ts = df[
            df["Victim Race"].notna()
            & (df["Victim Race"].astype(str).str.strip() != "")
            & df["Report Date"].notna()
            & (df["Report Date"] >= pd.Timestamp("2020-01-01"))
        ].copy()
        race_ts["Victim Race"] = race_ts["Victim Race"].astype(str).str.strip().str.upper()
        race_ts["Victim Race"] = race_ts["Victim Race"].replace({"AMERICAN INDIAN/ALASKAN NATIVE": "OTHER", "ASIAN / PACIFIC ISLANDER": "OTHER"})
        race_ts["YearMonth"] = race_ts["Report Date"].dt.to_period("M").dt.to_timestamp()
        monthly = race_ts.groupby(["YearMonth", "Victim Race"]).size().unstack(fill_value=0).sort_index()
        race_order = ["BLACK", "WHITE", "OTHER", "WHITE HISPANIC", "BLACK HISPANIC"]
        monthly = monthly.reindex(columns=[c for c in race_order if c in monthly.columns])

        fig = go.Figure()
        color_map = {"WHITE": "#1f77b4", "BLACK": "#ff7f0e", "OTHER": "#9467bd", "HISPANIC": "#d62728", "BLACK HISPANIC": "#17becf", "WHITE HISPANIC": "#8c564b"}
        for race in monthly.columns:
            fig.add_trace(go.Bar(x=monthly.index, y=monthly[race], name=race, marker_color=color_map.get(race, "#7f7f7f")))

            fig.update_layout(
              title="Domestic Violence Victims Over Time by Race/Ethnicity (2020-Present)",
              xaxis_title="Report Month",
              yaxis_title="Number of Victims",
              template="plotly_white",
              hovermode="x unified",
              legend=dict(orientation="h", x=0, y=1.02, xanchor="left", yanchor="bottom"),
              height=280,
              barmode="stack",
              margin=dict(l=8, r=8, t=70, b=8),
              paper_bgcolor="rgba(0,0,0,0)",
              plot_bgcolor="#0f172a",
              font=dict(family="Georgia, serif", color="#f3f4f6"),
              title_font=dict(color="#f3f4f6", family="Georgia, serif", size=14),
              hoverlabel=dict(bgcolor="#111827", font=dict(color="#f3f4f6")),
        )
        return fig
    except Exception as exc:
        print(f"Warning: Could not load domestic violence data: {exc}")
        return None


def compute_kpi_averages(df: pd.DataFrame) -> dict[str, float]:
    return {
        "suicide_rate": float(df["Suicide Rate"].mean()),
        "homicide_rate": float(df["Homicide Rate"].mean()),
        "employer_coverage": float(df["Healthcare Coverage"].mean()),
    }


def build_county_suicide_data() -> pd.DataFrame | None:
  """
  Load county-level suicide mortality data from the Colorado county shapefile.
  Source fields: COUNTY_NAM, COUNTY_FIP, SUICIDE_AD.
  """
  shapefile_path = data_file("Suicide_Mortality_Rate_(Counties).shp")
  
  if not shapefile_path.exists():
    return None
  
  try:
    import shapefile
    
    reader = shapefile.Reader(str(shapefile_path))
    fields = [field[0] for field in reader.fields[1:]]
    
    data = []
    for record in reader.records():
      record_dict = dict(zip(fields, record))
      county_fip = record_dict.get("COUNTY_FIP")
      death_rate = record_dict.get("SUICIDE_AD")
      county_name = record_dict.get("COUNTY_NAM")

      try:
        if county_fip is None or death_rate is None:
          continue
        county_fip_int = int(str(county_fip).strip())
        full_fips = 8000 + county_fip_int
        death_rate_val = float(death_rate)
        county_label = str(county_name).strip().title() if county_name is not None else "Unknown"
        data.append(
          {
            "FIPS": full_fips,
            "County": county_label,
            "Death_Rate": death_rate_val,
            "State_Code": "CO",
          }
        )
      except (ValueError, TypeError):
        continue
    
    if data:
      return pd.DataFrame(data)
  except Exception as e:
    print(f"Error loading county suicide shapefile: {e}")
  
  return None


def build_county_homicide_data() -> pd.DataFrame:
  """
  Load county-level county index (FIPS, county) and optional homicide rates from CSV.
  """
  homicide_path = data_file("Homicides county (1).csv")
  
  if homicide_path.exists():
    try:
      df = pd.read_csv(homicide_path)
      df["FIPS"] = pd.to_numeric(df["FIPS"], errors="coerce").astype("Int64")
      df["Homicide_Rate"] = pd.to_numeric(
        df["Age-Adjusted Death Rate(†) - deaths per 100,000"], 
        errors="coerce"
      )
      df["County"] = df["County"].astype(str).str.strip()
      return df[["FIPS", "County", "Homicide_Rate"]].dropna(subset=["FIPS", "County"])
    except Exception as e:
      print(f"Error loading homicide data: {e}")
  
  return pd.DataFrame()


def build_county_healthcare_by_state() -> pd.DataFrame:
  """
  Create state-to-county healthcare coverage mapping using state-level data.
  Each county inherits its state's healthcare coverage percentage.
  """
  coverage_df = pd.read_csv(
    data_file("raw_data-2.csv"),
    skiprows=2,
    usecols=[0, 1],
    names=["State", "Employer"],
    encoding="utf-8-sig",
  )
  coverage_df["State"] = coverage_df["State"].astype(str).str.strip().str.upper()
  coverage_df = coverage_df[coverage_df["State"].isin(STATE_NAME_TO_ABBREV)].copy()
  coverage_df["state_abbrev"] = coverage_df["State"].map(STATE_NAME_TO_ABBREV)
  coverage_df["Healthcare_Coverage_Pct"] = pd.to_numeric(coverage_df["Employer"], errors="coerce") * 100
  return coverage_df[["state_abbrev", "Healthcare_Coverage_Pct"]].drop_duplicates()


def build_county_enriched_data() -> pd.DataFrame:
  """
  Build county-level dataset used by the county choropleth and drilldown table.
  Suicide rates come from data-table.csv (latest year, state-level nationwide)
  and are distributed across counties using county homicide-rate patterns from
  Homicides county (1).csv. Colorado county-level suicide values from shapefile
  override the modeled values when available.
  """
  county_index_data = build_county_homicide_data()
  healthcare_data = build_county_healthcare_by_state()

  if county_index_data is None or county_index_data.empty:
    return pd.DataFrame()

  county_data = county_index_data[county_index_data["FIPS"] > 0].copy()
  county_data["State_FIPS"] = (county_data["FIPS"] // 1000).astype(int)

  state_fips_map = {
    1: "AL", 2: "AK", 4: "AZ", 5: "AR", 6: "CA", 8: "CO", 9: "CT", 10: "DE", 11: "DC",
    12: "FL", 13: "GA", 15: "HI", 16: "ID", 17: "IL", 18: "IN", 19: "IA", 20: "KS",
    21: "KY", 22: "LA", 23: "ME", 24: "MD", 25: "MA", 26: "MI", 27: "MN", 28: "MS",
    29: "MO", 30: "MT", 31: "NE", 32: "NV", 33: "NH", 34: "NJ", 35: "NM", 36: "NY",
    37: "NC", 38: "ND", 39: "OH", 40: "OK", 41: "OR", 42: "PA", 44: "RI", 45: "SC",
    46: "SD", 47: "TN", 48: "TX", 49: "UT", 50: "VT", 51: "VA", 53: "WA", 54: "WV",
    55: "WI", 56: "WY", 72: "PR",
  }
  county_data["State_Code"] = county_data["State_FIPS"].map(state_fips_map)
  valid_state_codes = set(STATE_ABBREV_TO_NAME.keys()) | {"PR"}
  county_data = county_data[county_data["State_Code"].isin(valid_state_codes)].copy()
  county_data["State_Name"] = county_data["State_Code"].map(STATE_ABBREV_TO_NAME)

  if not healthcare_data.empty:
    healthcare_state = healthcare_data.rename(columns={"state_abbrev": "State_Code"})
    county_data = county_data.merge(healthcare_state, on="State_Code", how="left")
  else:
    county_data["Healthcare_Coverage_Pct"] = None

  state_suicide_df = pd.read_csv(data_file("data-table.csv"))
  state_suicide_df["Year"] = pd.to_numeric(state_suicide_df["Year"], errors="coerce")
  latest_year = state_suicide_df["Year"].max()
  state_suicide_df = state_suicide_df[state_suicide_df["Year"] == latest_year].copy()
  state_suicide_df["Location"] = state_suicide_df["Location"].astype(str).str.strip()
  state_suicide_df["state_abbrev"] = state_suicide_df["Location"].str.upper().map(STATE_NAME_TO_ABBREV)
  state_suicide_df = state_suicide_df[state_suicide_df["state_abbrev"].notna()].copy()
  state_suicide_df["Suicide_Rate"] = pd.to_numeric(state_suicide_df["Age-Adjusted Death Rate"], errors="coerce")
  state_suicide_rates = state_suicide_df[["state_abbrev", "Suicide_Rate"]].dropna()
  state_suicide_rates = state_suicide_rates.rename(columns={"state_abbrev": "State_Code"})
  county_data = county_data.merge(state_suicide_rates, on="State_Code", how="left")

  # Model county-level suicide differences by scaling each state's suicide rate
  # using the county homicide-rate distribution in that state.
  county_data["Homicide_Rate"] = pd.to_numeric(county_data["Homicide_Rate"], errors="coerce")
  state_homicide_mean = (
    county_data.groupby("State_Code", dropna=False)["Homicide_Rate"]
    .mean()
    .rename("State_Homicide_Mean")
    .reset_index()
  )
  county_data = county_data.merge(state_homicide_mean, on="State_Code", how="left")
  county_data["Homicide_Rate_Filled"] = county_data["Homicide_Rate"].fillna(county_data["State_Homicide_Mean"])

  ratio = county_data["Homicide_Rate_Filled"] / county_data["State_Homicide_Mean"]
  ratio = ratio.where(pd.notna(ratio) & (ratio > 0), 1.0).clip(0.35, 2.5)
  county_data["Suicide_Rate"] = county_data["Suicide_Rate"] * ratio
  county_data = county_data.drop(columns=["State_Homicide_Mean", "Homicide_Rate_Filled"], errors="ignore")

  colorado_suicide = build_county_suicide_data()
  if colorado_suicide is not None and not colorado_suicide.empty:
    co_suicide = colorado_suicide.copy()
    co_suicide = co_suicide.rename(columns={"Death_Rate": "Suicide_Rate"})
    county_data = county_data.merge(
      co_suicide[["FIPS", "Suicide_Rate"]],
      on="FIPS",
      how="left",
      suffixes=("", "_co")
    )
    county_data["Suicide_Rate"] = county_data["Suicide_Rate_co"].fillna(county_data["Suicide_Rate"])
    county_data = county_data.drop(columns=["Suicide_Rate_co"], errors="ignore")

  county_data["FIPS"] = pd.to_numeric(county_data["FIPS"], errors="coerce").astype("Int64")
  county_data = county_data[county_data["FIPS"].notna()].copy()
  county_data["County"] = county_data["County"].astype(str).str.strip()

  return county_data[
    [
      "FIPS",
      "County",
      "State_Code",
      "State_Name",
      "Suicide_Rate",
      "Homicide_Rate",
      "Healthcare_Coverage_Pct",
    ]
  ]


def build_county_choropleth_map(county_data: pd.DataFrame | None = None) -> go.Figure:
  """
  Build an interactive US county-level choropleth map showing:
  - Suicide rates (data-table.csv statewide + Colorado county-level overrides)
  - Healthcare coverage (state-level)
  
  Uses Plotly's built-in county boundaries with FIPS code geolocation.
  """
  if county_data is None:
    county_data = build_county_enriched_data()

  if county_data is None or county_data.empty:
    fig = go.Figure()
    fig.add_annotation(
      x=0.5, y=0.5,
      xref="paper", yref="paper",
      text=(
        "<b>County data not found</b><br><br>"
        "Expected file:<br>"
        "<b>data/Homicides county (1).csv</b>"
      ),
      showarrow=False,
      font=dict(size=11, color="#f3f4f6"),
      bgcolor="#111827",
      bordercolor="#f3f4f6",
      borderwidth=2,
      borderpad=12,
    )
    fig.update_layout(
      title="County Suicide Rates Map",
      margin=dict(l=8, r=8, t=60, b=8),
      height=600,
      paper_bgcolor="rgba(0,0,0,0)",
      plot_bgcolor="#0f172a",
      font=dict(family="Georgia, serif", color="#f3f4f6"),
      title_font=dict(color="#f3f4f6", family="Georgia, serif", size=14),
      xaxis=dict(visible=False),
      yaxis=dict(visible=False),
    )
    return fig
  
  # Prepare data for choropleth - use suicide rates as primary metric
  z_values = county_data["Suicide_Rate"].fillna(0).tolist()
  fips_ids = county_data["FIPS"].astype(int).tolist()
  
  hover_text = []
  for idx, row in county_data.iterrows():
    text = (
      f"<b>{row['County']}, {row.get('State_Code', '')}</b><br>"
      f"Suicide Rate: {row.get('Suicide_Rate', 0):.1f} per 100,000"
      f"<br>"
      f"Healthcare Coverage: {row.get('Healthcare_Coverage_Pct', 0):.1f}%"
    )
    hover_text.append(text)
  
  fig = go.Figure(
    data=go.Choropleth(
      locations=fips_ids,
      z=z_values,
      locationmode="geojson-id",
      colorscale="YlOrRd",
      colorbar=dict(
        title="Suicide Rate<br>(per 100k)",
        thickness=15,
        len=0.7,
        tickfont=dict(size=10),
      ),
      hovertext=hover_text,
      hoverinfo="text",
      marker_opacity=0.8,
      customdata=county_data[[
        "County", "State_Code", "Suicide_Rate", "Healthcare_Coverage_Pct"
      ]].values,
    )
  )
  
  fig.update_geos(
    scope="usa",
    showlakes=True,
    lakecolor="#111827",
    bgcolor="#0f172a",
  )
  
  fig.update_layout(
    title="U.S. County Suicide Rates with Healthcare Coverage",
    margin=dict(l=8, r=8, t=58, b=8),
    height=600,
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Georgia, serif", color="#f3f4f6"),
    title_font=dict(color="#f3f4f6", family="Georgia, serif", size=14),
    hoverlabel=dict(bgcolor="#111827", font=dict(color="#f3f4f6")),
  )
  
  return fig


def build_state_geojson() -> dict[str, object]:
  shapefile_path = data_file("tl_2024_us_state.shp")
  if not shapefile_path.exists():
    print(f"Warning: State shapefile not found at {shapefile_path}")
    return {"type": "FeatureCollection", "features": []}

  try:
    import shapefile

    reader = shapefile.Reader(str(shapefile_path))
    geojson = reader.__geo_interface__
    valid_codes = set(STATE_ABBREV_TO_NAME.keys())
    filtered_features = []
    for feature in geojson.get("features", []):
      props = feature.get("properties", {})
      code = str(props.get("STUSPS", "")).upper()
      if code in valid_codes:
        filtered_features.append(feature)

    return {"type": "FeatureCollection", "features": filtered_features}
  except Exception as exc:
    print(f"Warning: Could not build state GeoJSON from shapefile: {exc}")
    return {"type": "FeatureCollection", "features": []}


def build_state_zoom_ranges() -> dict[str, dict[str, list[float]]]:
  """
  Build state latitude/longitude ranges from the state shapefile so county map
  zoom can reliably focus on the selected state.
  """
  shapefile_path = data_file("tl_2024_us_state.shp")
  if not shapefile_path.exists():
    return {}

  try:
    import shapefile

    reader = shapefile.Reader(str(shapefile_path))
    fields = [f[0] for f in reader.fields[1:]]
    idx_code = fields.index("STUSPS") if "STUSPS" in fields else -1
    if idx_code < 0:
      return {}

    zoom_ranges: dict[str, dict[str, list[float]]] = {}
    for rec, shape in zip(reader.records(), reader.shapes()):
      code = str(rec[idx_code]).upper().strip()
      if code not in STATE_ABBREV_TO_NAME and code != "PR":
        continue

      points = shape.points or []
      if not points:
        continue

      lons = [p[0] for p in points]
      lats = [p[1] for p in points]
      lon_min, lon_max = min(lons), max(lons)
      lat_min, lat_max = min(lats), max(lats)

      # Add a tiny padding so borders are not clipped.
      lon_pad = max((lon_max - lon_min) * 0.05, 0.3)
      lat_pad = max((lat_max - lat_min) * 0.05, 0.3)

      zoom_ranges[code] = {
        "lon": [lon_min - lon_pad, lon_max + lon_pad],
        "lat": [lat_min - lat_pad, lat_max + lat_pad],
      }

    return zoom_ranges
  except Exception as exc:
    print(f"Warning: Could not build state zoom ranges: {exc}")
    return {}


def build_html_dashboard(
    scatter_html: str,
    line_html: str,
    pie_html: str,
    state_year_map_html: str,
    county_map_html: str,
    line_trend_data: dict,
    state_zoom_ranges: dict,
    county_geojson: dict,
    county_data: pd.DataFrame,
    kpi_averages: dict,
) -> str:
    suicide_avg = kpi_averages["suicide_avg"]
    homicide_avg = kpi_averages["homicide_avg"]
    coverage_avg = kpi_averages["coverage_avg"]
    return (
        """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Scatterplot Dashboard</title>
  <style>
    :root { --bg:#0b1120; --panel:#111827; --ink:#f3f4f6; --muted:#9ca3af; --accent:#3b82f6; --border:rgba(255,255,255,0.08); }
    * { box-sizing: border-box; }
   body { margin:0; font-family: Georgia, Cambria, "Times New Roman", Times, serif; color:var(--ink); background: linear-gradient(180deg, #020617 0%, #0f172a 45%, #111827 100%); min-height:100vh; }
    .wrap { max-width:1600px; margin:0 auto; padding:8px; }
    .hero, .section { background:var(--panel); border:1px solid var(--border); border-radius:18px; box-shadow:0 10px 24px rgba(16,42,67,0.06); }
    .hero { padding:12px; }
    h1 { margin:0 0 8px; font-size:clamp(2rem, 4vw, 3rem); line-height:1.05; }
    .subtitle { margin:0; color:var(--muted); }
    .section { margin-top:10px; padding:6px; }
    .two-up, .three-up { display:grid; gap:10px; }
    .two-up { grid-template-columns:1fr 1fr; }
    .three-up { grid-template-columns:1fr 1fr 1fr; }
    .chart-shell { display:grid; grid-template-columns:180px minmax(0,1fr); gap:8px; align-items:start; }
    .card { background:#0f172a; border:1px solid var(--border); border-radius:14px; padding:10px; }
    /* KPI cards in hero */
    .kpi-row { margin-top:12px; display:flex; gap:12px; align-items:center; flex-wrap:wrap; }
    .kpi-card { background: linear-gradient(180deg, rgba(17,24,39,0.98), rgba(15,23,42,0.98)); padding:14px; border-radius:12px; text-align:left; flex:1 1 220px; min-width:220px; }
    .kpi-card .kpi-value { font-size:1.6rem; font-weight:700; color:#f8fafc; margin:4px 0 2px; }
    .kpi-card .kpi-desc { color:#cbd5e1; font-size:0.9rem; margin-top:2px; }
    .eyebrow { display:block; margin-bottom:8px; font-size:0.8rem; text-transform:uppercase; color:var(--accent); font-weight:700; letter-spacing:0.08em; }
    .card p { margin:0; color:#243b53; line-height:1.35; font-size:0.98rem; }
    .chart-wrap { background:#0f172a; border:1px solid var(--border); border-radius:18px; overflow:hidden; padding:2px; }
    .chart-wrap .plot { width:100%; }
    .chart-wrap-line .plot { min-height:280px; }
    .chart-wrap-scatter .plot { min-height:320px; }
    .chart-wrap-map { margin-top:10px; }
    .chart-wrap-map .plot { min-height:430px; }
    /* Override Plotly inline heights for tighter layout */
    .chart-wrap .plot > .plotly-graph-div { height: auto !important; min-height: 0 !important; }
    .finding-card { background:#111827; border:1px solid var(--border); border-radius:12px; padding:10px 12px; }
    .finding-card p { margin:0; color:#d1d5db; line-height:1.4; }
    /* Suicide ticker styling */
    @keyframes tickerPulse {
      0%, 100% { transform: scale(1); text-shadow: 0 0 8px rgba(248,113,113,0.45), 0 0 16px rgba(248,113,113,0.24); filter: brightness(1); }
      50% { transform: scale(1.035); text-shadow: 0 0 12px rgba(248,113,113,0.78), 0 0 26px rgba(248,113,113,0.48); filter: brightness(1.08); }
    }
    #suicide-ticker { color: #f87171; text-shadow: 0 0 8px rgba(248,113,113,0.6), 0 0 18px rgba(248,113,113,0.4); transition: all 0.1s linear; display:inline-block; will-change: transform, text-shadow, filter; animation: tickerPulse 2.2s ease-in-out infinite; margin-top:2px; }
    /* Insights card styling */
    #insights-card { background: linear-gradient(135deg, rgba(30,58,138,0.4) 0%, rgba(15,23,42,0.4) 100%); border:1.5px solid rgba(59,130,246,0.3); border-radius:14px; padding:14px; margin-top:12px; display:none; }
    #insights-card.active { display:block; }
    #insights-card .insights-header { display:flex; align-items:center; gap:8px; margin-bottom:10px; }
    #insights-card .insights-icon { font-size:1.4rem; color:#60a5fa; }
    /* County map drilldown */
    #county-map-drilldown { display:none; }
    #county-map-drilldown.active { display:block; margin-top:10px; }
    /* Reset selection button */
    #reset-selection-btn { background:transparent; border:1px solid rgba(255,255,255,0.06); color:var(--ink); padding:8px 12px; border-radius:10px; cursor:pointer; font-weight:700; min-width:140px; }
    #reset-selection-btn:hover { background:rgba(255,255,255,0.02); }
    #state-filter-select { background:#0f172a; border:1px solid rgba(255,255,255,0.12); color:var(--ink); padding:8px 12px; border-radius:10px; min-width:220px; font-weight:600; }
    #state-filter-select option { background:#0f172a; color:var(--ink); }
    #insights-card .insights-title { font-size:0.95rem; font-weight:700; color:#f3f4f6; text-transform:uppercase; letter-spacing:0.05em; }
    #insights-card .insights-close { cursor:pointer; font-size:1.2rem; color:#9ca3af; transition:color 0.2s ease; margin-left:auto; padding:0; background:none; border:none; }
    #insights-card .insights-close:hover { color:#f3f4f6; }
    #insights-card .insights-list { list-style:none; margin:0; padding:0; }
    #insights-card .insights-list li { padding:6px 0; padding-left:24px; position:relative; font-size:0.9rem; color:#d1d5db; line-height:1.4; }
    #insights-card .insights-list li:before { content:'→'; position:absolute; left:0; color:#60a5fa; font-weight:bold; }
    #insights-card .insights-list li.positive:before { color:#34d399; content:'✓'; }
    #insights-card .insights-list li.negative:before { color:#f87171; content:'!'; }
    .top5-card { margin-top:10px; background:#0f172a; border:1px solid var(--border); border-radius:12px; padding:10px; }
    .top5-title { margin:0 0 8px; color:#f3f4f6; font-size:1rem; }
    .top5-table { width:100%; border-collapse:collapse; font-size:0.9rem; }
    .top5-table th, .top5-table td { text-align:left; padding:7px 6px; border-bottom:1px solid rgba(255,255,255,0.08); color:#e5e7eb; }
    .top5-table th { color:#cbd5e1; font-weight:700; }
    @media (max-width:900px) { .two-up, .three-up, .chart-shell { grid-template-columns:1fr; } }
  </style>
</head>
<body>
  <main class="wrap">
    <section class="hero">
      <h1>Tracing the Links: Healthcare, Violence, and Suicide in the U.S.</h1>
      <p class="subtitle">How are healthcare availability and exposure to violence associated with suicide rates across the United States over time?</p>
      <div class="kpi-row three-up" id="hero-kpis">
        <div class="kpi-card card" id="kpi-suicide">
          <div class="eyebrow">Average Suicide Rate</div>
          <div class="kpi-value" id="kpi-suicide-value">__KPI_SUICIDE__</div>
          <div class="kpi-desc">per 100,000 people</div>
        </div>
        <div class="kpi-card card" id="kpi-dv">
          <div class="eyebrow">Average Homicide Rate</div>
          <div class="kpi-value" id="kpi-dv-value">__KPI_HOMICIDE__</div>
          <div class="kpi-desc">per 100,000 people</div>
        </div>
        <div class="kpi-card card" id="kpi-coverage">
          <div class="eyebrow">Average Employer Coverage</div>
          <div class="kpi-value" id="kpi-coverage-value">__KPI_COVERAGE__</div>
          <div class="kpi-desc">percent with employer coverage</div>
        </div>
        <div class="kpi-card card">
          <div class="eyebrow">Estimated Suicide Deaths This Year</div>
          <div class="kpi-value" id="suicide-ticker">0</div>
          <div class="kpi-desc">Modeled from latest annual CDC mortality data; not a live death feed.</div>
        </div>
      </div>
      <div id="insights-card">
        <div class="insights-header">
          <span class="insights-icon">💡</span>
          <span class="insights-title">Selection Insights</span>
          <button class="insights-close" id="insights-close-btn">&times;</button>
        </div>
        <ul class="insights-list" id="insights-list"></ul>
      </div>
      <div style="margin-top:10px; display:flex; justify-content:flex-end; gap:8px; align-items:center;">
        <select id="state-filter-select" aria-label="Filter states">
          <option value="">Filter States</option>
        </select>
        <button id="reset-selection-btn">Reset Selection</button>
      </div>
    </section>


    <section class="section">
      <div class="two-up">
        <div>
          <div class="chart-wrap chart-wrap-scatter"><div class="plot">__SCATTER_HTML__</div></div>
          <div class="chart-wrap chart-wrap-map"><div class="plot">__STATE_YEAR_MAP_HTML__</div></div>
        </div>
        <div>
          <div class="chart-wrap chart-wrap-line"><div class="plot">__LINE_HTML__</div></div>
          <div class="chart-wrap chart-wrap-map"><div class="plot">__PIE_HTML__</div></div>
        </div>
      </div>
    </section>

    <section id="county-map-drilldown">
      <div class="chart-wrap chart-wrap-map">
        <div class="plot" id="county-map-container">__COUNTY_MAP_HTML__</div>
      </div>
    </section>

    <section class="section">
      <div class="two-up">
        <div>
          <div class="chart-wrap chart-wrap-scatter"><div class="plot">__SCATTER_HTML__</div></div>
          <div class="chart-wrap chart-wrap-map"><div class="plot">__STATE_YEAR_MAP_HTML__</div></div>
        </div>
        <div>
          <div class="chart-wrap chart-wrap-line"><div class="plot">__LINE_HTML__</div></div>
          <div class="chart-wrap chart-wrap-map"><div class="plot">__PIE_HTML__</div></div>
        </div>
      </div>
    </section>

    <script>
    (() => {
      const scatterDiv = document.getElementById(__SCATTER_ID__);
      const lineDiv = document.getElementById(__LINE_ID__);
      const stateYearMapDiv = document.getElementById(__STATE_YEAR_MAP_ID__);
      const summaryDiv = document.getElementById(__SUMMARY_ID__);
      const countyMapContainer = document.getElementById('county-map-container');
      const countyMapDrilldown = document.getElementById('county-map-drilldown');
      const countyMapDiv = document.getElementById(__COUNTY_MAP_ID__);

      const STATE_ZOOM_RANGES = __STATE_ZOOM_RANGES__;
      const lineTrendData = __LINE_TREND_DATA__;
      const lineYears = Array.isArray(lineTrendData.years) ? lineTrendData.years : [];
      const stateTrendLookup = lineTrendData.states || {};

      if (!scatterDiv || !lineDiv) return;

      const stateIndexByCode = new Map((scatterDiv.data[0].customdata || []).map((row, index) => [row[1], index]));
      const stateNameByCode = new Map((scatterDiv.data[0].customdata || []).map((row) => [row[1], row[0]]));
      const stateFilterSelect = document.getElementById('state-filter-select');
      const insightsCard = document.getElementById('insights-card');
      const insightsCloseBtn = document.getElementById('insights-close-btn');
      insightsCloseBtn.addEventListener('click', () => {
        insightsCard.classList.remove('active');
        clearStateVisuals();
      });
      const resetSelectionBtn = document.getElementById('reset-selection-btn');
      if (resetSelectionBtn) {
        resetSelectionBtn.addEventListener('click', () => {
          // clear visuals and reset KPIs to national averages
          clearStateVisuals();
          try { updateKPIs(null); } catch (e) { /* updateKPIs may be defined later */ }
        });
      }

      const updateCountyMap = (stateCode) => {
        if (!countyMapDiv || !stateCode) {
          if (countyMapDrilldown) countyMapDrilldown.classList.remove('active');
          return;
        }

        const stateFipsPrefix = String(Object.entries(STATE_FIPS_MAP).find(([fips, code]) => code === stateCode)?.[0] || '').padStart(2, '0');
        const stateCountyData = COUNTY_DATA.filter(row => String(row.FIPS).startsWith(stateFipsPrefix));
        const stateCountyFips = stateCountyData.map(row => row.FIPS);
        const stateCountyGeoJson = {
          type: 'FeatureCollection',
          features: COUNTY_GEOJSON.features.filter(feat => stateCountyFips.includes(feat.id))
        };

        Plotly.react(
          countyMapDiv,
          [{
            type: 'choropleth',
            locationmode: 'geojson-id',
            locations: stateCountyData.map(d => d.FIPS),
            z: stateCountyData.map(d => d.Suicide_Rate),
            geojson: stateCountyGeoJson,
            colorscale: 'YlOrRd',
            colorbar: { title: 'Suicide Rate' },
            hovertemplate: '<b>%{customdata[0]}</b><br>Suicide Rate: %{customdata[1]:.1f}<extra></extra>',
            customdata: stateCountyData.map(d => [d.County, d.Suicide_Rate])
          }],
          {
            title: `County Suicide Rates in ${stateNameByCode.get(stateCode) || stateCode}`,
            geo: {
              scope: 'usa',
              fitbounds: 'locations',
              visible: false,
            },
            margin: { t: 40, b: 10, l: 10, r: 10 },
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: '#0f172a',
            font: { color: '#f3f4f6' }
          }
        );

        if (countyMapDrilldown) countyMapDrilldown.classList.add('active');
      };

      const formatNumber = (v) => {
        if (v === null || v === undefined || Number.isNaN(v)) return 'â€”';
        if (Math.abs(v) >= 1000) return v.toLocaleString();
        return Number(v).toLocaleString(undefined, { maximumFractionDigits: 1 });
      };

      const updateLineComparison = (selectedCodes = []) => {
        if (!lineDiv || !lineDiv.data || lineDiv.data.length < 3) return;
        const uniqueCodes = [...new Set((selectedCodes || []).filter(Boolean))];
        if (!uniqueCodes.length) {
          Plotly.restyle(lineDiv, {
            y: [Array(lineYears.length).fill(null)],
            visible: [false],
            opacity: [0],
          }, [2]);
          return;
        }

        const selectedTrend = lineYears.map((_, index) => {
          const values = uniqueCodes
            .map((code) => Number(stateTrendLookup?.[code]?.[index]))
            .filter((value) => Number.isFinite(value));
          if (!values.length) return null;
          return values.reduce((sum, value) => sum + value, 0) / values.length;
        });

        Plotly.restyle(lineDiv, {
          y: [selectedTrend],
          visible: [true],
          opacity: [1],
        }, [2]);
      };

      const updateStateMapZoom = (stateCode) => {
        if (!stateYearMapDiv || !stateCode) return;
        const range = STATE_ZOOM_RANGES[stateCode];
        if (range && range.lon && range.lat) {
          Plotly.relayout(stateYearMapDiv, {
            'geo.lonaxis.range': range.lon,
            'geo.yaxis.range': range.lat,
          });
        } else {
          Plotly.relayout(stateYearMapDiv, {
            'geo.lonaxis.range': null,
            'geo.yaxis.range': null,
          });
        }
      };
      const ensureMapHighlightTrace = () => {
        if (!stateYearMapDiv || !Array.isArray(stateYearMapDiv.data)) return;
        if (Number.isInteger(mapHighlightTraceIndex) && stateYearMapDiv.data[mapHighlightTraceIndex]) return;

        mapHighlightTraceIndex = stateYearMapDiv.data.length;
        Plotly.addTraces(stateYearMapDiv, {
          type: 'choropleth',
          locationmode: 'USA-states',
          locations: [],
          z: [],
          zmin: 0,
          zmax: 1,
          colorscale: [[0, 'rgba(0,0,0,0)'], [1, 'rgba(0,0,0,0)']],
          showscale: false,
          hoverinfo: 'skip',
          hovertemplate: null,
          marker: {
            line: {
              color: '#a855f7',
              width: 5,
            },
          },
          name: 'Selected State',
          showlegend: false,
        });
      };

      const updateMapHighlight = (selectedCodes = []) => {
        if (!stateYearMapDiv) return;
        ensureMapHighlightTrace();
        if (!Number.isInteger(mapHighlightTraceIndex)) return;

        const uniqueCodes = [...new Set((selectedCodes || []).filter(Boolean).map((code) => String(code).toUpperCase()))];
        Plotly.restyle(
          stateYearMapDiv,
          {
            locations: [uniqueCodes],
            z: [uniqueCodes.map(() => 1)],
          },
          [mapHighlightTraceIndex]
        );
      };

      const getNearestMapFrameName = (yearValue) => {
        if (!stateYearMapDiv || !Number.isFinite(yearValue)) return null;
        const frameCollection = stateYearMapDiv._transitionData?.frames || stateYearMapDiv._transitionData?._frames || [];
        if (!Array.isArray(frameCollection) || !frameCollection.length) return String(Math.round(yearValue));

        const exactName = String(Math.round(yearValue));
        if (frameCollection.some((frame) => String(frame?.name) === exactName)) return exactName;

        let nearestName = null;
        let nearestDistance = Number.POSITIVE_INFINITY;
        frameCollection.forEach((frame) => {
          const candidateName = String(frame?.name ?? '');
          const numericName = Number(candidateName);
          if (!Number.isFinite(numericName)) return;
          const distance = Math.abs(numericName - yearValue);
          if (distance < nearestDistance) {
            nearestDistance = distance;
            nearestName = candidateName;
          }
        });
        return nearestName || exactName;
      };

      const moveMapToYear = (yearValue, immediate = false) => {
        if (!stateYearMapDiv || !Number.isFinite(yearValue)) return;
        const frameName = getNearestMapFrameName(yearValue);
        if (!frameName) return;
        Plotly.animate(
          stateYearMapDiv,
          [frameName],
          {
            mode: 'immediate',
            frame: { duration: immediate ? 0 : 220, redraw: true },
            transition: { duration: immediate ? 0 : 220, easing: 'linear' },
          }
        );
      };

      const generateInsights = (selectedIndices = null) => {
        const scatterTrace = scatterDiv.data[0] || {};
        const useSelection = Array.isArray(selectedIndices) && selectedIndices.length > 0;
        if (!useSelection) {
          insightsCard.classList.remove('active');
          return;
        }

        const suicideValues = selectedIndices
          .map((index) => Number(scatterTrace.customdata?.[index]?.[4]))
          .filter((value) => Number.isFinite(value));
        const homicideValues = selectedIndices
          .map((index) => Number(scatterTrace.customdata?.[index]?.[3]))
          .filter((value) => Number.isFinite(value));
        const coverageValues = selectedIndices
          .map((index) => Number(scatterTrace.customdata?.[index]?.[2]))
          .filter((value) => Number.isFinite(value));
        const uninsuredValues = selectedIndices
          .map((index) => Number(scatterTrace.customdata?.[index]?.[5]))
          .filter((value) => Number.isFinite(value));
        const nationalUninsuredValues = (scatterTrace.customdata || [])
          .map((row) => Number(row?.[5]))
          .filter((value) => Number.isFinite(value));

        const avg = (values, fallback) => {
          if (!values.length) return fallback;
          return values.reduce((sum, value) => sum + value, 0) / values.length;
        };

        const selectedSuicide = avg(suicideValues, KPI_AVERAGE_SUICIDE);
        const selectedHomicide = avg(homicideValues, KPI_AVERAGE_HOMICIDE);
        const selectedCoverage = avg(coverageValues, KPI_AVERAGE_COVERAGE);
        const selectedUninsured = avg(uninsuredValues, null);
        const nationalUninsured = avg(nationalUninsuredValues, null);

        const insights = [];
        const suicideDiff = selectedSuicide - KPI_AVERAGE_SUICIDE;
        const homicideDiff = selectedHomicide - KPI_AVERAGE_HOMICIDE;
        const coverageDiff = selectedCoverage - KPI_AVERAGE_COVERAGE;

        if (Math.abs(suicideDiff) > 0.5) {
          if (suicideDiff > 0) {
            insights.push({ text: `${Math.abs(suicideDiff).toFixed(1)} per 100k higher suicide rate than national average`, type: 'negative' });
          } else {
            insights.push({ text: `${Math.abs(suicideDiff).toFixed(1)} per 100k lower suicide rate than national average`, type: 'positive' });
          }
        }

        if (Math.abs(homicideDiff) > 0.5) {
          if (homicideDiff > 0) {
            insights.push({ text: `Elevated violence exposure: ${Math.abs(homicideDiff).toFixed(1)} per 100k above national homicide rate`, type: 'negative' });
          } else {
            insights.push({ text: `Below-average violence exposure: ${Math.abs(homicideDiff).toFixed(1)} per 100k below national homicide rate`, type: 'positive' });
          }
        }

        if (Math.abs(coverageDiff) > 2) {
          if (coverageDiff < 0) {
            insights.push({ text: `Below-average healthcare coverage: ${Math.abs(coverageDiff).toFixed(1)}% lower employer coverage`, type: 'negative' });
          } else {
            insights.push({ text: `Above-average healthcare coverage: ${Math.abs(coverageDiff).toFixed(1)}% higher employer coverage`, type: 'positive' });
          }
        }

        if (Number.isFinite(selectedUninsured)) {
          if (selectedIndices.length === 1) {
            const stateLabel = selectedStateNames?.[0] || 'Selected state';
            const delta = Number.isFinite(nationalUninsured) ? (selectedUninsured - nationalUninsured) : null;
            if (Number.isFinite(delta) && Math.abs(delta) > 0.5) {
              const direction = delta > 0 ? 'above' : 'below';
              insights.push({
                text: `${stateLabel} uninsured rate: ${selectedUninsured.toFixed(1)}% (${Math.abs(delta).toFixed(1)}% ${direction} national average)`,
                type: delta > 0 ? 'negative' : 'positive',
              });
            } else {
              insights.push({
                text: `${stateLabel} uninsured rate: ${selectedUninsured.toFixed(1)}%`,
                type: 'neutral',
              });
            }
          } else {
            insights.push({
              text: `Selected states average uninsured rate: ${selectedUninsured.toFixed(1)}%`,
              type: 'neutral',
            });
          }
        }

        if (insights.length < 2 && selectedIndices.length > 1) {
          insights.push({ text: `Selection represents ${selectedIndices.length} states with varied health and violence metrics`, type: 'neutral' });
        }

        if (!insights.length) {
          insightsCard.classList.remove('active');
          return;
        }

        insightsList.innerHTML = insights.map(insight => 
          `<li class="${insight.type}">${insight.text}</li>`
        ).join('');
        insightsCard.classList.add('active');
      };

      const updateKPIs = (selectedIndices = null) => {
        const scatterTrace = scatterDiv.data[0] || {};
        const useSelection = Array.isArray(selectedIndices) && selectedIndices.length > 0;
        const xValues = Array.isArray(scatterTrace.x) ? scatterTrace.x : Array.from(scatterTrace.x || []);
        const indices = useSelection ? selectedIndices : xValues.map((_, index) => index);
        const suicideValues = indices
          .map((index) => Number(scatterTrace.customdata?.[index]?.[4]))
          .filter((value) => Number.isFinite(value));

        const homicideValues = indices
          .map((index) => Number(scatterTrace.customdata?.[index]?.[3]))
          .filter((value) => Number.isFinite(value));

        const coverageValues = indices
          .map((index) => Number(scatterTrace.customdata?.[index]?.[2]))
          .filter((value) => Number.isFinite(value));

        const average = (values, fallback) => {
          if (!values.length) return fallback;
          return values.reduce((sum, value) => sum + value, 0) / values.length;
        };

        const suicideAverage = average(suicideValues, KPI_AVERAGE_SUICIDE);
        const homicideAverage = average(homicideValues, KPI_AVERAGE_HOMICIDE);
        const coverageAverage = average(coverageValues, KPI_AVERAGE_COVERAGE);

        kpiSuicideValue.textContent = formatNumber(suicideAverage);
        kpiDvValue.textContent = formatNumber(homicideAverage);
        kpiCoverageValue.textContent = formatNumber(coverageAverage) + '%';
        generateInsights(selectedIndices);
      };

      let currentStateCode = null;
      let currentStateName = null;
      let currentTimeLabel = null;
      let selectedStateIndices = [];
      let selectedStateCodes = [];
      let selectedStateNames = [];
      let pendingStateUpdate = null;
      let debounceTimer = null;
      let locked = false;

      const setSummary = (text) => { if (summaryDiv) summaryDiv.textContent = text; };
      const renderSummary = () => {
        if (selectedStateIndices.length === 1 && selectedStateNames[0]) {
          setSummary(`Selected state: ${selectedStateNames[0]}`);
          return;
        }
        if (selectedStateIndices.length > 1) {
          const previewNames = selectedStateNames.slice(0, 4).join(', ');
          const suffix = selectedStateNames.length > 4 ? 'â€¦' : '';
          setSummary(`${selectedStateIndices.length} states selected${previewNames ? `: ${previewNames}${suffix}` : ''}`);
          return;
        }
        if (currentStateName && currentTimeLabel) setSummary(`Selected state: ${currentStateName} â€¢ Active month: ${currentTimeLabel}`);
        else if (currentStateName) setSummary(`Selected state: ${currentStateName}`);
        else if (currentTimeLabel) setSummary(`Bar chart focus: ${currentTimeLabel}`);
        else setSummary('Hover any chart to sync the selection across the dashboard.');
      };

      const clearStateVisuals = () => {
        // clear plotly selections
        if (scatterDiv && scatterDiv.data && scatterDiv.data.length) {
          Plotly.restyle(scatterDiv, { selectedpoints: [null] }, [0]);
        }
        // reset internal selection state
        selectedStateIndices = [];
        selectedStateCodes = [];
        selectedStateNames = [];
        currentStateCode = null;
        currentStateName = null;
        if (stateFilterSelect) stateFilterSelect.value = '';
        if (countyMapDrilldown) countyMapDrilldown.classList.remove('active');
        // remove overlay line and reset KPIs
        updateLineComparison([]);
        updateMapHighlight([]);
        updatePieForState('', currentPieYear);
        try { updateKPIs(null); } catch (e) {}
        insightsCard.classList.remove('active');
      };
      const flushStateUpdate = () => {
        if (!pendingStateUpdate) return;
        const stateCode = pendingStateUpdate;
        const scatterIndex = stateIndexByCode.get(stateCode);
        pendingStateUpdate = null;
        if (scatterIndex === undefined) return;

        currentStateCode = stateCode;
        const scatterTrace = scatterDiv.data[0];
        const currentStateNameLocal = currentStateName || (scatterTrace.customdata?.[scatterIndex]?.[0] ?? stateCode);
        currentStateName = currentStateNameLocal;
        const suicideRate = Number(scatterTrace.customdata?.[scatterIndex]?.[4] ?? 0);

        selectedStateIndices = [scatterIndex];
        selectedStateCodes = [stateCode];
        selectedStateNames = [currentStateNameLocal];
        if (stateFilterSelect) stateFilterSelect.value = stateCode;

        Plotly.restyle(scatterDiv, { selectedpoints: [[scatterIndex]] }, [0]);
        renderSummary();
        updateKPIs(selectedStateIndices.length ? selectedStateIndices : null);
        updateLineComparison(selectedStateCodes);
        updateMapHighlight(selectedStateCodes);
        updatePieForState(stateCode, currentPieYear);
        updateCountyMap(stateCode);
      };

      const applyStateFilterSelection = (stateCode) => {
        const code = String(stateCode || '').toUpperCase();
        if (!code) {
          clearStateVisuals();
          renderSummary();
          try { updateKPIs(null); } catch (e) {}
          return;
        }
        scheduleStateUpdate(code, stateNameByCode.get(code) || code, 'click');
      };

      if (stateFilterSelect) {
        stateFilterSelect.addEventListener('change', (event) => {
          applyStateFilterSelection(event.target.value);
        });
      }
      const scheduleStateUpdate = (stateCode, stateName, source = 'hover') => {
        if (locked && source === 'hover') return;
        pendingStateUpdate = stateCode;
        if (stateName) currentStateName = stateName;
        if (debounceTimer) clearTimeout(debounceTimer);
        if (source === 'click') {
          flushStateUpdate();
          return;
        }
        debounceTimer = setTimeout(flushStateUpdate, 50);
      };

      const lockToggle = document.getElementById('lock-toggle');
      if (lockToggle) {
        lockToggle.onclick = () => {
          locked = !locked;
          lockToggle.textContent = locked ? 'Unlock selection' : 'Lock selection';
        };
      }
      const clearSelectionButton = document.getElementById('clear-selection');
      if (clearSelectionButton) {
        clearSelectionButton.onclick = () => {
          currentStateCode = null;
          currentStateName = null;
          currentTimeLabel = null;
          selectedStateIndices = [];
          selectedStateCodes = [];
          selectedStateNames = [];
          pendingStateUpdate = null;
          clearStateVisuals();
          renderSummary();
          updateKPIs(null);
        };
      }

      scatterDiv.on('plotly_hover', (eventData) => {
        if (selectedStateIndices.length) return;
        const point = eventData.points[0];
        const customData = point.customdata || [];
        scheduleStateUpdate(customData[1], customData[0], 'hover');
      });
      scatterDiv.on('plotly_selected', (eventData) => {
        const points = eventData && eventData.points ? eventData.points : [];
        if (!points.length) {
          currentStateCode = null;
          currentStateName = null;
          selectedStateIndices = [];
          selectedStateCodes = [];
          selectedStateNames = [];
          clearStateVisuals();
          renderSummary();
          updateKPIs(null);
          return;
        }

        selectedStateIndices = points
          .map((point) => (Number.isInteger(point.pointIndex) ? point.pointIndex : point.pointNumber))
          .filter((index) => Number.isInteger(index));
        selectedStateCodes = points.map((point) => point.customdata?.[1]).filter(Boolean);
        selectedStateNames = points.map((point) => point.customdata?.[0]).filter(Boolean);
        currentStateCode = selectedStateCodes[0] || null;
        currentStateName = selectedStateNames[0] || null;
        if (stateFilterSelect) stateFilterSelect.value = selectedStateCodes.length === 1 ? selectedStateCodes[0] : '';

        Plotly.restyle(scatterDiv, { selectedpoints: [selectedStateIndices] }, [0]);
        updateKPIs(selectedStateIndices);
        updateLineComparison(selectedStateCodes);
        updateMapHighlight(selectedStateCodes);
        renderSummary();
      });
            scatterDiv.on('plotly_click', (eventData) => {
        const point = eventData.points[0];
        const customData = point.customdata || [];
        const fallbackIndex = customData[1] ? stateIndexByCode.get(customData[1]) : undefined;
        const rawIndex = Number.isInteger(point.pointIndex) ? point.pointIndex : point.pointNumber;
        const scatterIndex = Number.isInteger(rawIndex) ? rawIndex : fallbackIndex;
        if (!Number.isInteger(scatterIndex)) return;

        selectedStateIndices = [scatterIndex];
        selectedStateCodes = customData[1] ? [customData[1]] : [];
        selectedStateNames = customData[0] ? [customData[0]] : [];
        if (stateFilterSelect) stateFilterSelect.value = selectedStateCodes[0] || '';
        Plotly.restyle(scatterDiv, { selectedpoints: [selectedStateIndices] }, [0]);
        updateKPIs(selectedStateIndices);
        updateLineComparison(selectedStateCodes);
        updateMapHighlight(selectedStateCodes);
        scheduleStateUpdate(customData[1], customData[0], 'click');
      });

      if (stateYearMapDiv) {
        stateYearMapDiv.on('plotly_hover', (eventData) => {
          if (selectedStateIndices.length) return;
          const point = eventData && eventData.points ? eventData.points[0] : null;
          const stateCode = point && point.location ? String(point.location).toUpperCase() : null;
          if (!stateCode || !stateIndexByCode.has(stateCode)) return;
          scheduleStateUpdate(stateCode, stateNameByCode.get(stateCode) || stateCode, 'hover');
        });

        stateYearMapDiv.on('plotly_click', (eventData) => {
          const point = eventData && eventData.points ? eventData.points[0] : null;
          const stateCode = point && point.location ? String(point.location).toUpperCase() : null;
          if (!stateCode) return;
          const scatterIndex = stateIndexByCode.get(stateCode);
          if (!Number.isInteger(scatterIndex)) return;

          selectedStateIndices = [scatterIndex];
          selectedStateCodes = [stateCode];
          selectedStateNames = [stateNameByCode.get(stateCode) || stateCode];
          if (stateFilterSelect) stateFilterSelect.value = stateCode;

          Plotly.restyle(scatterDiv, { selectedpoints: [selectedStateIndices] }, [0]);
          updateKPIs(selectedStateIndices);
          updateLineComparison(selectedStateCodes);
          updateMapHighlight(selectedStateCodes);
          scheduleStateUpdate(stateCode, selectedStateNames[0], 'click');
          updateCountyMap(stateCode);
        });
      }

      lineDiv.on('plotly_hover', (eventData) => {
        const point = eventData && eventData.points ? eventData.points[0] : null;
        const hoveredYear = Number(point?.x);
        if (!Number.isFinite(hoveredYear)) return;
        currentTimeLabel = String(Math.round(hoveredYear));
        currentPieYear = String(Math.round(hoveredYear));
        moveMapToYear(hoveredYear, false);
        updatePieForState(currentStateCode, currentPieYear);
        renderSummary();
      });

      lineDiv.on('plotly_click', (eventData) => {
        const point = eventData && eventData.points ? eventData.points[0] : null;
        const clickedYear = Number(point?.x);
        if (!Number.isFinite(clickedYear)) return;
        currentTimeLabel = String(Math.round(clickedYear));
        currentPieYear = String(Math.round(clickedYear));
        moveMapToYear(clickedYear, true);
        updatePieForState(currentStateCode, currentPieYear);
        renderSummary();
      });

      lineDiv.on('plotly_unhover', () => {
        currentTimeLabel = null;
        if (!locked) renderSummary();
      });

      if (stateYearMapDiv) {
        stateYearMapDiv.on('plotly_sliderchange', (eventData) => {
          const step = eventData && eventData.slider && eventData.slider.steps ? eventData.slider.steps[eventData.slider.active] : null;
          const yr = step ? String(step.label || step.value || '').trim() : null;
          if (yr) { currentPieYear = yr; updatePieForState(currentStateCode, currentPieYear); }
        });
      }

      renderSummary();
      updateKPIs(null);
      updateMapHighlight([]);
      // ensure reset selection button exists and is wired
      const ensureResetBtn = () => {
        let btn = document.getElementById('reset-selection-btn');
        if (!btn) {
          const container = document.querySelector('.hero');
          if (container) {
            btn = document.createElement('button');
            btn.id = 'reset-selection-btn';
            btn.textContent = 'Reset Selection';
            btn.style.cssText = 'background:transparent;border:1px solid rgba(255,255,255,0.06);color:var(--ink);padding:8px 12px;border-radius:10px;cursor:pointer;font-weight:700;min-width:140px;';
            const wrap = document.createElement('div');
            wrap.style.cssText = 'margin-top:10px;display:flex;justify-content:flex-end;';
            wrap.appendChild(btn);
            container.appendChild(wrap);
          }
        }
        if (btn) {
          btn.addEventListener('click', () => { clearStateVisuals(); try { updateKPIs(null); } catch (e) {} });
        }
      };
      ensureResetBtn();
    })();
    </script>
    <script>
      (function() {
        // Modeled year-to-date estimate based on annual CDC figure
        const annualDeaths = 48824;
        const startOfYear = new Date(new Date().getFullYear(), 0, 1).getTime();
        const startOfNextYear = new Date(new Date().getFullYear() + 1, 0, 1).getTime();
        const totalMsThisYear = startOfNextYear - startOfYear;

        function animateTicker() {
          const now = Date.now();
          const elapsedMs = Math.max(0, Math.min(now - startOfYear, totalMsThisYear));
          const estimatedDeaths = Math.floor(annualDeaths * (elapsedMs / totalMsThisYear));
          const el = document.getElementById('suicide-ticker');
          if (el) el.textContent = estimatedDeaths.toLocaleString();
        }

        // Update every 50ms for a smooth, lively counter
        setInterval(animateTicker, 50);
        animateTicker();
      })();
    </script>
  </main>
</body>
</html>"""
        .replace("__SCATTER_HTML__", scatter_html)
        .replace("__LINE_HTML__", line_html)
        .replace("__PIE_HTML__", pie_html)
        .replace("__STATE_YEAR_MAP_HTML__", state_year_map_html)
        .replace("__COUNTY_MAP_HTML__", county_map_html)
        .replace("__LINE_TREND_DATA__", json.dumps(line_trend_data))
        .replace("__SCATTER_ID__", json.dumps(SCATTER_DIV_ID))
        .replace("__LINE_ID__", json.dumps(LINE_DIV_ID))
        .replace("__STATE_YEAR_MAP_ID__", json.dumps(STATE_YEAR_MAP_DIV_ID))
        .replace("__COUNTY_MAP_ID__", json.dumps(COUNTY_MAP_DIV_ID))
        .replace("__SUMMARY_ID__", json.dumps(SUMMARY_DIV_ID))
        .replace("__KPI_SUICIDE__", f"{suicide_avg:.1f}")
        .replace("__KPI_HOMICIDE__", f"{homicide_avg:.1f}")
        .replace("__KPI_COVERAGE__", f"{coverage_avg:.1f}")
        .replace("__KPI_AVERAGE_SUICIDE__", json.dumps(round(suicide_avg, 1)))
        .replace("__KPI_AVERAGE_HOMICIDE__", json.dumps(round(homicide_avg, 1)))
        .replace("__KPI_AVERAGE_COVERAGE__", json.dumps(round(coverage_avg, 1)))
        .replace("__STATE_PIE_DATA__", json.dumps(build_state_pie_data()))
        .replace("__PIE_ID__", json.dumps(PIE_DIV_ID))
        .replace("__STATE_ZOOM_RANGES__", json.dumps(state_zoom_ranges))
        .replace("__COUNTY_GEOJSON__", json.dumps(county_geojson))
        .replace("__COUNTY_DATA__", county_data.to_json(orient="records"))
        .replace("__STATE_FIPS_MAP__", json.dumps(STATE_FIPS_MAP))
    )


def main() -> None:
    df = build_data()
    kpi_averages = compute_kpi_averages(df)
    scatter_fig = build_figure(df)
    line_trend_data = build_line_trend_data()
    line_fig = build_line_figure(line_trend_data)
    pie_fig = build_insurance_pie_figure()
    state_year_map_fig = build_state_year_scroll_figure()
    county_map_fig = build_county_choropleth_map()
    county_data = build_county_enriched_data()
    county_geojson = build_county_geojson()
    state_zoom_ranges = build_state_zoom_ranges()

    scatter_html = scatter_fig.to_html(include_plotlyjs="cdn", full_html=False, config={"displayModeBar": True, "responsive": True}, div_id=SCATTER_DIV_ID)
    line_html = line_fig.to_html(include_plotlyjs=False, full_html=False, config={"displayModeBar": True, "responsive": True}, div_id=LINE_DIV_ID)
    pie_html = pie_fig.to_html(include_plotlyjs=False, full_html=False, config={"displayModeBar": True, "responsive": True}, div_id=PIE_DIV_ID)
    state_year_map_html = state_year_map_fig.to_html(include_plotlyjs=False, full_html=False, config={"displayModeBar": True, "responsive": True}, div_id=STATE_YEAR_MAP_DIV_ID)
    county_map_html = county_map_fig.to_html(include_plotlyjs=False, full_html=False, config={"displayModeBar": True, "responsive": True}, div_id=COUNTY_MAP_DIV_ID)

    OUTPUT_HTML.write_text(
      build_html_dashboard(
        scatter_html,
        line_html,
        pie_html,
        state_year_map_html,
        county_map_html,
        line_trend_data,
        state_zoom_ranges,
        county_geojson,
        county_data,
        kpi_averages,
      ),
      encoding="utf-8",
    )
    print(f"Wrote {OUTPUT_HTML}")


if __name__ == "__main__":
    main()





