import pandas as pd

df = pd.read_csv('FinalProject/data/Homicides county (1).csv')
print(f'Total records: {len(df)}')
print(f'FIPS range: {df["FIPS"].min()} to {df["FIPS"].max()}')
print()
print('Unique FIPS state codes:', sorted(set(c // 1000 for c in df["FIPS"] if c > 0)))
print()
print('Sample data:')
print(df[['County', 'FIPS']].head(15).to_string())
