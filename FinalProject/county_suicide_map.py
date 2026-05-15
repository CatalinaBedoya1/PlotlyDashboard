import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json

# ── State FIPS lookup ────────────────────────────────────────────────────────
STATE_FIPS = {
    "01":"Alabama","02":"Alaska","04":"Arizona","05":"Arkansas","06":"California",
    "08":"Colorado","09":"Connecticut","10":"Delaware","11":"District of Columbia",
    "12":"Florida","13":"Georgia","15":"Hawaii","16":"Idaho","17":"Illinois",
    "18":"Indiana","19":"Iowa","20":"Kansas","21":"Kentucky","22":"Louisiana",
    "23":"Maine","24":"Maryland","25":"Massachusetts","26":"Michigan","27":"Minnesota",
    "28":"Mississippi","29":"Missouri","30":"Montana","31":"Nebraska","32":"Nevada",
    "33":"New Hampshire","34":"New Jersey","35":"New Mexico","36":"New York",
    "37":"North Carolina","38":"North Dakota","39":"Ohio","40":"Oklahoma","41":"Oregon",
    "42":"Pennsylvania","44":"Rhode Island","45":"South Carolina","46":"South Dakota",
    "47":"Tennessee","48":"Texas","49":"Utah","50":"Vermont","51":"Virginia",
    "53":"Washington","54":"West Virginia","55":"Wisconsin","56":"Wyoming",
}

# ── Load county suicide data ─────────────────────────────────────────────────
df = pd.read_csv("data/Homicides county (1).csv")
df = df[df["County"] != "United States"].copy()
df = df.dropna(subset=["FIPS", "Age-Adjusted Death Rate(†) - deaths per 100,000"])

df["FIPS_int"] = df["FIPS"].astype(int)
df["fips_str"] = df["FIPS_int"].astype(str).str.zfill(5)
df["state_fips"] = df["fips_str"].str[:2]
df["State"] = df["state_fips"].map(STATE_FIPS)
df["Rate"] = pd.to_numeric(df["Age-Adjusted Death Rate(†) - deaths per 100,000"], errors="coerce")

# ── Load state uninsured rates (2023) ────────────────────────────────────────
ins = pd.read_csv("data/HealthinsurancecoverageUS.csv")
ins = ins[ins["Location"] != "United States"][["Location","2023__Uninsured"]].copy()
ins.columns = ["State","Uninsured_Rate"]
ins["Uninsured_Rate"] = (ins["Uninsured_Rate"] * 100).round(1)

df = df.merge(ins, on="State", how="left")

df["hover"] = (
    "<b>" + df["County"] + "</b><br>" +
    "State: " + df["State"].fillna("Unknown") + "<br>" +
    "Suicide Rate: <b>" + df["Rate"].round(1).astype(str) + "</b> per 100k<br>" +
    "State Uninsured (2023): <b>" + df["Uninsured_Rate"].fillna(float("nan")).astype(str) + "%</b>"
)

# ── Top-5 counties per state ──────────────────────────────────────────────────
top5 = (
    df.dropna(subset=["State","Rate"])
    .sort_values("Rate", ascending=False)
    .groupby("State")
    .head(5)
    .sort_values(["State","Rate"], ascending=[True,False])
    [["State","County","Rate","Uninsured_Rate"]]
    .rename(columns={"Rate":"Suicide Rate (per 100k)", "Uninsured_Rate":"State Uninsured %"})
    .reset_index(drop=True)
)

# ── Build figure ──────────────────────────────────────────────────────────────
fig = go.Figure()

fig.add_trace(go.Choropleth(
    geojson="https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json",
    locations=df["fips_str"],
    z=df["Rate"],
    text=df["hover"],
    hovertemplate="%{text}<extra></extra>",
    colorscale=[
        [0.0,  "#edf8fb"],
        [0.15, "#b2e2e2"],
        [0.3,  "#66c2a4"],
        [0.5,  "#2ca25f"],
        [0.7,  "#e5814d"],
        [0.85, "#c0392b"],
        [1.0,  "#7b0d1e"],
    ],
    zmin=df["Rate"].quantile(0.02),
    zmax=df["Rate"].quantile(0.98),
    marker_line_width=0.3,
    marker_line_color="white",
    colorbar=dict(
        title=dict(text="Suicide Rate<br>(per 100k)", font=dict(size=12)),
        thickness=16,
        len=0.6,
        x=1.01,
        tickfont=dict(size=11),
    ),
    name="",
))

