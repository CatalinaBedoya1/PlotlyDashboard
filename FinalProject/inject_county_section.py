import json, pathlib

BASE = pathlib.Path(__file__).parent

with open(BASE / 'data' / 'county_data.json') as f:
    county_data = json.load(f)

county_json = json.dumps(county_data, separators=(',', ':'))

state_geo = {
    "AL":{"lat":32.8,"lon":-86.8,"zoom":5.5},"AK":{"lat":64.2,"lon":-153.4,"zoom":3.0},
    "AZ":{"lat":34.3,"lon":-111.1,"zoom":5.5},"AR":{"lat":34.8,"lon":-92.2,"zoom":5.5},
    "CA":{"lat":37.3,"lon":-119.4,"zoom":5.0},"CO":{"lat":39.0,"lon":-105.3,"zoom":5.5},
    "CT":{"lat":41.6,"lon":-72.7,"zoom":7.5},"DE":{"lat":38.9,"lon":-75.5,"zoom":7.5},
    "FL":{"lat":28.0,"lon":-82.5,"zoom":5.5},"GA":{"lat":32.7,"lon":-83.4,"zoom":5.5},
    "HI":{"lat":20.5,"lon":-157.5,"zoom":5.5},"ID":{"lat":44.5,"lon":-114.3,"zoom":5.0},
    "IL":{"lat":40.0,"lon":-89.2,"zoom":5.5},"IN":{"lat":40.0,"lon":-86.1,"zoom":6.0},
    "IA":{"lat":42.0,"lon":-93.5,"zoom":5.5},"KS":{"lat":38.5,"lon":-98.3,"zoom":5.5},
    "KY":{"lat":37.5,"lon":-85.3,"zoom":5.5},"LA":{"lat":31.0,"lon":-91.8,"zoom":5.5},
    "ME":{"lat":45.4,"lon":-69.0,"zoom":6.0},"MD":{"lat":39.0,"lon":-76.8,"zoom":6.5},
    "MA":{"lat":42.2,"lon":-71.5,"zoom":7.0},"MI":{"lat":44.3,"lon":-84.5,"zoom":5.5},
    "MN":{"lat":46.4,"lon":-93.1,"zoom":5.0},"MS":{"lat":32.7,"lon":-89.7,"zoom":5.5},
    "MO":{"lat":38.5,"lon":-92.5,"zoom":5.5},"MT":{"lat":47.0,"lon":-110.0,"zoom":5.0},
    "NE":{"lat":41.5,"lon":-99.9,"zoom":5.5},"NV":{"lat":39.3,"lon":-116.6,"zoom":5.0},
    "NH":{"lat":43.7,"lon":-71.6,"zoom":6.5},"NJ":{"lat":40.1,"lon":-74.5,"zoom":6.5},
    "NM":{"lat":34.5,"lon":-106.1,"zoom":5.5},"NY":{"lat":42.9,"lon":-75.5,"zoom":5.5},
    "NC":{"lat":35.5,"lon":-79.4,"zoom":5.5},"ND":{"lat":47.5,"lon":-100.4,"zoom":5.5},
    "OH":{"lat":40.4,"lon":-82.8,"zoom":6.0},"OK":{"lat":35.5,"lon":-97.5,"zoom":5.5},
    "OR":{"lat":43.9,"lon":-120.6,"zoom":5.5},"PA":{"lat":40.9,"lon":-77.8,"zoom":6.0},
    "RI":{"lat":41.7,"lon":-71.5,"zoom":8.5},"SC":{"lat":33.9,"lon":-80.9,"zoom":6.0},
    "SD":{"lat":44.4,"lon":-100.2,"zoom":5.5},"TN":{"lat":35.8,"lon":-86.4,"zoom":5.5},
    "TX":{"lat":31.1,"lon":-99.7,"zoom":4.5},"UT":{"lat":39.4,"lon":-111.1,"zoom":5.5},
    "VT":{"lat":44.0,"lon":-72.7,"zoom":6.5},"VA":{"lat":37.9,"lon":-79.4,"zoom":5.5},
    "WA":{"lat":47.4,"lon":-120.4,"zoom":5.5},"WV":{"lat":38.6,"lon":-80.6,"zoom":6.0},
    "WI":{"lat":44.5,"lon":-89.6,"zoom":5.5},"WY":{"lat":43.0,"lon":-107.5,"zoom":5.5},
}

