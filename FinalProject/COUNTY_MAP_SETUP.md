# County-Level Suicide Map Setup Guide

## Overview
Your dashboard now includes a **County-Level Analysis** section that can display U.S. county suicide mortality rates and healthcare coverage data. This guide explains how to enable this feature with county-level data.

---

## Data Requirements

### County Suicide Data (Required)
To enable the county choropleth map, you need to provide county-level suicide mortality data.

**File Name:** `suicide_county_data.csv`  
**Location:** Place in the `data/` folder alongside other CSV files

**Required Columns:**
| Column | Data Type | Description | Example |
|--------|-----------|-------------|---------|
| County | string | County name (can include state abbreviation) | "Cook County, IL" or "Cook County" |
| FIPS | integer | 5-digit FIPS code (unique county identifier) | 17031 |
| Death Rate | float | Suicide mortality rate per 100,000 population | 14.5 |

**Optional Columns:**
- Deaths: Total number of deaths
- Lower CI: Lower 95% confidence interval
- Upper CI: Upper 95% confidence interval
- Year: Year of data (if tracking multiple years)

### Example CSV Format
```csv
County,FIPS,Death Rate,Deaths,Year
Cook County,17031,12.3,145,2024
Los Angeles County,6037,10.8,432,2024
Harris County,48201,15.2,267,2024
Maricopa County,4013,17.1,198,2024
```

---

## Data Sources

### Primary Sources

1. **CDC WONDER Database** (Recommended)
   - URL: https://wonder.cdc.gov/
   - Navigate to: Mortality > ICD-10 Codes > X60-X84 (Suicide)
   - Select: By County
   - Export as CSV
   - Covers: All U.S. counties with available data

2. **CDC NCHS Data Files**
   - URL: https://www.cdc.gov/nchs/data_access/
   - Annual mortality files with county detail
   - Format varies by year

3. **NIH/NIMH County Health Rankings**
   - URL: https://www.countyhealthrankings.org/
   - Includes mental health and suicide data
   - Interactive county selection

4. **IHME Global Burden of Disease** (GBD)
   - URL: https://vizhub.healthdata.org/gbd-results/
   - Global Health Observatory data
   - Can export county-level estimates

---

## Step-by-Step Setup

### Step 1: Download County Data
1. Go to one of the data sources above (CDC WONDER recommended)
2. Filter for:
   - Cause of death: Suicide (ICD-10 codes X60-X84)
   - Geography: County
   - Time period: Most recent year or desired year range
3. Export/download as CSV

### Step 2: Prepare the CSV
1. Ensure your CSV has the required columns: `County`, `FIPS`, `Death Rate`
2. Remove any header rows or metadata
3. Clean data:
   - Remove rows with missing FIPS codes
   - Ensure Death Rate values are numeric
   - Verify all FIPS codes are 5 digits (pad with zeros if needed)

**Example cleanup in Python:**
```python
import pandas as pd

df = pd.read_csv('downloaded_data.csv')
df['FIPS'] = df['FIPS'].astype(str).str.zfill(5)  # Pad to 5 digits
df = df[['County', 'FIPS', 'Death Rate']].dropna()
df.to_csv('suicide_county_data.csv', index=False)
```

### Step 3: Place File in Data Folder
1. Save the prepared CSV as `suicide_county_data.csv`
2. Copy to: `FinalProject/data/suicide_county_data.csv`

### Step 4: Run Dashboard
```bash
cd FinalProject
python scatterplot_dashboard.py
```

### Step 5: View Results
- Open the generated `scatterplot_dashboard.html` in a browser
- Scroll to the "County-Level Analysis" section
- Interactive map will show county suicide rates with hover details

---

## Map Features

Once county data is added, the map will display:

### Visual Elements
- **Color Scale:** Yellow to Red (darker red = higher suicide rates)
- **Hover Information:**
  - County name
  - Suicide mortality rate (per 100,000)
  - State healthcare coverage percentage
  - Interactive legend

### Interactivity
- **Zoom:** Scroll to zoom in/out
- **Pan:** Click and drag to move around map
- **Hover:** View details for each county
- **Download:** Download map as PNG

### Data Integration
- County suicide rates from your CSV
- State-level healthcare coverage data (from `raw_data-2.csv`)
- Each county inherits its state's healthcare coverage percentage until county-level healthcare data is available

---

## Healthcare Coverage Data

### Current Setup
- **Data Level:** State-level (from `raw_data-2.csv`)
- **Display:** Each county shows its parent state's healthcare coverage percentage

### To Add County-Level Healthcare Coverage
If you obtain county-level healthcare coverage data:

1. Create a file: `county_healthcare_data.csv`
2. Include columns: `FIPS`, `County`, `Healthcare_Coverage_Pct`
3. Modify `build_county_healthcare_by_state()` function to read county data instead
4. Example update:
   ```python
   def build_county_healthcare_data() -> pd.DataFrame:
       df = pd.read_csv(data_file("county_healthcare_data.csv"))
       return df[["FIPS", "Healthcare_Coverage_Pct"]].dropna()
   ```

---

## Troubleshooting

### Map Shows "Data Not Found" Message
**Cause:** `suicide_county_data.csv` not found or incorrectly named  
**Solution:**
- Verify file exists in `data/` folder
- Check exact filename: `suicide_county_data.csv` (case-sensitive on some systems)
- Ensure CSV has required columns: County, FIPS, Death Rate

### FIPS Codes Not Mapping
**Cause:** FIPS codes are not 5 digits or contain non-numeric values  
**Solution:**
- Pad 4-digit codes with leading zero: 1001 → 01001
- Remove any text suffixes from FIPS column
- Verify format in CSV before running script

### Missing Counties in Map
**Cause:** FIPS codes don't match U.S. standard county codes  
**Solution:**
- Cross-reference with official FIPS code list: https://www.census.gov/library/reference/code-lists/ansi.html
- Verify data source uses standard county FIPS codes
- Check for data suppression (small sample sizes may not have rates)

### Dashboard Runs But Map Empty
**Cause:** Death Rate values are stored as strings or contain special characters  
**Solution:**
- Ensure Death Rate column is numeric (not text)
- Remove any percent signs, commas, or other characters
- Use Python to clean: `df['Death Rate'] = pd.to_numeric(df['Death Rate'], errors='coerce')`

---

## Next Steps

1. **Download county suicide data** from CDC WONDER or similar source
2. **Prepare the CSV** with required columns
3. **Place file** in `data/` folder as `suicide_county_data.csv`
4. **Run dashboard** script: `python scatterplot_dashboard.py`
5. **View results** in `scatterplot_dashboard.html`

---

## Additional Customization

### Modify Map Colors
Edit the `build_county_choropleth_map()` function:
```python
colorscale="YlOrRd",  # Change to: "Reds", "Viridis", "Blues", etc.
```

### Adjust Hover Text
Modify the `hovertemplate` in the Choropleth data:
```python
hovertemplate=(
    "<b>%{customdata[0]}</b><br>"
    "Custom Info: %{z:.1f}<br>"
    "<extra></extra>"
)
```

### Add Additional Metrics
Extend the `customdata` to include more information in hover details

---

## Questions or Issues?
Refer to the main project documentation or examine the `scatterplot_dashboard.py` file for the `build_county_choropleth_map()` function.