fig.update_layout(
    title=dict(
        text="<b>US County-Level Suicide Mortality Rates</b><br>"
             "<sub>Age-adjusted deaths per 100,000 · Hover for state healthcare coverage</sub>",
        x=0.5,
        xanchor="center",
        font=dict(size=18, color="#1a1a2e"),
    ),
    geo=dict(
        scope="usa",
        showlakes=False,
        showland=True,
        landcolor="#f8f9fa",
        bgcolor="#ffffff",
    ),
    margin=dict(t=80, b=10, l=10, r=10),
    paper_bgcolor="#ffffff",
    height=580,
)

# ── Build top-5 table (HTML) ──────────────────────────────────────────────────
states_sorted = sorted(top5["State"].unique())

table_rows = ""
for state in states_sorted:
    rows = top5[top5["State"] == state]
    # State header row
    table_rows += f"""
    <tr class="state-header">
      <td colspan="3">📍 {state}</td>
    </tr>"""
    for rank, (_, r) in enumerate(rows.iterrows(), 1):
        rate_val = r["Suicide Rate (per 100k)"]
        unins = r["State Uninsured %"]
        unins_str = f"{unins}%" if pd.notna(unins) else "N/A"
        medal = ["🥇","🥈","🥉","4️⃣","5️⃣"][rank - 1]
        table_rows += f"""
    <tr>
      <td class="rank">{medal}</td>
      <td class="county">{r['County']}</td>
      <td class="rate">{rate_val:.1f}</td>
    </tr>"""

table_html = f"""
<div class="table-section">
  <h3 class="table-title">Top 5 Counties by Suicide Rate — per State
    <span class="subtitle">(Age-adjusted deaths per 100,000 · State uninsured rate shown in header)</span>
  </h3>
  <div class="table-wrapper">
    <table class="county-table">
      <thead>
        <tr>
          <th>Rank</th>
          <th>County</th>
          <th>Rate (per 100k)</th>
        </tr>
      </thead>
      <tbody>
        {table_rows}
      </tbody>
    </table>
  </div>
</div>
"""

css = """
<style>
  body { font-family: 'Segoe UI', Arial, sans-serif; background: #f5f7fa; margin: 0; padding: 0; }
  .map-container { background: #fff; border-radius: 12px; box-shadow: 0 2px 12px rgba(0,0,0,.08);
                   margin: 18px; padding: 8px; }
  .table-section { margin: 0 18px 30px; }
  .table-title { font-size: 16px; font-weight: 700; color: #1a1a2e; margin-bottom: 4px; }
  .subtitle { font-size: 12px; font-weight: 400; color: #666; margin-left: 6px; }
  .table-wrapper { max-height: 420px; overflow-y: auto; border-radius: 10px;
                   box-shadow: 0 2px 10px rgba(0,0,0,.07); }
  .county-table { border-collapse: collapse; width: 100%; background: #fff; }
  .county-table thead th { background: #1a1a2e; color: #fff; padding: 10px 14px;
                            font-size: 13px; text-align: left; position: sticky; top: 0; z-index: 2; }
  .county-table tbody tr:hover { background: #eef3ff; }
  .state-header td { background: #2c3e6b; color: #e8eaf6; font-weight: 700;
                      font-size: 13px; padding: 7px 14px; letter-spacing: 0.3px; }
  .county-table td { padding: 7px 14px; font-size: 13px; border-bottom: 1px solid #f0f0f0; }
  .rank { width: 50px; text-align: center; }
  .county { font-weight: 500; color: #2c3e50; }
  .rate { font-weight: 700; color: #c0392b; text-align: right; }
</style>
"""

# ── Export to HTML ────────────────────────────────────────────────────────────
map_html = fig.to_html(full_html=False, include_plotlyjs="cdn", config={"displayModeBar": True})

full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>US County Suicide Rates & Healthcare Coverage</title>
  {css}
</head>
<body>
  <div class="map-container">
    {map_html}
  </div>
  {table_html}
</body>
</html>"""

out = "county_suicide_map.html"
with open(out, "w") as f:
    f.write(full_html)

print(f"Saved → {out}")
print(f"Counties plotted: {df['fips_str'].nunique()}")
print(f"States covered:   {df['State'].nunique()}")
