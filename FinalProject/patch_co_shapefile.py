import json

with open('data/colorado_shapefile.json') as f:
    co_sf = json.load(f)

co_json_str = json.dumps(co_sf)

with open('scatterplot_dashboard.html') as f:
    html = f.read()

# 1. Inject CO_SHAPEFILE data right after COUNTY_TS line
marker = '\n      var COUNTY_TS   = '
start = html.find(marker)
if start == -1:
    print('ERROR: COUNTY_TS not found'); exit(1)
end = html.find('\n', start + 1) + 1
inject_line = '\n      var CO_SHAPEFILE = ' + co_json_str + ';\n'
html = html[:end] + inject_line + html[end:]
print('Injected CO_SHAPEFILE')

# 2. Replace rates + tooltip section in renderCountyMap
old_rates = """        var stateName = stateNameByAbbrev[stateCode] || stateCode;
        var rates = getRates(counties, yr);

        var all_rates_flat = [];
        counties.forEach(function(r) {
          var ts = COUNTY_TS[r.fips];
          if (ts) { YEARS.forEach(function(y) { if (ts[y] != null) all_rates_flat.push(ts[y]); }); }
          else all_rates_flat.push(r.rate);
        });
        var zmin = Math.min.apply(null, all_rates_flat);
        var zmax = Math.max.apply(null, all_rates_flat);

        var trace = {
          type: 'choroplethmapbox',
          geojson: 'https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json',
          locations: counties.map(function(r) { return r.fips; }),
          z: rates,
          text: counties.map(function(r, i) {
            return '<b>' + r.county + '</b><br>' +
              'Year: <b>' + yr + '</b><br>' +
              'Suicide Rate: <b>' + rates[i].toFixed(1) + '</b> per 100k<br>' +
              (r.uninsured != null ? 'State Uninsured (2023): <b>' + r.uninsured + '%</b>' : '');
          }),"""

new_rates = """        var stateName = stateNameByAbbrev[stateCode] || stateCode;

        // For Colorado use precise CDPHE shapefile data (actual age-adjusted rates + CI)
        var useShapefile = (stateCode === 'CO');
        var rates = useShapefile
          ? counties.map(function(r) { var sf = CO_SHAPEFILE[r.fips]; return sf ? sf.rate : r.rate; })
          : getRates(counties, yr);

        var all_rates_flat = [];
        counties.forEach(function(r) {
          if (useShapefile) {
            var sf = CO_SHAPEFILE[r.fips];
            if (sf) { all_rates_flat.push(sf.rate, sf.lower_ci, sf.upper_ci); }
          } else {
            var ts = COUNTY_TS[r.fips];
            if (ts) { YEARS.forEach(function(y) { if (ts[y] != null) all_rates_flat.push(ts[y]); }); }
            else all_rates_flat.push(r.rate);
          }
        });
        var zmin = Math.min.apply(null, all_rates_flat);
        var zmax = Math.max.apply(null, all_rates_flat);

        var trace = {
          type: 'choroplethmapbox',
          geojson: 'https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json',
          locations: counties.map(function(r) { return r.fips; }),
          z: rates,
          text: counties.map(function(r, i) {
            if (useShapefile) {
              var sf = CO_SHAPEFILE[r.fips];
              if (sf) {
                var compColor = sf.comparison.indexOf('Higher') >= 0 ? '#f87171'
                  : sf.comparison.indexOf('Lower') >= 0 ? '#34d399' : '#94a3b8';
                return '<b>' + r.county + '</b><br>' +
                  'Suicide Rate: <b>' + sf.rate.toFixed(1) + '</b> per 100k<br>' +
                  '95% CI: [' + sf.lower_ci.toFixed(1) + ', ' + sf.upper_ci.toFixed(1) + ']<br>' +
                  'State Avg: <b>' + sf.state_rate.toFixed(1) + '</b><br>' +
                  '<span style=\"color:' + compColor + ';\">' + sf.comparison + '</span>';
              }
            }
            return '<b>' + r.county + '</b><br>' +
              'Year: <b>' + yr + '</b><br>' +
              'Suicide Rate: <b>' + rates[i].toFixed(1) + '</b> per 100k<br>' +
              (r.uninsured != null ? 'State Uninsured (2023): <b>' + r.uninsured + '%</b>' : '');
          }),"""

