import shapefile
from pathlib import Path

shp_path = Path('FinalProject/data/New folder/Suicide_Mortality_Rate_(Counties).shp')
reader = shapefile.Reader(str(shp_path))
fields = [field[0] for field in reader.fields[1:]]
print(f'All Fields ({len(fields)}): {fields}')
print()

# Show first 5 records
for i in range(min(5, len(reader))):
    rec = reader.record(i)
    data = dict(zip(fields, rec))
    print(f'Record {i+1}:')
    print(f'  County: {data.get("COUNTY_NAM")}')
    print(f'  FIPS: {data.get("COUNTY_FIP")}')
    print(f'  Suicide Rate: {data.get("SUICIDE_AD")}')
    print(f'  Deaths: {data.get("SUICIDE_DI")}')
    print()
