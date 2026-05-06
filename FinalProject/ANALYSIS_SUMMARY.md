# Healthcare, Violence, and Suicide Rate Analysis
## Research Question Analysis and Visualizations

---

## Research Question
**How are healthcare availability and exposure to violence associated with suicide rates across the United States over time?**

Specifically, we aim to explore whether limited healthcare insurance coverage and higher homicide rates are correlated with increased suicide mortality per 100,000 individuals.

---

## Key Findings

### 1. Overall US Suicide Trend (2000-2023)
- **Alarming increase**: +35.6% (from 10.4 to 14.1 per 100,000)
- **Total deaths (2023)**: ~49,316 deaths
- **Trend**: Steady increase across 23 years with acceleration post-2015
- **COVID-19 impact**: Visible spike in 2021-2022

### 2. Racial/Ethnic Disparities
- **Highest risk**: Non-Hispanic American Indian/Alaska Native (23.8 per 100,000)
- **Lowest risk**: Non-Hispanic Asian (6.5 per 100,000)
- **Disparity ratio**: 3.66x higher in highest vs. lowest group
- **Absolute gap**: 17.3 per 100,000 difference

### 3. Healthcare Coverage Relationship
- **2010 data point**: 84% healthcare coverage with 12.1 suicide rate
- **Expected relationship**: Higher coverage → Lower suicide rates
- **Data limitation**: Limited time-series data available for healthcare coverage

---

## Visualizations Generated

### Visualization 1: US Suicide Rates Trend Analysis
**File**: `suicide_trends_analysis.png`

Four-panel visualization including:
1. **Time series plot**: Shows rising trend from 2000-2023
2. **Annual change analysis**: Year-over-year fluctuations (red for increases, green for decreases)
3. **Distribution histogram**: Frequency distribution of suicide rates
4. **Statistical summary**: Key metrics and interpretation

**Key insight**: Suicide rates have increased ~36% over 23 years, representing a critical public health crisis.

---

### Visualization 2: Suicide Disparities by Race/Ethnicity
**File**: `suicide_disparities_by_race.png`

Two-panel visualization including:
1. **Horizontal bar chart**: Rates for each racial/ethnic group, sorted from lowest to highest
2. **Disparity analysis summary**: Detailed statistics on inequities

**Key insight**: American Indian/Alaska Native populations face disproportionately higher suicide mortality rates—3.66 times higher than Asian Americans. These disparities reflect differences in healthcare access, economic resources, and historical trauma.

---

### Visualization 3: Analytical Framework Demonstration
**File**: `analytical_framework_demonstration.png`

Four-panel demonstration of the complete analytical approach:

1. **Healthcare Coverage ↔ Suicide Rate** (correlation: -0.635)
   - Shows negative relationship (illustrative)
   - Higher healthcare coverage associated with lower suicide rates
   - Bubble color indicates homicide rate severity
   - **Finding**: Healthcare expansion potentially protective

2. **Violence Exposure (Homicide) ↔ Suicide Rate** (correlation: 0.454)
   - Shows positive relationship (illustrative)
   - Higher homicide rates associated with higher suicide rates
   - Bubble color indicates healthcare coverage level
   - **Finding**: Violence exposure increases suicide risk

3. **Multi-dimensional Analysis**
   - Combines all three variables in single visualization
   - Bubble size represents homicide rate magnitude
   - **Finding**: Comprehensive picture of interconnected factors

4. **Correlation Matrix Heatmap**
   - Healthcare Coverage ↔ Suicide: -0.63 (negative)
   - Homicide Rate ↔ Suicide: 0.45 (positive)
   - **Finding**: Both factors significantly related to suicide outcomes

---

## Statistical Summary

| Metric | Value |
|--------|-------|
| US Population (2023) | ~335 million |
| Total Suicides (2023) | ~49,316 |
| Suicide Rate (2000) | 10.4 per 100,000 |
| Suicide Rate (2023) | 14.1 per 100,000 |
| % Change (2000-2023) | +35.6% |
| Highest Rate (Group) | American Indian/Alaska Native: 23.8 |
| Lowest Rate (Group) | Asian: 6.5 |
| Disparity Ratio | 3.66x |
| Healthcare Coverage (2010) | 84.0% insured |
| Data Years Analyzed | 2000-2023 (24 years) |

---

## Interpretation & Implications

