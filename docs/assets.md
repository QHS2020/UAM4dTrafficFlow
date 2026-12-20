# Example City Assets (Shanghai & Singapore)

Ready-to-use example datasets for UAM4dTrafficFlow are available in a separate
public repository:

**https://github.com/QHS2020/assets_uam4dtrafficflow**

Each city has its own folder containing a building layer, road network and a
randomly generated OD demand spreadsheet.

## Repository layout

```text
assets_uam4dtrafficflow/
├── README.md
├── DATA_LICENSES.md
├── shanghai/
│   ├── buildings_3d.gpkg
│   ├── roads.gpkg
│   ├── demand_random_7od.xlsx
│   ├── dataset_metadata.json
│   └── README.md
└── singapore/
    ├── buildings_3d.gpkg
    ├── roads.gpkg
    ├── demand_random_7od.xlsx
    ├── dataset_metadata.json
    └── README.md
```

## Download

```bash
git clone https://github.com/QHS2020/assets_uam4dtrafficflow.git
```

Or download individual files from the repository, for example:

```text
https://github.com/QHS2020/assets_uam4dtrafficflow/blob/main/shanghai/buildings_3d.gpkg
https://github.com/QHS2020/assets_uam4dtrafficflow/blob/main/shanghai/roads.gpkg
https://github.com/QHS2020/assets_uam4dtrafficflow/blob/main/shanghai/demand_random_7od.xlsx

https://github.com/QHS2020/assets_uam4dtrafficflow/blob/main/singapore/buildings_3d.gpkg
https://github.com/QHS2020/assets_uam4dtrafficflow/blob/main/singapore/roads.gpkg
https://github.com/QHS2020/assets_uam4dtrafficflow/blob/main/singapore/demand_random_7od.xlsx
```

## City datasets

| City | BBox WGS84 | Buildings | Roads | Suggested target CRS |
|---|---|---:|---:|---|
| Shanghai | `121.35, 31.15, 121.60, 31.30` | 60,756 | 18,058 | `EPSG:32651` |
| Singapore | `103.60, 1.15, 104.05, 1.48` | 126,264 | 84,191 | `EPSG:3414` |

### File schemas

**`buildings_3d.gpkg`** — layer `buildings`, polygon geometry, EPSG:4326:

| Field | Description |
|---|---|
| `osm_id` | OSM identifier (`way/...` or `relation/...`) |
| `osm_type` | `way` / `relation` |
| `building` | OSM building type |
| `name` | Optional name |
| `height_m` | Numeric building height in metres — **select this as Height field in the plugin** |
| `height_source` | `osm` / `median_fill` (Shanghai) or `OSM height` / `OSM building:levels` / `mean fill` (Singapore) |
| `levels` | Optional building levels |
| `known_height_m` | Original measured OSM height (Singapore; NaN if unknown) |

- **Shanghai** missing heights were filled with the median known height (18 m)
  and clamped to a minimum of 3 m.
- **Singapore** `height_m` includes mean-fill heights; use `known_height_m` if
  you need only measured heights.

**`roads.gpkg`** — layer `roads`, LineString geometry, EPSG:4326:

| Field | Description |
|---|---|
| `osm_id` | OSM identifier |
| `highway` | OSM highway class |
| `name` | Optional road name |

**`demand_random_7od.xlsx`** — two sheets:

- **`demand`** (first sheet): canonical plugin demand columns:
  `origin_lon, origin_lat, destination_lon, destination_lat, flow, hour`
  (168 rows = 7 OD pairs × 24 hours);
- **`od_pairs`**: the 7 unique OD pairs (`pair_id`, origin/destination
  coordinates).

Generation settings: 7 random pairs, seed `42`, `urban_typical` profile,
daily demand `50` per OD pair, peak hour `8`, O/D sampled near the road network
(clipped to the city BBox, lateral offset ≤ `30 m`).

## Use in the QGIS plugin

1. Download or clone the assets repository.
2. Add `buildings_3d.gpkg` (layer `buildings`) and `roads.gpkg` (layer `roads`)
   to QGIS.
3. Open the plugin:
   - **Building layer (3D)**: `buildings_3d`;
   - **Height field**: `height_m`;
   - **Road layer**: `roads`.
4. Set the BBox fields to the city BBox above.
5. Set **Target CRS** to `EPSG:32651` (Shanghai) or `EPSG:3414` (Singapore) —
   this is required because the grid spacings and heights are in metres.
6. On the **CSV / Excel file** demand tab, choose
   `<city>/demand_random_7od.xlsx` (plugin reads the first sheet `demand`) and
   click **Verify demand**. The OD points are also plotted as
   `UAM OD origins` / `UAM OD destinations` markers.
7. Adjust grid/FD parameters, click **Run**, then use **Show 3D grid**,
   **Track aircraft**, **Plot 3D solution**, **Airspace network** and
   **Save results**.

## Licenses

Building and road data are derived from **OpenStreetMap**
(© OpenStreetMap contributors, **ODbL 1.0**). Demand spreadsheets are synthetic
test data. See `DATA_LICENSES.md` and the repository README for attribution
requirements.