if old_rates in html:
    html = html.replace(old_rates, new_rates, 1)
    print('Replaced rates+tooltip section OK')
else:
    print('ERROR: old_rates section not found')

# 3. Update the Top-5 table rows
old_top5 = """        top5Tbody.innerHTML = top5.map(function(p, i) {
          var medal = MEDALS[i] || String(i + 1);
          var unins = p.county.uninsured != null ? p.county.uninsured + '%' : 'N/A';
          return '<tr style="border-bottom:1px solid rgba(255,255,255,0.06);">' +
            '<td style="padding:8px 10px;color:#94a3b8;">' + medal + '</td>' +
            '<td style="padding:8px 10px;color:#e5e7eb;font-weight:500;">' + p.county.county + '</td>' +
            '<td style="padding:8px 10px;color:#f87171;font-weight:700;text-align:right;">' + p.rate.toFixed(1) + '</td>' +
            '<td style="padding:8px 10px;color:#cbd5e1;text-align:right;">' + unins + '</td>' +
            '</tr>';
        }).join('');"""

new_top5 = """        top5Tbody.innerHTML = top5.map(function(p, i) {
          var medal = MEDALS[i] || String(i + 1);
          if (useShapefile) {
            var sf = CO_SHAPEFILE[p.county.fips];
            if (sf) {
              var compColor = sf.comparison.indexOf('Higher') >= 0 ? '#f87171'
                : sf.comparison.indexOf('Lower') >= 0 ? '#34d399' : '#94a3b8';
              var compShort = sf.comparison.replace(' Than State Average', '');
              return '<tr style="border-bottom:1px solid rgba(255,255,255,0.06);">' +
                '<td style="padding:8px 10px;color:#94a3b8;">' + medal + '</td>' +
                '<td style="padding:8px 10px;color:#e5e7eb;font-weight:500;">' + p.county.county + '</td>' +
                '<td style="padding:8px 10px;color:#f87171;font-weight:700;text-align:right;">' + sf.rate.toFixed(1) + '</td>' +
                '<td style="padding:8px 10px;font-size:0.8rem;text-align:right;color:' + compColor + ';">' + compShort + '</td>' +
                '</tr>';
            }
          }
          var unins = p.county.uninsured != null ? p.county.uninsured + '%' : 'N/A';
          return '<tr style="border-bottom:1px solid rgba(255,255,255,0.06);">' +
            '<td style="padding:8px 10px;color:#94a3b8;">' + medal + '</td>' +
            '<td style="padding:8px 10px;color:#e5e7eb;font-weight:500;">' + p.county.county + '</td>' +
            '<td style="padding:8px 10px;color:#f87171;font-weight:700;text-align:right;">' + p.rate.toFixed(1) + '</td>' +
            '<td style="padding:8px 10px;color:#cbd5e1;text-align:right;">' + unins + '</td>' +
            '</tr>';
        }).join('');"""

if old_top5 in html:
    html = html.replace(old_top5, new_top5, 1)
    print('Replaced top5 rows OK')
else:
    print('ERROR: old_top5 not found')

# 4. Add CDPHE source note after top5Label assignment
old_label = "        top5Label.textContent = stateName;"
new_label = """        top5Label.textContent = stateName;
        // Source note for Colorado shapefile data
        var noteEl = document.getElementById('county-co-note');
        if (!noteEl) {
          noteEl = document.createElement('div');
          noteEl.id = 'county-co-note';
          noteEl.style.cssText = 'color:#6b7280;font-size:0.75rem;margin-top:2px;';
          top5Wrap.firstElementChild.appendChild(noteEl);
        }
        noteEl.textContent = useShapefile ? 'Source: CDPHE shapefile \u2014 official age-adjusted rates with 95% CI' : '';"""

if old_label in html:
    html = html.replace(old_label, new_label, 1)
    print('Replaced top5Label OK')
else:
    print('ERROR: old_label not found')

with open('scatterplot_dashboard.html', 'w') as f:
    f.write(html)
print('Done writing file')
