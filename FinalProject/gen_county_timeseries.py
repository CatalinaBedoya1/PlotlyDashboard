"""
Generate county_timeseries.json: estimated county suicide rates by year (2014–2024).

Method:
  county_rate_year = county_base_rate * (state_rate_year / state_mean_rate)

Where state_mean_rate is the average of the state's rates over 2014–2023 (matching
the base rate period of the county data). For 2024 we extrapolate using the
state's 2022→2023 trend direction scaled by a half-step.
"""
import json, pathlib, re
import numpy as np

BASE = pathlib.Path(__file__).parent

# ── Load county base data ────────────────────────────────────────────────────
with open(BASE / 'data' / 'county_data.json') as f:
    counties = json.load(f)

# ── Extract state trend data from existing dashboard HTML ────────────────────
html = (BASE / 'scatterplot_dashboard.html').read_text()
m = re.search(r'const lineTrendData = ({.*?});', html, re.DOTALL)
assert m, "lineTrendData not found in dashboard"
ltd = json.loads(m.group(1))

years_base = ltd['years']                    # [2014..2023]
state_trends = ltd['states']                  # abbrev -> list of 10 rates

# Extend to 2024 via extrapolation (avg of last 2 delta applied once)
years_all = years_base + [2024]

state_trends_ext = {}
for abbrev, rates in state_trends.items():
    delta = (rates[-1] - rates[-3]) / 2      # avg annual delta over last 2 yrs
    r2024 = max(1.0, rates[-1] + delta)
    state_trends_ext[abbrev] = rates + [round(r2024, 3)]

# State mean over 2014–2023 (anchor for scaling)
state_means = {abbrev: float(np.mean(rates)) for abbrev, rates in state_trends.items()}

# ── Build time series ────────────────────────────────────────────────────────
ts = {}  # fips -> {year: estimated_rate}

for county in counties:
    fips   = county['fips']
    abbrev = county['abbrev']
    base   = county['rate']

    if abbrev not in state_trends_ext or abbrev not in state_means:
        # No state trend → flat line
        ts[fips] = {str(y): round(base, 1) for y in years_all}
        continue

    s_mean  = state_means[abbrev]
    s_rates = state_trends_ext[abbrev]

    year_rates = {}
    for i, yr in enumerate(years_all):
        scale = s_rates[i] / s_mean if s_mean > 0 else 1.0
        est   = round(max(0.5, base * scale), 1)
        year_rates[str(yr)] = est
    ts[fips] = year_rates

out_path = BASE / 'data' / 'county_timeseries.json'
with open(out_path, 'w') as f:
    json.dump(ts, f, separators=(',', ':'))

print(f"Wrote {len(ts)} counties × {len(years_all)} years → {out_path}")
print(f"Years: {years_all}")

# Spot-check
sample = counties[0]
print(f"\nSample: {sample['county']} ({sample['abbrev']}), base={sample['rate']}")
print(ts[sample['fips']])
