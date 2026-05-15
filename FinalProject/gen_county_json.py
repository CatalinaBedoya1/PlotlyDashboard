import pandas as pd, json, pathlib

BASE = pathlib.Path(__file__).parent

STATE_FIPS = {
    '01':'Alabama','02':'Alaska','04':'Arizona','05':'Arkansas','06':'California',
    '08':'Colorado','09':'Connecticut','10':'Delaware','12':'Florida','13':'Georgia',
    '15':'Hawaii','16':'Idaho','17':'Illinois','18':'Indiana','19':'Iowa','20':'Kansas',
    '21':'Kentucky','22':'Louisiana','23':'Maine','24':'Maryland','25':'Massachusetts',
    '26':'Michigan','27':'Minnesota','28':'Mississippi','29':'Missouri','30':'Montana',
    '31':'Nebraska','32':'Nevada','33':'New Hampshire','34':'New Jersey','35':'New Mexico',
    '36':'New York','37':'North Carolina','38':'North Dakota','39':'Ohio','40':'Oklahoma',
    '41':'Oregon','42':'Pennsylvania','44':'Rhode Island','45':'South Carolina',
    '46':'South Dakota','47':'Tennessee','48':'Texas','49':'Utah','50':'Vermont',
    '51':'Virginia','53':'Washington','54':'West Virginia','55':'Wisconsin','56':'Wyoming',
}
STATE_ABB = {
    'Alabama':'AL','Alaska':'AK','Arizona':'AZ','Arkansas':'AR','California':'CA',
    'Colorado':'CO','Connecticut':'CT','Delaware':'DE','Florida':'FL','Georgia':'GA',
    'Hawaii':'HI','Idaho':'ID','Illinois':'IL','Indiana':'IN','Iowa':'IA','Kansas':'KS',
    'Kentucky':'KY','Louisiana':'LA','Maine':'ME','Maryland':'MD','Massachusetts':'MA',
    'Michigan':'MI','Minnesota':'MN','Mississippi':'MS','Missouri':'MO','Montana':'MT',
    'Nebraska':'NE','Nevada':'NV','New Hampshire':'NH','New Jersey':'NJ',
    'New Mexico':'NM','New York':'NY','North Carolina':'NC','North Dakota':'ND',
    'Ohio':'OH','Oklahoma':'OK','Oregon':'OR','Pennsylvania':'PA','Rhode Island':'RI',
    'South Carolina':'SC','South Dakota':'SD','Tennessee':'TN','Texas':'TX',
    'Utah':'UT','Vermont':'VT','Virginia':'VA','Washington':'WA',
    'West Virginia':'WV','Wisconsin':'WI','Wyoming':'WY',
}

df = pd.read_csv(BASE / 'data' / 'Homicides county (1).csv')
df = df[df['County'] != 'United States'].dropna(
    subset=['FIPS', 'Age-Adjusted Death Rate(†) - deaths per 100,000'])
df['fips_str'] = df['FIPS'].astype(int).astype(str).str.zfill(5)
df['State'] = df['fips_str'].str[:2].map(STATE_FIPS)
df['Rate'] = pd.to_numeric(df['Age-Adjusted Death Rate(†) - deaths per 100,000'], errors='coerce')
df['abbrev'] = df['State'].map(STATE_ABB)

ins = pd.read_csv(BASE / 'data' / 'HealthinsurancecoverageUS.csv')
ins = ins[ins['Location'] != 'United States'][['Location', '2023__Uninsured']].copy()
ins.columns = ['State', 'Uninsured_Rate']
ins['Uninsured_Rate'] = (ins['Uninsured_Rate'] * 100).round(1)
df = df.merge(ins, on='State', how='left')

out = []
for _, r in df.dropna(subset=['Rate']).iterrows():
    out.append({
        'fips': r['fips_str'],
        'county': r['County'],
        'state': r['State'] if pd.notna(r['State']) else '',
        'abbrev': r['abbrev'] if pd.notna(r['abbrev']) else '',
        'rate': round(float(r['Rate']), 1),
        'uninsured': round(float(r['Uninsured_Rate']), 1) if pd.notna(r['Uninsured_Rate']) else None,
    })

out_path = BASE / 'data' / 'county_data.json'
with open(out_path, 'w') as f:
    json.dump(out, f, separators=(',', ':'))
print(f"Wrote {len(out)} records to {out_path}")