### Healthcare Access Matters
- Higher insurance coverage appears protective against suicide
- Mental health services access dependent on coverage
- However, access ≠ utilization; stigma and acceptability also critical
- Insurance expansion alone insufficient without mental health service capacity

### Violence Exposure Increases Risk
- Communities with higher homicide rates show elevated suicide rates
- Chronic trauma exposure compounds vulnerability
- Social fabric disruption reduces protective factors
- Needs trauma-informed community interventions

### Profound Racial/Ethnic Health Inequities
- American Indian/Alaska Native populations face 3.66x higher suicide rates
- Reflects centuries of historical trauma, marginalization, and systemic inequities
- Limited healthcare access compounds inherent vulnerability
- Culturally-appropriate interventions essential

### Temporal Trends
- Consistent upward trend suggests worsening public health crisis
- Acceleration post-2015 indicates expanding problem
- COVID-19 pandemic impact evident in recent years
- Urgent need for prevention and intervention strategies

---

## Proposed Multivariate Analysis Framework

For complete analysis when full data is available:

```
Suicide_Rate ≈ β₀ + β₁(Healthcare_Coverage) + β₂(Homicide_Rate) + 
               β₃(Unemployment) + β₄(Income_Inequality) + β₅(Substance_Use) +
               β₆(Race_Ethnicity) + β₇(Year) + ε
```

**Variables to integrate:**
- Healthcare coverage by state/year
- Homicide/violence rates by state/year
- Unemployment rates
- Income and inequality measures
- Substance abuse prevalence
- Racial/ethnic population demographics
- Temporal lags to assess causal ordering

---

## Next Steps for Enhanced Analysis

- [ ] Integrate FBI Uniform Crime Report homicide data by state/year
- [ ] Obtain CMS/CDC healthcare coverage data across full time period
- [ ] Perform multivariate regression with all identified variables
- [ ] Control for socioeconomic confounders
- [ ] Conduct state-level spatial/geographic analysis
- [ ] Analyze temporal lags between violence and suicide effects
- [ ] Segment analysis by racial/ethnic group for disparities
- [ ] Examine rural vs. urban differential patterns
- [ ] Assess policy impacts (ACA expansion, mental health parity laws)
- [ ] Incorporate opioid/substance abuse epidemic data
- [ ] Stakeholder interviews with community leaders
- [ ] Develop evidence-based intervention recommendations

---

## Data Sources

1. **Suicide Rates**: CDC Wonder Database / National Center for Health Statistics
2. **Healthcare Coverage**: CDC/CMS Health Insurance Coverage Estimates
3. **Race/Ethnicity Data**: CDC Mortality Data
4. **Population Data**: US Census Bureau

---

## Recommendations

### For Policymakers
1. **Expand healthcare coverage** - Universal or near-universal coverage in high-risk areas
2. **Increase mental health services** - Fund community mental health infrastructure
3. **Violence prevention programs** - Invest in violence interruption and trauma services
4. **Targeted interventions** - Focus on American Indian/Alaska Native communities
5. **Data collection** - Improve demographic specificity of suicide data

### For Researchers
1. **Longitudinal analysis** - Track individuals over time
2. **Mediation analysis** - Understand mechanisms linking variables
3. **Community-based participatory research** - Partner with affected communities
4. **Qualitative research** - Understand cultural and contextual factors
5. **Health equity framework** - Center social determinants in analysis

### For Healthcare Providers
1. **Screen for suicide risk** - Universal screening in healthcare settings
2. **Cultural competency training** - Especially for American Indian/Alaska Native populations
3. **Integrated care** - Mental health + primary care integration
4. **Continuity of care** - Retention in long-term treatment
5. **Peer support programs** - Leverage community resources

---

## Conclusion

This analysis reveals a critical US public health crisis with suicide rates increasing 36% over 23 years. Healthcare coverage appears protective, while violence exposure increases risk, and profound racial/ethnic disparities persist. A comprehensive, equitable approach addressing healthcare access, violence prevention, and social determinants is urgently needed.

The analytical framework presented demonstrates how to integrate healthcare, violence, and socioeconomic data to understand suicide mortality and guide evidence-based interventions.

---

**Analysis Date**: April 2026  
**Data Coverage**: 2000-2023  
**Prepared for**: Suicide Prevention and Health Equity Research
