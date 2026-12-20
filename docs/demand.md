# Demand Input and Verification

## Demand data structure

Demand files may be **CSV** (`.csv`) or **Excel** (`.xlsx` / `.xls`, first
worksheet). Excel requires `openpyxl` or `xlrd` in QGIS's Python environment.

Required columns:

| Column | Meaning |
|---|---|
| `origin_lon` | Origin longitude, WGS84 decimal degrees |
| `origin_lat` | Origin latitude, WGS84 decimal degrees |
| `destination_lon` | Destination longitude, WGS84 decimal degrees |
| `destination_lat` | Destination latitude, WGS84 decimal degrees |

Optional columns:

| Column | Meaning | Default |
|---|---|---|
| `flow` | Demand rate in **vehicles per hour** | `1.0` |
| `hour` | Hour index, non-negative integer (e.g. 0–23) | `0` |

One row describes one OD pair at one hour. Multiple rows with the same OD
coordinates and different `hour` values define its hourly demand curve. The
plugin extracts the peak hour for the continuum solve.

Common aliases are accepted case-insensitively, including
`origin_longitude`, `origin_lng`, `origin_x`, `o_lon`, `orig_lat`,
`destination_longitude`, `dest_lon`, `dest_lat`, `destination_y`, `d_lon`,
`demand`, `trips`, `count`, and `h`.

### Example demand rows

| origin_lon | origin_lat | destination_lon | destination_lat | flow (veh/h) | hour |
|---|---|---|---|---|---|
| 103.815767 | 1.428941 | 103.732642 | 1.331394 | 12.4 | 8 |
| 103.815767 | 1.428941 | 103.732642 | 1.331394 | 8.0 | 9 |
| 103.818726 | 1.306954 | 103.875616 | 1.333459 | 8.1 | 9 |

### Example CSV

```text
origin_lon,origin_lat,destination_lon,destination_lat,flow,hour
103.815767,1.428941,103.732642,1.331394,2.1,7
103.815767,1.428941,103.732642,1.331394,12.4,8
103.815767,1.428941,103.732642,1.331394,8.0,9
103.818726,1.306954,103.875616,1.333459,5.5,8
103.818726,1.306954,103.875616,1.333459,8.1,9
```

The in-dialog **Demand format help** also shows this table and has a
**Save example CSV…** button.

## Demand modes

### 1. Random ODs (default tab)

- **Number of OD pairs**: default `7`.
- **Daily demand / OD**: default `50`.
- **Profile**: `urban_typical`, `flat`, `morning_peak`, `business`.
- **Seed**: `Random` or a fixed integer for reproducible sampling.
- **Sample O/D near road network**: when enabled (auto-checked when a Road
  layer is selected), O/D points are sampled along the selected road layer
  clipped to the WGS84 BBox, with a random perpendicular offset up to
  **Max offset from road (m)** (default `30 m`). Points stay inside the BBox.
- If unchecked, points are sampled uniformly inside the BBox.
- Output is a 24-hour hourly curve per OD pair; the table shows pair, hour,
  coordinates and flow.

### 2. CSV / Excel file

Select a `.csv`, `.xlsx`, or `.xls` file. Column aliases and defaults are
applied automatically.

### 3. Map selection

- Switching to this tab adds an **OpenStreetMap** XYZ basemap (if missing) and
  zooms to Singapore island (`103.60–104.05°E, 1.15–1.48°N`), preserving
  existing layers.
- Click **Pick origin on map**, then **Pick destination on map**; each pair is
  added with the current Flow and Hour values.
- Points are transformed from the map canvas CRS to WGS84.
- The table can be edited; rows can be removed or cleared.

## OD markers on the map

After loading a demand file, generating random demand, or picking OD pairs on the map,
the plugin plots the ODs on the QGIS map as two memory layers:

- **UAM OD origins** — green circle markers (fields `pair_id`, `lon`, `lat`);
- **UAM OD destinations** — red triangle markers (fields `pair_id`, `lon`, `lat`).

Markers are deduplicated per unique OD pair across hourly rows and are replaced
when the demand changes. Clearing map-selected demand removes the markers.
After random OD generation, an information popup confirms that the ODs are shown
on the map in the main QGIS window and identifies the two marker layers.

## Verification

Click **Verify demand**. Checks:

- required columns present and at least one data row;
- numeric coordinates, longitude in `[-180, 180]`, latitude in `[-90, 90]`;
- `flow` numeric and `>= 0`;
- `hour` non-negative integer;
- origin and destination lie inside the verification box:
  - valid WGS84 BBox fields if set;
  - otherwise the selected building layer extent transformed to WGS84.

The report summarizes bad rows, outside-box rows, and detailed row issues. **Run**
performs the same verification and refuses invalid demand.
