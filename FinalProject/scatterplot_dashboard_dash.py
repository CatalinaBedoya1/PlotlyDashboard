import pandas as pd
import numpy as np
import dash
from dash import dcc, html, Input, Output
import plotly.graph_objects as go
from plotly.subplots import make_subplots


STATE_ABBREV = {
    "ALABAMA": "AL", "ALASKA": "AK", "ARIZONA": "AZ", "ARKANSAS": "AR",
    "CALIFORNIA": "CA", "COLORADO": "CO", "CONNECTICUT": "CT", "DELAWARE": "DE",
    "FLORIDA": "FL", "GEORGIA": "GA", "HAWAII": "HI", "IDAHO": "ID",
    "ILLINOIS": "IL", "INDIANA": "IN", "IOWA": "IA", "KANSAS": "KS",
    "KENTUCKY": "KY", "LOUISIANA": "LA", "MAINE": "ME", "MARYLAND": "MD",
    "MASSACHUSETTS": "MA", "MICHIGAN": "MI", "MINNESOTA": "MN", "MISSISSIPPI": "MS",
    "MISSOURI": "MO", "MONTANA": "MT", "NEBRASKA": "NE", "NEVADA": "NV",
    "NEW HAMPSHIRE": "NH", "NEW JERSEY": "NJ", "NEW MEXICO": "NM", "NEW YORK": "NY",
    "NORTH CAROLINA": "NC", "NORTH DAKOTA": "ND", "OHIO": "OH", "OKLAHOMA": "OK",
    "OREGON": "OR", "PENNSYLVANIA": "PA", "RHODE ISLAND": "RI", "SOUTH CAROLINA": "SC",
    "SOUTH DAKOTA": "SD", "TENNESSEE": "TN", "TEXAS": "TX", "UTAH": "UT",
    "VERMONT": "VT", "VIRGINIA": "VA", "WASHINGTON": "WA", "WEST VIRGINIA": "WV",
    "WISCONSIN": "WI", "WYOMING": "WY",
}