geo_json = json.dumps(state_geo)

section = """
    <!-- COUNTY MAP SECTION -->
    <section class="section" id="county-section" style="margin-top:10px;">
      <div style="padding:10px 14px 4px;">
        <h2 style="margin:0 0 4px;font-size:1.15rem;color:#f3f4f6;">County-Level Suicide Rates &amp; Healthcare Coverage</h2>
        <p style="margin:0;color:#9ca3af;font-size:0.88rem;">Click any state on the choropleth map above to zoom in and reveal county-level data. Hover over counties for details.</p>
      </div>
      <div id="county-placeholder" style="display:flex;align-items:center;justify-content:center;height:320px;color:#4b5563;font-size:1rem;flex-direction:column;gap:12px;">
        <span style="font-size:3rem;">&#128507;</span>
        <span style="font-weight:600;">Select a state to explore its counties</span>
      </div>
      <div id="county-map-wrap" style="display:none;">
        <div id="county-map-plotly" style="width:100%;height:500px;"></div>
      </div>
      <div id="county-top5-wrap" style="display:none;padding:8px 14px 14px;">
        <h3 style="margin:0 0 8px;color:#f3f4f6;font-size:0.95rem;">Top 5 Counties by Suicide Rate &mdash; <span id="county-top5-state-label" style="color:#60a5fa;"></span></h3>
        <table style="width:100%;border-collapse:collapse;font-size:0.88rem;">
          <thead>
            <tr style="background:#1e293b;">
              <th style="padding:8px 10px;text-align:left;color:#94a3b8;font-weight:700;border-bottom:1px solid rgba(255,255,255,0.08);">Rank</th>
              <th style="padding:8px 10px;text-align:left;color:#94a3b8;font-weight:700;border-bottom:1px solid rgba(255,255,255,0.08);">County</th>
              <th style="padding:8px 10px;text-align:right;color:#94a3b8;font-weight:700;border-bottom:1px solid rgba(255,255,255,0.08);">Suicide Rate (per 100k)</th>
              <th style="padding:8px 10px;text-align:right;color:#94a3b8;font-weight:700;border-bottom:1px solid rgba(255,255,255,0.08);">State Uninsured %</th>
            </tr>
          </thead>
          <tbody id="county-top5-tbody"></tbody>
        </table>
      </div>
    </section>

    <script>
    (function() {
      const COUNTY_DATA = """ + county_json + """;
      const STATE_GEO   = """ + geo_json + """;
      const MEDALS = ['\U0001F947','\U0001F948','\U0001F949','4\ufe0f\u20e3','5\ufe0f\u20e3'];

      let currentStateCode = null;
      let mapInitialized = false;
      const mapDiv    = document.getElementById('county-map-plotly');
      const mapWrap   = document.getElementById('county-map-wrap');
      const placeholder = document.getElementById('county-placeholder');
      const top5Wrap  = document.getElementById('county-top5-wrap');
      const top5Tbody = document.getElementById('county-top5-tbody');
      const top5Label = document.getElementById('county-top5-state-label');

      const stateNameByAbbrev = {};
      COUNTY_DATA.forEach(r => { if(r.abbrev && r.state) stateNameByAbbrev[r.abbrev] = r.state; });

      function renderCountyMap(stateCode) {
        const counties = COUNTY_DATA.filter(r => r.abbrev === stateCode);
        if (!counties.length) { clearCountyMap(); return; }

        const geo = STATE_GEO[stateCode] || {lat:39,lon:-98,zoom:3};
        const stateName = stateNameByAbbrev[stateCode] || stateCode;
        const rates = counties.map(r => r.rate);

        const trace = {
          type: 'choroplethmapbox',
          geojson: 'https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json',
          locations: counties.map(r => r.fips),
          z: rates,
          text: counties.map(r =>
            '<b>' + r.county + '</b><br>' +
            'Suicide Rate: <b>' + r.rate.toFixed(1) + '</b> per 100k<br>' +
            (r.uninsured != null ? 'State Uninsured (2023): <b>' + r.uninsured + '%</b>' : '')
          ),
          hovertemplate: '%{text}<extra></extra>',
          colorscale: [
            [0.0, '#edf8fb'],[0.2, '#b2e2e2'],[0.4, '#66c2a4'],
            [0.6, '#2ca25f'],[0.8, '#e5814d'],[1.0, '#7b0d1e'],
          ],
          zmin: Math.min(...rates),
          zmax: Math.max(...rates),
          marker: { line: { width: 0.5, color: 'rgba(255,255,255,0.4)' } },
          colorbar: {
            title: { text: 'Rate<br>per 100k', font: { size: 11, color: '#f3f4f6' } },
            thickness: 14, len: 0.65,
            tickfont: { color: '#f3f4f6', size: 10 },
            bgcolor: 'rgba(0,0,0,0)', bordercolor: 'rgba(255,255,255,0.1)',
          },
          name: '',
        };

        const layout = {
          mapbox: {
            style: 'carto-darkmatter',
            center: { lat: geo.lat, lon: geo.lon },
            zoom: geo.zoom,
          },
          paper_bgcolor: 'rgba(0,0,0,0)',
          margin: { l: 0, r: 0, t: 0, b: 0 },
          font: { family: 'Georgia, serif', color: '#f3f4f6' },
          hoverlabel: { bgcolor: '#111827', font: { color: '#f3f4f6' } },
          height: 500,
        };

        placeholder.style.display = 'none';
        mapWrap.style.display = 'block';

        if (!mapInitialized) {
          Plotly.newPlot(mapDiv, [trace], layout, { displayModeBar: false, responsive: true });
          mapInitialized = true;
        } else {
          Plotly.react(mapDiv, [trace], layout, { displayModeBar: false, responsive: true });
        }

        // Top-5 table
        const sorted = [...counties].sort((a, b) => b.rate - a.rate).slice(0, 5);
        top5Label.textContent = stateName;
        top5Tbody.innerHTML = sorted.map((r, i) => {
          const medal = MEDALS[i] || String(i + 1);
          const unins = r.uninsured != null ? r.uninsured + '%' : 'N/A';
          return '<tr style="border-bottom:1px solid rgba(255,255,255,0.06);">' +
            '<td style="padding:8px 10px;color:#94a3b8;">' + medal + '</td>' +
            '<td style="padding:8px 10px;color:#e5e7eb;font-weight:500;">' + r.county + '</td>' +
            '<td style="padding:8px 10px;color:#f87171;font-weight:700;text-align:right;">' + r.rate.toFixed(1) + '</td>' +
            '<td style="padding:8px 10px;color:#cbd5e1;text-align:right;">' + unins + '</td>' +
            '</tr>';
        }).join('');
        top5Wrap.style.display = 'block';

        // Smooth scroll into view
        document.getElementById('county-section').scrollIntoView({ behavior: 'smooth', block: 'start' });
      }

      function clearCountyMap() {
        mapWrap.style.display = 'none';
        top5Wrap.style.display = 'none';
        placeholder.style.display = 'flex';
        currentStateCode = null;
      }

      window.addEventListener('stateSelected', function(e) {
        const codes = e.detail && e.detail.codes;
        const code = Array.isArray(codes) && codes.length === 1 ? codes[0] : null;
        if (!code) { clearCountyMap(); return; }
        if (code !== currentStateCode) {
          currentStateCode = code;
          renderCountyMap(code);
        }
      });
    })();
    </script>"""

html_path = BASE / 'scatterplot_dashboard.html'
html = html_path.read_text()

if 'county-section' in html:
    print("County section already present, skipping.")
elif '</main>' in html:
    html = html.replace('</main>', section + '\n</main>', 1)
    html_path.write_text(html)
    print(f"Done. File is now {len(html.splitlines())} lines.")
else:
    print("ERROR: </main> tag not found")
