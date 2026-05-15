"""
Replace the county section in scatterplot_dashboard.html with the
time-series-aware version (year slider + animated choroplethmapbox).
"""
import json, pathlib, re

BASE = pathlib.Path(__file__).parent
HTML_PATH = BASE / 'scatterplot_dashboard.html'

# ── Load data ────────────────────────────────────────────────────────────────
with open(BASE / 'data' / 'county_data.json') as f:
    county_data = json.load(f)

with open(BASE / 'data' / 'county_timeseries.json') as f:
    county_ts = json.load(f)

county_json = json.dumps(county_data, separators=(',', ':'))
ts_json     = json.dumps(county_ts,   separators=(',', ':'))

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

NEW_SECTION = """
    <!-- COUNTY MAP SECTION (time-series) -->
    <section class="section" id="county-section" style="margin-top:10px;">
      <div style="padding:10px 14px 4px;display:flex;align-items:flex-start;justify-content:space-between;flex-wrap:wrap;gap:8px;">
        <div>
          <h2 style="margin:0 0 4px;font-size:1.15rem;color:#f3f4f6;">County-Level Suicide Rates &amp; Healthcare Coverage</h2>
          <p style="margin:0;color:#9ca3af;font-size:0.88rem;">Click any state on the choropleth map above to zoom in. Use the year slider to explore trends 2014&ndash;2024.</p>
        </div>
        <div id="county-year-ctrl" style="display:none;align-items:center;gap:10px;">
          <span style="color:#9ca3af;font-size:0.82rem;">Year</span>
          <input id="county-year-slider" type="range" min="0" max="10" step="1" value="10"
            style="width:160px;accent-color:#3b82f6;cursor:pointer;" />
          <span id="county-year-label" style="color:#60a5fa;font-weight:700;min-width:36px;text-align:center;font-size:1rem;">2024</span>
          <button id="county-play-btn" title="Play / Pause"
            style="background:rgba(59,130,246,0.15);border:1px solid rgba(59,130,246,0.4);color:#60a5fa;border-radius:8px;padding:4px 12px;cursor:pointer;font-size:0.85rem;">
            &#9654; Play
          </button>
        </div>
      </div>
      <div id="county-placeholder" style="display:flex;align-items:center;justify-content:center;height:320px;color:#4b5563;font-size:1rem;flex-direction:column;gap:12px;">
        <span style="font-size:3rem;">&#128507;</span>
        <span style="font-weight:600;">Select a state to explore its counties</span>
      </div>
      <div id="county-map-wrap" style="display:none;">
        <div id="county-map-plotly" style="width:100%;height:500px;"></div>
      </div>
      <div id="county-top5-wrap" style="display:none;padding:8px 14px 14px;">
        <h3 style="margin:0 0 8px;color:#f3f4f6;font-size:0.95rem;">
          Top 5 Counties &mdash;
          <span id="county-top5-state-label" style="color:#60a5fa;"></span>
          <span id="county-top5-year-label" style="color:#9ca3af;font-size:0.82rem;margin-left:6px;"></span>
          <span style="color:#6b7280;font-size:0.78rem;margin-left:4px;">(state-trend estimated)</span>
        </h3>
        <table style="width:100%;border-collapse:collapse;font-size:0.88rem;">
          <thead>
            <tr style="background:#1e293b;">
              <th style="padding:8px 10px;text-align:left;color:#94a3b8;font-weight:700;border-bottom:1px solid rgba(255,255,255,0.08);">Rank</th>
              <th style="padding:8px 10px;text-align:left;color:#94a3b8;font-weight:700;border-bottom:1px solid rgba(255,255,255,0.08);">County</th>
              <th style="padding:8px 10px;text-align:right;color:#94a3b8;font-weight:700;border-bottom:1px solid rgba(255,255,255,0.08);">Rate (per 100k)</th>
              <th style="padding:8px 10px;text-align:right;color:#94a3b8;font-weight:700;border-bottom:1px solid rgba(255,255,255,0.08);">State Uninsured %</th>
            </tr>
          </thead>
          <tbody id="county-top5-tbody"></tbody>
        </table>
      </div>
    </section>

    <script>
    (function() {
      var COUNTY_DATA = """ + county_json + """;
      var COUNTY_TS   = """ + ts_json + """;
      var STATE_GEO   = """ + geo_json + """;
      var YEARS = ['2014','2015','2016','2017','2018','2019','2020','2021','2022','2023','2024'];
      var MEDALS = ['\U0001f947','\U0001f948','\U0001f949','4\ufe0f\u20e3','5\ufe0f\u20e3'];

      var currentStateCode = null;
      var currentYear = '2024';
      var mapInitialized = false;
      var playTimer = null;

      var mapDiv    = document.getElementById('county-map-plotly');
      var mapWrap   = document.getElementById('county-map-wrap');
      var holder    = document.getElementById('county-placeholder');
      var top5Wrap  = document.getElementById('county-top5-wrap');
      var top5Tbody = document.getElementById('county-top5-tbody');
      var top5Label = document.getElementById('county-top5-state-label');
      var top5YrLbl = document.getElementById('county-top5-year-label');
      var yearCtrl  = document.getElementById('county-year-ctrl');
      var slider    = document.getElementById('county-year-slider');
      var yearLabel = document.getElementById('county-year-label');
      var playBtn   = document.getElementById('county-play-btn');

      // Index county data by fips
      var countyByFips = {};
      COUNTY_DATA.forEach(function(r) { countyByFips[r.fips] = r; });

      // State name lookup
      var stateNameByAbbrev = {};
      COUNTY_DATA.forEach(function(r) { if (r.abbrev && r.state) stateNameByAbbrev[r.abbrev] = r.state; });

      function getRates(counties, yr) {
        return counties.map(function(r) {
          var ts = COUNTY_TS[r.fips];
          return (ts && ts[yr] != null) ? ts[yr] : r.rate;
        });
      }

      function renderCountyMap(stateCode, yr) {
        var counties = COUNTY_DATA.filter(function(r) { return r.abbrev === stateCode; });
        if (!counties.length) { clearCountyMap(); return; }

        var geo = STATE_GEO[stateCode] || {lat:39,lon:-98,zoom:3};
        var stateName = stateNameByAbbrev[stateCode] || stateCode;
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
          }),
          hovertemplate: '%{text}<extra></extra>',
          colorscale: [
            [0.0,'#edf8fb'],[0.2,'#b2e2e2'],[0.4,'#66c2a4'],
            [0.6,'#2ca25f'],[0.8,'#e5814d'],[1.0,'#7b0d1e'],
          ],
          zmin: zmin, zmax: zmax,
          marker: { line: { width: 0.5, color: 'rgba(255,255,255,0.4)' } },
          colorbar: {
            title: { text: 'Rate<br>per 100k', font: { size: 11, color: '#f3f4f6' } },
            thickness: 14, len: 0.65,
            tickfont: { color: '#f3f4f6', size: 10 },
            bgcolor: 'rgba(0,0,0,0)', bordercolor: 'rgba(255,255,255,0.1)',
          },
          name: '',
        };

        var layout = {
          mapbox: {
            style: 'carto-darkmatter',
            center: { lat: geo.lat, lon: geo.lon },
            zoom: geo.zoom,
          },
          paper_bgcolor: 'rgba(0,0,0,0)',
          margin: { l:0, r:0, t:0, b:0 },
          font: { family: 'Georgia, serif', color: '#f3f4f6' },
          hoverlabel: { bgcolor: '#111827', font: { color: '#f3f4f6' } },
          height: 500,
        };

        holder.style.display = 'none';
        mapWrap.style.display = 'block';
        yearCtrl.style.display = 'flex';

        if (!mapInitialized) {
          Plotly.newPlot(mapDiv, [trace], layout, { displayModeBar: false, responsive: true });
          mapInitialized = true;
        } else {
          Plotly.react(mapDiv, [trace], layout, { displayModeBar: false, responsive: true });
        }

        // Top-5 table
        var pairs = counties.map(function(r, i) { return { county: r, rate: rates[i] }; });
        pairs.sort(function(a, b) { return b.rate - a.rate; });
        var top5 = pairs.slice(0, 5);

        top5Label.textContent = stateName;
        top5YrLbl.textContent = '(' + yr + ')';
        top5Tbody.innerHTML = top5.map(function(p, i) {
          var medal = MEDALS[i] || String(i + 1);
          var unins = p.county.uninsured != null ? p.county.uninsured + '%' : 'N/A';
          return '<tr style="border-bottom:1px solid rgba(255,255,255,0.06);">' +
            '<td style="padding:8px 10px;color:#94a3b8;">' + medal + '</td>' +
            '<td style="padding:8px 10px;color:#e5e7eb;font-weight:500;">' + p.county.county + '</td>' +
            '<td style="padding:8px 10px;color:#f87171;font-weight:700;text-align:right;">' + p.rate.toFixed(1) + '</td>' +
            '<td style="padding:8px 10px;color:#cbd5e1;text-align:right;">' + unins + '</td>' +
            '</tr>';
        }).join('');
        top5Wrap.style.display = 'block';
      }

      function clearCountyMap() {
        mapWrap.style.display = 'none';
        top5Wrap.style.display = 'none';
        holder.style.display = 'flex';
        yearCtrl.style.display = 'none';
        currentStateCode = null;
        stopPlay();
      }

      function updateYear(yr) {
        currentYear = yr;
        yearLabel.textContent = yr;
        slider.value = String(YEARS.indexOf(yr));
        if (currentStateCode) renderCountyMap(currentStateCode, yr);
      }

      // Slider
      slider.addEventListener('input', function() {
        stopPlay();
        updateYear(YEARS[parseInt(slider.value, 10)]);
      });

      // Play / Pause
      function stopPlay() {
        if (playTimer) { clearInterval(playTimer); playTimer = null; }
        playBtn.innerHTML = '&#9654; Play';
      }
      playBtn.addEventListener('click', function() {
        if (playTimer) { stopPlay(); return; }
        playBtn.innerHTML = '&#9646;&#9646; Pause';
        playTimer = setInterval(function() {
          var idx = YEARS.indexOf(currentYear);
          idx = (idx + 1) % YEARS.length;
          updateYear(YEARS[idx]);
          if (idx === YEARS.length - 1) stopPlay();
        }, 900);
      });

      // Listen for state selection from main dashboard
      window.addEventListener('stateSelected', function(e) {
        var codes = e.detail && e.detail.codes;
        var code = Array.isArray(codes) && codes.length === 1 ? codes[0] : null;
        if (!code) { clearCountyMap(); return; }
        currentStateCode = code;
        renderCountyMap(code, currentYear);
        document.getElementById('county-section').scrollIntoView({ behavior: 'smooth', block: 'start' });
      });

      // Also sync when dashboard year changes (line chart clicks)
      window.addEventListener('dashboardYearChanged', function(e) {
        var yr = String(e.detail && e.detail.year);
        if (YEARS.includes(yr)) updateYear(yr);
      });

    })();
    </script>"""

# ── Read and patch HTML ──────────────────────────────────────────────────────
html = HTML_PATH.read_text()

# Remove old county section (between <!-- COUNTY MAP SECTION --> and the closing </section> + <script> block)
old_pattern = re.compile(
    r'\s*<!-- COUNTY MAP SECTION.*?</script>\s*</section>',
    re.DOTALL
)
html_new = old_pattern.sub('', html)
removed = len(html) - len(html_new)
print(f"Removed {removed} chars of old section")

# Inject new section before </main>
if '</main>' in html_new:
    html_new = html_new.replace('</main>', NEW_SECTION + '\n</main>', 1)
    HTML_PATH.write_text(html_new)
    print(f"Done. File is now {len(html_new.splitlines())} lines.")
else:
    print("ERROR: </main> not found")