NAME_TO_ABBREV = {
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


def load_data():
    suicide = pd.read_csv("data/data-table-2.csv")
    suicide = suicide[suicide["Location"] != "District of Columbia"].copy()
    suicide["Death Rate"] = pd.to_numeric(suicide["Death Rate"], errors="coerce")
    suicide = suicide.rename(columns={
        "Location": "state_abbrev", "Death Rate": "Suicide_Rate",
        "Deaths": "Suicide_Deaths", "YEAR": "year",
    })
    suicide["state_abbrev"] = suicide["state_abbrev"].astype(str).str.strip()

    fbi = pd.read_csv("data/fbi_state_crime-2010-2024.csv")
    fbi["state_abbrev"] = fbi["state"].map(STATE_ABBREV)
    fbi = fbi.dropna(subset=["state_abbrev"]).copy()

    coverage = pd.read_csv("data/HealthinsurancecoverageUS.csv")
    coverage = coverage[coverage["Location"].notna()].copy()
    coverage["Location"] = coverage["Location"].astype(str).str.strip()
    coverage = coverage[coverage["Location"].isin(NAME_TO_ABBREV.keys())].copy()
    coverage["state_abbrev"] = coverage["Location"].map(NAME_TO_ABBREV)
    coverage["2024__Uninsured"] = pd.to_numeric(coverage["2024__Uninsured"], errors="coerce")
    coverage["Insured_Pct"] = ((1 - coverage["2024__Uninsured"]) * 100).round(2)

    insured_2024 = coverage[["state_abbrev", "Insured_Pct"]].dropna().copy()
    years = sorted(
        set(suicide["year"].dropna().astype(int)).intersection(
            set(fbi["year"].dropna().astype(int))
        )
    )

    return suicide, fbi, insured_2024, years


SUICIDE_ALL, FBI_ALL, INSURED_2024, YEARS = load_data()


def build_year_frame(year):
    merged = SUICIDE_ALL[SUICIDE_ALL["year"] == year][
        ["state_abbrev", "Suicide_Rate"]
    ].merge(
        FBI_ALL[FBI_ALL["year"] == year][["state_abbrev", "murder_rate"]],
        on="state_abbrev",
        how="inner",
    ).merge(
        INSURED_2024,
        on="state_abbrev",
        how="inner",
    )
    return merged.dropna(subset=["Suicide_Rate", "murder_rate", "Insured_Pct"])


def make_dashboard(year):
    data = build_year_frame(year)

    fig = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=(
            f"Suicide Rate ({year})",
            f"Murder Rate ({year})",
            "Insured % (2024 reference)",
            f"State Comparison Scatter ({year})",
        ),
        specs=[[{"type": "choropleth"}, {"type": "choropleth"}], [{"type": "choropleth"}, {"type": "scatter"}]],
        vertical_spacing=0.08,
        horizontal_spacing=0.05,
    )

    fig.add_trace(
        go.Choropleth(
            locations=INSURED_2024["state_abbrev"],
            z=INSURED_2024["Insured_Pct"],
            locationmode="USA-states",
            colorscale="Blues",
            marker_line_color="white",
            marker_line_width=0.8,
            colorbar=dict(title="Insured %"),
            hoverinfo="skip",
            hovertemplate=None,
        ),
        row=2,
        col=1,
    )

    fig.add_trace(
        go.Choropleth(
            locations=data["state_abbrev"],
            z=data["Suicide_Rate"],
            locationmode="USA-states",
            colorscale="YlOrRd",
            marker_line_color="white",
            marker_line_width=0.8,
            colorbar=dict(title="Suicide Rate"),
            hoverinfo="skip",
            hovertemplate=None,
        ),
        row=1,
        col=1,
    )

    fig.add_trace(
        go.Choropleth(
            locations=data["state_abbrev"],
            z=data["murder_rate"],
            locationmode="USA-states",
            colorscale="Reds",
            marker_line_color="white",
            marker_line_width=0.8,
            colorbar=dict(title="Murder Rate"),
            hoverinfo="skip",
            hovertemplate=None,
        ),
        row=1,
        col=2,
    )

    fig.add_trace(
        go.Scatter(
            x=data["murder_rate"],
            y=data["Suicide_Rate"],
            mode="markers+text",
            text=data["state_abbrev"],
            textposition="top center",
            marker=dict(
                size=11,
                color=data["Insured_Pct"],
                colorscale="Blues",
                line=dict(width=1, color="black"),
                showscale=True,
                colorbar=dict(title="Insured %"),
            ),
            customdata=np.stack([
                data["state_abbrev"],
                data["murder_rate"],
                data["Suicide_Rate"],
                data["Insured_Pct"],
            ], axis=-1),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Murder Rate: %{customdata[1]:.2f}<br>"
                "Suicide Rate: %{customdata[2]:.1f}<br>"
                "Insured: %{customdata[3]:.2f}%<extra></extra>"
            ),
        ),
        row=2,
        col=2,
    )

    fig.update_layout(
        title=f"Scatterplot Dashboard - {year}",
        height=1000,
        margin=dict(l=10, r=10, t=90, b=20),
        hovermode="closest",
    )
    fig.update_geos(scope="usa", showlakes=True, lakecolor="lightblue")
    return fig


app = dash.Dash(__name__)
app.title = "Scatterplot Dashboard"

app.layout = html.Div(
    [
        html.H2("Scatterplot Dashboard", style={"marginBottom": "0.25rem"}),
        html.Div("Use the slider to filter the state-year dashboard.", style={"marginBottom": "1rem"}),
        dcc.Slider(
            id="year-slider",
            min=min(YEARS),
            max=max(YEARS),
            step=1,
            value=max(YEARS),
            marks={year: str(year) for year in YEARS},
            updatemode="drag",
        ),
        dcc.Graph(id="dashboard-graph", figure=make_dashboard(max(YEARS))),
    ],
    style={"padding": "16px"},
)


@app.callback(Output("dashboard-graph", "figure"), Input("year-slider", "value"))
def update_dashboard(year):
    return make_dashboard(int(year))


if __name__ == "__main__":
    app.run_server(debug=False, host="127.0.0.1", port=8050)