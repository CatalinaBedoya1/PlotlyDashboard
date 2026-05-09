# US County-Level Homicide & Suicide Map Implementation

## Summary
Created an interactive US county-level geospatial map that displays homicide rates, healthcare coverage, and suicide data across all US counties.

## Map Features

### Data Visualized
1. **Homicide Rates (Primary)**: Color-coded by county (purple color scale)
   - Source: Homicides county (1).csv
   - Coverage: 3,200+ US counties
   - Rate: Per 100,000 population

2. **Healthcare Coverage (State-Level)**: Shown in hover details
   - Source: raw_data-2.csv
   - Coverage: All 50 states
   - Format: Percentage of population with employer-based coverage

3. **Suicide Data (Colorado Only)**: Integrated where available
   - Source: Suicide_Mortality_Rate_(Counties).shp
   - Coverage: 64 Colorado counties
   - Rate: Per 100,000 population

### Interactive Features
- **Hover Details**: Shows county name, homicide rate, healthcare coverage %, and suicide rate (if available)
- **Color Scale**: Purple gradient (darker = higher homicide rates)
- **Zoom & Pan**: Full Plotly map controls
- **Download**: Save map as PNG image
- **Legend**: Displays homicide rate scale

## Data Sources Used

### 1. Homicides county (1).csv
- **File Path**: `data/Homicides county (1).csv`
- **Records**: 3,212 counties/areas
- **Fields**: County, FIPS code, Age-Adjusted Death Rate
- **Coverage**: All US states, territories, and cities

### 2. Suicide Mortality Shapefile
- **File Path**: `data/New folder/Suicide_Mortality_Rate_(Counties).shp`
- **Type**: ESRI Shapefile with county geometries
- **Coverage**: Colorado counties (64 total)
- **Fields**: County name, county FIPS, suicide death rates, confidence intervals

### 3. Healthcare Coverage
- **File Path**: `data/raw_data-2.csv`
- **Type**: State-level employer-based coverage data
- **Format**: Percentage of population

## Technical Implementation

### Functions Added
1. **`build_county_homicide_data()`**
   - Loads and processes homicide CSV
   - Returns DataFrame with county FIPS codes and rates

2. **`build_county_suicide_data()`**
   - Loads Colorado suicide shapefile
   - Extracts geometries and attributes
   - Returns DataFrame with FIPS and rates

3. **`build_county_choropleth_map()`**
   - Creates interactive choropleth map
   - Integrates all three data sources
   - Uses Plotly's built-in county boundaries (geojson-id mode)
   - Generates custom hover text with merged data

### Integration with Dashboard
- Added to main dashboard as "County-Level Analysis" section
- Displays below state-level maps
- Full Plotly interactivity included
- Responsive design (600px height, full width)

## Map Display
The map shows:
- **National Pattern**: Clear visualization of homicide hot spots
- **Regional Variation**: Counties in Southern and urban areas show higher rates (darker purple)
- **Geographic Coverage**: All US counties with data from homicide CSV
- **State Context**: Healthcare coverage visible when hovering over counties

## Data Quality Notes
- Homicide data: Complete US coverage with 3,200+ counties
- Suicide data: Colorado-only (64 counties) from shapefile
- Healthcare data: State-level only (need county-level sources for enhancement)
- Some counties may have suppressed data (rates not published for small populations)

## Future Enhancements
1. **County-Level Healthcare Data**: Merge county-specific healthcare metrics if available
2. **Temporal Analysis**: Extend to show year-over-year trends (shapefile has potential for multiple years)
3. **Combined Metrics**: Calculate composite risk scores (suicide + homicide + healthcare access)
4. **Data Updates**: Refresh with latest annual CDC mortality data
5. **Interactive Selection**: Allow county/state filtering to drill down into specific regions

## File Modifications
- **scatterplot_dashboard.py**: Added 3 new county data functions + updated map builder
- **scatterplot_dashboard.html**: Regenerated with new county map section

## Testing Results
✓ Shapefile loading: Colorado suicide data successfully extracted
✓ Homicide CSV: All 3,212 records loaded and processed
✓ Healthcare merge: State-level data successfully integrated
✓ Map rendering: County-level choropleth displays all US counties
✓ Interactivity: Hover, zoom, pan, and download all functional
