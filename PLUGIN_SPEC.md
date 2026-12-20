# UAM4dTrafficFlow QGIS Plugin — Agent Handoff Specification

## 1. Scope and audience

This file documents the local QGIS plugin in `plugin/` and its interfaces with
`src/uam4d_traffic_flow/` so other agents can modify, test, or extend it without
re-discovering the workflow.

Important repository state:

- `src/`, `plugin/`, `pyproject.toml`, `LICENSE`, and `docs_private/` are
  currently git-ignored until paper acceptance (see `.gitignore`).
- Only `README.md` and `figs/` are tracked.
- Do not stage/commit ignored plugin or source files unless the release
  condition changes.
- Test data, scripts, generated plots, and Shanghai run artifacts live under
  `docs_private/shanghai_test/`.

## 2. Installation and runtime environment

Tested environment:

- QGIS `3.34.15`, QGIS Python `/usr/bin/python3` `3.10.12` with PyQGIS `qgis` and `osgeo`.
- A separate conda env `microscopic` (Python 3.12) has the solver dependencies
  (`numpy`, `pandas`, `geopandas`, `scipy`, `shapely`, `pyproj`, etc.).
- The two environments are separate; QGIS runs with system Python and does NOT
  see conda packages automatically.

Required setup for the plugin inside QGIS's Python:

```bash
/usr/bin/python3 -m pip install --user \
  "numpy>=1.24,<2" "pandas>=2.0" "scipy>=1.10" \
  "geopandas>=0.14" "shapely>=2.0" "pyproj>=3.6" "tqdm>=4.66"
/usr/bin/python3 -m pip install --user --no-deps -e /home/qhs/ProgramApps/Programs/SocialPhysics/UAM4dTrafficFlow
```

Excel demand input additionally needs `openpyxl` (`.xlsx`) or `xlrd` (`.xls`)
in QGIS's Python.

Link the plugin into the QGIS profile for development:

```bash
ln -s /home/qhs/ProgramApps/Programs/SocialPhysics/UAM4dTrafficFlow/plugin \
  ~/.local/share/QGIS/QGIS3/profiles/default/python/plugins/uam4d_traffic_flow_qgis
```

The folder name `uam4d_traffic_flow_qgis` must NOT be `uam4d_traffic_flow`: QGIS
imports the plugin under its folder name and would shadow the solver package
`uam4d_traffic_flow`, breaking `from uam4d_traffic_flow import SpaceTimeUrbanGrid`.

Then enable **UAM4dTrafficFlow** in
`Plugins → Manage and Install Plugins → Installed`.

## 3. Plugin entry points and module map

| File | Responsibility |
|---|---|
| `plugin/metadata.txt` | QGIS metadata: name `UAM4dTrafficFlow`, min QGIS 3.28, experimental, tags. |
| `plugin/__init__.py` | `classFactory(iface)` → `UAM4dTrafficFlowPlugin`. |
| `plugin/uam4d_traffic_flow_plugin.py` | Adds toolbar icon/menu action; lazily creates `UAM4dDialog`; `unload()` removes UI. |
| `plugin/dialog.py` | Main dialog `UAM4dDialog`; all UI workflows, background solve worker `_MacroSolveWorker`. |
| `plugin/macro_worker.py` | `layer_to_gdf`, `read_od_csv`, `run_macro` (grid build → Eikonal → continuum → tracing → centerlines). |
| `plugin/demand_io.py` | CSV/Excel loading, canonical column mapping, demand verification, temp CSV writing. |
| `plugin/osm_download.py` | Overpass OSM building/road fetch (tiled, parallel, gzip, cache, cancel), parsing, height extraction, GeoJSON export. |
| `plugin/osm_pbf.py` | Local/Singapore PBF road extraction using GDAL OSM driver (`pyogrio.read_dataframe`), GPKG cache; Singapore PBF downloaded via 4 parallel HTTP Range parts with resume, mirror fallback (openstreetmap.fr → BBBike), OSMHeader validation, progress/cancel. |
| `plugin/solution_plot.py` | `Solution3DPlotDialog`: 3-D plot of all solved trajectory centerlines with optional road/building context, toggles, reset, Save image. |
| `plugin/grid_preview.py` | Interactive QPainter 3-D structured-grid preview dialog. |
| `plugin/trajectory_tracker.py` | Post-solve individual aircraft grid-sequence tracker dialog + map layers. |
| `plugin/results_export.py` | Save-results bundle and cross-platform default output directory. |
| `plugin/airspace_network.py` | Builds NetworkX 3-D airspace `DiGraph` from trajectories; computes bottleneck edges/nodes, bridges, articulation points and OD cuts; exports GraphML/CSV/JSON. |
| `plugin/network_dialog.py` | `AirspaceNetworkDialog`: bottleneck tabs, map layer creation (`UAM airspace network nodes/edges`), network export. |
| `plugin/net.py` | Auto-detects HTTP(S) proxy (`UAM4D_PROXY`, env vars, QGIS setting `uam4d_traffic_flow/proxy_url`, GNOME gsettings / Windows registry / macOS scutil) and installs a urllib ProxyHandler for all plugin downloads. |
| `plugin/building3d_download.py` | Optional 3D-GloBFP (CC BY 4.0) Figshare tile index/download, bbox filtering, `Height`→`height_m` normalization, caching. |
| `plugin/map_context.py` | Loads default OpenStreetMap XYZ basemap and focuses map canvas on Singapore island when Map selection tab is first opened. |
| `plugin/visualize.py` | Adds result density raster and centerline vector layer to QGIS project. |
| `src/uam4d_traffic_flow/continuum.py` | Local solver source; irregular solver `run()` gained `progress_callback`. |

### Class/function signatures worth preserving

```python
# plugin/dialog.py
class _MacroSolveWorker(QObject):
    progress = pyqtSignal(int, str)     # percent 0..100, message
    finished = pyqtSignal(object)       # (grid, res, trajs, center_lines)
    failed = pyqtSignal(str)

class UAM4dDialog(QDialog):
    def __init__(self, iface, parent=None)

# plugin/macro_worker.py
def layer_to_gdf(layer, fields) -> geopandas.GeoDataFrame
def read_od_csv(path) -> pandas.DataFrame  # columns origin, destination, flow, [hour]
def run_macro(building_layer, height_field, csv_path, *,
              T, deltax, deltay, deltaz, deltat, Z1, vf, kj, n,
              crs="EPSG:3414", road_layer=None, nt=60,
              progress_callback=None, buildings_gdf=None
              ) -> tuple[grid, res, trajs, center_lines]

# plugin/demand_io.py
def canonicalize_demand_table(df) -> pandas.DataFrame
def load_demand_file(path) -> pandas.DataFrame
def verify_demand_table(df, *, bbox=None) -> DemandReport
def write_demand_csv(df, path=None) -> str

# plugin/demand_generator.py
def generate_random_od_demand(*, n_pairs=7, bbox=..., daily_demand=50.0,
                              profile='urban_typical', seed=None) -> pandas.DataFrame

# plugin/osm_download.py
def build_overpass_query(bbox) -> str
def parse_osm_buildings(payload, *, levels_to_m=3.0) -> geopandas.GeoDataFrame
def fetch_osm_buildings(bbox, *, bbox_crs="EPSG:4326", timeout=120.0,
                        endpoints=None, levels_to_m=3.0) -> geopandas.GeoDataFrame
def download_osm_buildings(bbox, *, output_path=None, ...) -> tuple[path|None, gdf]

# plugin/grid_preview.py
def build_grid_geometry(x0, x1, y0, y1, z0, z1, deltax, deltay, deltaz) -> GridGeometry
def bounds_from_layer(layer, target_crs) -> tuple[xmin,xmax,ymin,ymax]
def bounds_from_bbox(bbox, target_crs, bbox_crs="EPSG:4326") -> tuple
class GridPreviewDialog(QDialog)

# plugin/trajectory_tracker.py
class TrajectoryTrackerDialog(QDialog)

# plugin/results_export.py
def default_results_directory() -> pathlib.Path
def export_results(grid, res, trajs, center_lines, output_dir) -> list[str]

# plugin/airspace_network.py
def build_airspace_network(grid, trajs) -> networkx.DiGraph
def analyze_network_bottleneck(graph, *, top_n=20) -> dict
def export_network(graph, analysis, output_dir) -> list[str]
class AirspaceNetworkDialog(QDialog)
```

## 4. Main dialog workflow and widget state

Demand loading/generation/map selection calls `_plot_demand_markers(df)`, which
replaces memory layers `UAM OD origins` (green circle) and `UAM OD destinations`
(red triangle), fields `pair_id`, `lon`, `lat` in EPSG:4326, deduplicated per
unique OD pair across hourly rows. `csv_widget.fileChanged` triggers
`_on_demand_file_changed()` which loads/validates the file and plots markers.

`UAM4dDialog` contains:

1. **Building layer** combo (`QgsMapLayerComboBox`, vector layers only) + **Height field** combo.
2. **Road layer** combo (currently decorative/unused by solver).
3. **Demand tabs** (`QTabWidget`):
   - **Random ODs** (index 0, default)
   - **CSV / Excel file** (index 1): `QgsFileWidget`, filter `*.csv *.xlsx *.xls`.
   - **Random ODs**: `QSpinBox` count (default 7), `QDoubleSpinBox` daily demand
     (default 50), profile combo (`urban_typical`, `flat`, `morning_peak`,
     `business`), seed spin (-1=Random), checkbox **Sample O/D near road network**
     (auto-checked on `road_combo.layerChanged`) with **Max offset from road (m)**
     spin (default 30), button **Generate random OD demand**;
     `road_sampling.extract_road_lines_wgs84()` extracts/clips selected road layer
     to BBox; `demand_generator.generate_random_od_demand(road_lines=...,
     road_offset_m=...)` samples along weighted road segments with lateral offset;
     empty/absent road layer gives a clear error; unchecked uses uniform BBox;
     calls `demand_generator.generate_random_od_demand` (self-contained profile
     tables, no `uam4d_traffic_flow` import) with current BBox and
     populates `random_table` (pair/hour/coords/flow) plus peak-hour summary;
     `_load_current_demand()` returns this DataFrame when tab index 2 is active.
   - **Map selection** (index 2): on first activation adds an `OpenStreetMap` XYZ layer
     (if missing) and focuses the canvas on Singapore island bbox
     `(103.60, 1.15, 104.05, 1.48)` with 5% margin via `map_context.ensure_singapore_osm`;
     existing layers are preserved. Then buttons `Pick origin on map` / `Pick destination on map`
     (`QgsMapToolEmitPoint` on `iface.mapCanvas()`), flow/hour spinners,
     editable `QTableWidget` columns
     `origin_lon, origin_lat, destination_lon, destination_lat, flow, hour`,
     remove-selected/clear buttons.
   - **Verify demand** button opens a `QMessageBox` report.
   - **Demand format help** button opens a `QDialog` with `QTextBrowser` HTML
     (`DEMAND_FORMAT_HELP_HTML`): required/optional columns, units, aliases,
     formatted example rows table, example CSV, verification rules, format
     requirements, plus **Save example CSV…** writing `DEMAND_EXAMPLE_CSV` via
     `QFileDialog.getSaveFileName` (default: OS results folder). The CSV/Excel
     tab also shows a concise inline summary label.
4. **WGS84 BBox** numeric line edits `Xmin`, `Ymin`, `Xmax`, `Ymax`.
5. Grid parameters: `deltax`, `deltay`, `deltaz`, `deltat`, `Z1`, `T`, `vf`, `kj`, `n`, target CRS.
6. Progress bar (`QProgressBar` 0–100), status label.
7. BBox fields are initialized to Singapore island `(103.60, 1.15, 104.05, 1.48)`;
   both building and road OSM download buttons are enabled when the bbox is valid.
8. Buttons:
   - `Load OSM roads` (next to Road layer combo; tiled Overpass download with
     2 workers, ~100 km² tiles, gzip, per-tile cache/resume, per-tile progress,
     Cancel, background `_OsmDownloadWorker`/`QThread`; selects `OSM roads (bbox)`)
   - `OSM PBF roads` menu button: **Download Singapore PBF extract (~38 MB) &
     load roads** (resumable download + local GDAL OSM parse) or **Load local
     .osm.pbf file…**; cached GPKG road layer `OSM PBF roads`; background
     `_PbfRoadsWorker`, progress/cancel.
   - `Download OSM buildings`
   - `Show 3D grid`
   - `Track aircraft`
   - `Save results`
   - `Run`
   - `Close`

Button enable rules (enforced in `dialog.py`):

- `Download OSM buildings`: valid finite WGS84 bbox with lon in `[-180,180]`,
  lat in `[-90,90]`, `xmin < xmax`, `ymin < ymax`; disabled while downloading or solving.
- `Show 3D grid`: building layer selected or valid bbox, and not solving.
- `Track aircraft`: enabled after a successful solve with truthy `trajs`.
- `Save results`: enabled after a successful solve with stored `grid` and `res`.
- `Plot 3D solution`: enabled after a successful solve with stored
  `_solve_center_lines`; menu options: Trajectories only / + roads / + buildings /
  + roads + buildings. Uses `GridGeometry` from solved grid axes, all
  `_solve_center_lines`, optional `extract_preview_context`, and opens
  `Solution3DPlotDialog`.
- `Optional 3D buildings (GloBFP)`: next to Building layer combo; enabled when
  bbox valid and not busy; downloads 3D-GloBFP tile(s) in `_Glob3DBuildingWorker`,
  caches filtered GeoJSON/tiles under `CacheLocation/UAM4dTrafficFlow/3d_buildings`,
  loads `3D-GloBFP buildings (bbox)` and selects `height_m`.
- `Airspace network`: enabled after a successful solve with truthy `trajs`; opens
  `network_dialog.AirspaceNetworkDialog` (also adds network nodes/edges layers and
  exports GraphML/CSV/JSON).
- During solve (`_solving=True`): Run, Verify, Close, Save, Track, Download all disabled.
- `reject()` and `closeEvent()` are blocked while `_solving=True` with a status warning.
- During solve `network_btn` is disabled like Track/Save; after result it is enabled
  when `trajs` is non-empty.
- Closing/rejecting is never blocked by a running task. Solves and
  OSM/3D-building/PBF downloads run in parentless `QThread`s tracked in
  module-level `_ACTIVE_BACKGROUND_TASKS`; closing/rejecting sets
  `_solve_cancel_event` and/or `_download_cancel_event`, cancels the worker
  (solver checks cancel per stage/slot via `SolveCancelled`; downloads via
  `DownloadCancelled`), and hides the dialog. The Cancel button relabels to
  **Cancel solver** during a solve and **Cancel download** during downloads.

## 5. Data contracts

### 5.1 Buildings

- Input: QGIS polygon vector layer with a numeric height field selected in the dialog.
- `layer_to_gdf(layer, [height_field])` converts geometries via `geom.asWkt()` and
  attrs via `feat[k]`, CRS from `layer.crs().authid()`.
- `macro_worker.run_macro` renames the chosen height field to `height_m`, transforms
  to EPSG:4326, queries OD endpoint heights against building footprints, and grid is
  built in requested target CRS.
- `SpaceTimeUrbanGrid.set_buildings` drops buildings whose resolved height is below
  `min_height`; `NaN` heights compare false and are dropped. The plugin does **not**
  impute missing OSM heights in the default flow.
- No minimum clearance parameter exists. To enforce clearance:
  - horizontal: buffer building footprints in a metric CRS before `set_buildings`;
  - vertical: add clearance to the height field before `set_buildings`;
  - `set_buildings(min_height=...)` only filters short buildings, it does not raise them.
- `grid.build_ceil2z(v_max, dt_safety)` rounds building floors up to the next
  `deltaz` level; `SpaceTimeUrbanGrid(snap=...)` rounds `z_min` to `snap`;
  `min_cell_height` merges thin vertical levels.

### 5.2 Demand

Canonical columns:

```
origin_lon, origin_lat, destination_lon, destination_lat, flow, hour
```

- Required: first four coordinates. Optional `flow` default `1.0`, `hour` default `0`.
- Accepted aliases include `origin_longitude`, `origin_lng`, `o_lon`, `origin_x`,
  `orig_lon`, `dest_lon`, `d_lon`, `dest_x`, `destination_latitude`, `d_lat`,
  `demand`, `trips`, `count`, `h`, etc. (see `demand_io._ALIASES`).
- Mouse-picked coordinates are transformed from map canvas CRS to EPSG:4326.
- Verification (`verify_demand_table`) checks:
  - required columns present;
  - numeric coordinates;
  - longitude `[-180,180]`, latitude `[-90,90]`;
  - `flow` numeric and `>= 0`;
  - `hour` non-negative integer;
  - origin and destination inside verification bbox if supplied (bbox is required
    for a passing verification; without one report has an error);
  - returns `DemandReport(ok, n_rows, n_valid_rows, n_format_error_rows,
    n_outside_box, errors, row_issues, bbox, clean_df)`.
- Verification bbox in dialog: valid WGS84 BBox fields if set; otherwise selected
  building layer extent transformed to EPSG:4326.
- `write_demand_csv(clean_df)` writes canonical CSV for `macro_worker.read_od_csv`
  and always includes `hour` (fake 0 if missing), avoiding the old missing-hour crash.
- Excel reading uses first worksheet; requires `openpyxl`/`xlrd` in QGIS Python.

### 5.3 OSM download

- `fetch_osm_buildings` queries Overpass for `way["building"]` and
  `relation["building"]` with `out body geom;` inside WGS84 bbox.
- Height parsing: explicit `height` (`m`, `ft`/`'` converted), else
  `building:levels × 3.0 m`; no imputation when both absent (`height_m=NaN`).
- Relation geometry assembles open/closed member ways with `polygonize`.
- Output GeoDataFrame columns:
  `osm_id, osm_type, building, name, height_m, levels, geometry` in EPSG:4326.
- Dialog saves temporary GeoJSON, loads as `OSM buildings (bbox)`, selects it as
  building layer and selects `height_m` if present.
- `_request_overpass` retries each endpoint (`attempts_per_endpoint=2`, short
  backoff), sends `Connection: close`/`Accept-Encoding: identity`, catches
  `http.client.HTTPException`/`IncompleteRead` and falls back across endpoints;
  final error is wrapped as `Overpass download failed (connection interrupted or
  endpoint unavailable): ...`.
- OSM downloads are **tiled**: `bbox_tiles()` splits the bbox to ≤100 km²
  tiles (default `DEFAULT_TILE_AREA_KM2=100`, max 64 tiles; Singapore bbox gives
  24 tiles). `_fetch_tiled_osm()` requests tiles sequentially with 1 s pause,
  per-tile progress callback (`progress_callback(fraction, message)`),
  per-tile cache + full-bbox cache, deduplication by `osm_id`, and cancel
  checks (`cancel_event` / `DownloadCancelled`). A failed tile leaves cached
  completed tiles so clicking again resumes missing tiles. The dialog adds a
  determinate progress bar + **Cancel download** button; closing/rejecting a
  dialog during download sets the cancel event (worker stops after the current
  request/tile and reports cancelled).
- Both road and building Overpass downloads are cached as GeoJSON under
  `QStandardPaths.CacheLocation/UAM4dTrafficFlow/osm` (fallback
  `~/.cache/UAM4dTrafficFlow/osm`), keyed by normalized bbox + query options
  (road highway regex / building levels_to_m), default max age 7 days. Cache hits
  set `gdf.attrs['from_cache']=True` and skip Overpass; `use_cache=False` bypasses.
- Default Overpass endpoints: `https://overpass-api.de/api/interpreter`,
  `https://overpass.kumi.systems/api/interpreter`.
  In Shanghai testing `https://overpass.openstreetmap.fr/api/interpreter` worked
  when others failed; consider adding/retrying endpoints.

### 5.4 Solver result tuple

`run_macro(...)` and `_MacroSolveWorker.finished` return:

```python
(grid, res, trajs, center_lines)
```

- `grid`: `SpaceTimeUrbanGrid` with
  - `xs` (Nx+1), `ys` (Ny+1), `z_planes` (Nz+1), `valid` bool `(Nx,Ny,Nz)`,
    `Nx,Ny,Nz`, `crs` (often `"EPSG:3414"` / `"EPSG:32651"`), `cell_bounds(i,j,k)
    -> (x0,x1,y0,y1,z0,z1)`, `z_min`, `h_max_building`, etc.
- `res` dict keys include:
  - `rho_total` shape `(Nt+1, Nx, Ny, Nz)`;
  - `rho_final` `(P, Nx, Ny, Nz)` (when present);
  - `rho_by_class` (optional), `vehicles_by_class` `(Nt+1, P)`;
  - `injected`, `blocked`, `arrivals`, `clipped` (arrays length P);
  - `origin_cells`, `dest_cells` `(P, 3)`;
  - `deltat`, `rho_max`, `fd_func`, etc.
- `trajs`: list of dicts, one per aircraft trajectory:
  - `p`: OD class index;
  - `t0`: entry time (seconds);
  - `od`: `((origin_x, origin_y), (destination_x, destination_y))` in grid CRS;
  - `cells`: numpy int array shape `(N, 4)` columns `[slot, i, j, k]`;
  - `faces`: array/str events per step (`enter_system`, `carried_over_slot`, face ids);
  - `times`: numpy float array `(N, 2)` columns `[enter_s, exit_s]`.
- `center_lines`: list of `(N_points, 3)` arrays `[x, y, z]` in grid CRS units
  (metres) from `uam4d_traffic_flow.geo_utils.get_tube_center_lines(trajs, grid)`.

## 6. Solve concurrency and progress contract

- `_run()` validates layer/field/params/demand, writes canonical demand CSV, extracts
  building layer to GeoDataFrame on the **main thread**, then calls `_start_solve`.
- `_start_solve` creates `QThread` + `_MacroSolveWorker`, moves worker to thread,
  connects:
  - `worker.progress -> _on_solve_progress` (updates progress bar/status);
  - `worker.finished -> _on_solve_finished` (adds result layers, stores result tuple);
  - `worker.failed -> _on_solve_failed`;
  - worker finished/failed → `thread.quit`; thread finished cleans refs and re-enables controls.
- Never read QGIS layers from the worker thread; pass `buildings_gdf` instead.
- `MultiClassContinuumModel3DSolverGivenIrregularGrid.run` accepts
  `progress_callback(done_slots, total_slots)` called at 0 and after each slot.
- `run_macro(progress_callback=callback)` callback signature:
  `callback(fraction: float 0..1, message: str)`.
  Stage mapping:
  - 0.0 Preparing inputs
  - 0.10 Building obstacle-aware grid
  - 0.22 Preparing Eikonal solve
  - 0.25→0.85 Solving continuum model `(done/total slots)`
  - 0.86 Tracing trajectories
  - 0.86→0.98 `(done_traces/total_traces)`
  - 0.99 Building tube centre lines
  - 1.0 Finished
- When `progress_callback` is None, `run_macro` keeps `tqdm` enabled; when supplied,
  tqdm output is disabled.

## 7. Post-processing dialogs

### 7.1 3-D grid preview (`grid_preview.py`)

- Button `Show 3D grid` launches `GridPreviewDialog(geometry, parent=self)`.
- Builds regular structured grid from building layer extent (preferred) or bbox,
  transformed into target CRS; respects `deltax/deltay/deltaz/Z1`.
- Limits: `MAX_PREVIEW_CELLS=250_000`, `MAX_PREVIEW_LINES=60_000`; raises readable
  ValueError if exceeded.
- Interactive `QPainter` widget: left-drag rotate, wheel zoom, right-drag pan,
  double-click reset.
- Controls: face transparency slider (default 75% = alpha 0.25), vertical level
  range spinboxes, edge styles for X/Y/Z/boundary (color, width, solid/dashed/
  dotted/dash-dot).
- Accepts `buildings`/`roads`/`context_notes` from `extract_preview_context`
  (selected building layer + height field, selected road layer, target CRS).
  Draws roads and extruded building prisms under the grid lines; context is
  capped (`MAX_PREVIEW_BUILDINGS=2500`, `MAX_PREVIEW_ROAD_LINES=5000`) and is
  skipped during active drag/pan (`_fast_context`) for responsiveness.
- Does **not** show the obstacle-aware building mask, only regular grid
  lines/faces plus optional building/road context.

### 7.2 Trajectory tracker (`trajectory_tracker.py`)

- Button `Track aircraft` opens non-modal `TrajectoryTrackerDialog(grid, trajs, iface, parent)`.
- Lists aircraft `#index · class p · t0 · rows`; prev/next buttons.
- Sequence table columns: `Step, Slot (t_m), i, j, k, Enter (s), Exit (s), Event / face`.
- Slider/table click/Play timer (default 500 ms, 100–5000 ms) moves current step.
- Creates/updates project layers:
  - `UAM tracked path` (LineString through cell centres, fields `aircraft`, `steps`);
  - `UAM tracked aircraft` (Point current marker, fields `aircraft, step, slot, i, j, k, enter_s, exit_s, event`).
- `Zoom to aircraft` fits map canvas to trajectory centers with 10% margin.
- All geometry assumes `grid.cell_bounds(i,j,k)` and CRS from `grid.crs`.

### 7.3 Save results (`results_export.py`)

- Button `Save results` opens `QFileDialog.getExistingDirectory` starting at
  `default_results_directory()`.
- `default_results_directory()` uses Qt `QStandardPaths.DocumentsLocation` when
  available/writable (Windows/macOS/Linux `Documents`), otherwise `Path.home()`;
  returns `<base>/UAM4dTrafficFlow_results`.
- Saves into chosen folder:
  - `density_timeseries.npz` — `rho_total`, numeric result arrays (`rho_final`,
    `rho_by_class`, `vehicles_by_class`, `injected`, `blocked`, `arrivals`,
    `clipped`, `origin_cells`, `dest_cells` when present), `xs`, `ys`,
    `z_planes`, `valid`;
  - `density_slice.tif` — peak-total-density slice at z_idx=min(1,Nz-1) via GDAL
    if `osgeo` import works (silently skipped otherwise);
  - `trajectory_grid_sequences.csv` — columns:
    `aircraft, class, t0_s, origin_x, origin_y, destination_x, destination_y,
    step, slot, i, j, k, enter_s, exit_s, event, cell_center_x, cell_center_y,
    cell_center_z`;
  - `trajectories_summary.csv` — `aircraft, class, t0_s, n_grid_rows,
    distinct_cells, duration_s, origin_x, origin_y, destination_x, destination_y`;
  - `centerlines.csv` — `aircraft, point_index, x, y, z`;
  - `centerlines.gpkg` — layer `centerlines`, fields `veh`, `z_mean`, 3-D LineString,
    if geopandas writing succeeds;
  - `metadata.json` — UTC timestamp, CRS, grid shape/axes/valid cells, counts,
    solver totals, file list, optional density slice info.
- Optional GDAL/GeoPackage failures are caught and do not abort CSV/NPZ/metadata save.

### 7.4 Visualization (`visualize.py`)

- `add_results(iface, grid, res, trajs, center_lines)`:
  - writes `/tmp/uam4d_rho_total.tif` and adds `UAM density (t=..., z=...)` with a
    `QgsSingleBandPseudoColorRenderer` transparent-at-zero YlOrRd ramp and 65%
    opacity (fixed black background covering roads);
  - adds memory layer `UAM trajectories` with bright orange line renderer
    (`255,109,0`, 1.8 mm; fields `veh`, `z_mean`);
  - pushes message bar notification.
- Known caveat: fixed temp raster path can collide across runs; `results_export.py`
  writes chosen-path outputs instead.

## 7.5 3-D airspace network and bottleneck analysis

`plugin/airspace_network.py` builds a directed NetworkX graph from
`grid` + `trajs`:

- Node key = 3-D cell tuple `(i, j, k)`. Attributes include `i,j,k,x,y,z`
  (cell-centre metres in `grid.crs`), `aircraft` (unique trajectories visiting),
  `visits` (all trajectory rows), `classes` (comma-separated OD class ids),
  `origin_for`, `destination_for`, `is_origin`, `is_destination`.
- Edges connect successive *distinct* cells (consecutive repeated cells from
  `carried_over_slot` rows are skipped). Attributes: `length_m` (3-D centre
  distance), `aircraft` (unique trajectories), `traversals`, `classes`,
  `travel_time_s` (mean entry-time difference).
- `graph.graph['od_pairs']` lists OD records with class, origin/destination
  cells, OD xy coordinates and aircraft count.
- `analyze_network_bottleneck` computes length-weighted edge/node betweenness
  centrality, OD shortest-path edge counts, bridges and articulation points on the
  undirected projection, and per-OD minimum edge cuts / edge connectivity.
  `bottleneck_edges` are ranked by betweenness then OD path count/usage;
  `primary_bottleneck` is the top edge.
- 3D-GloBFP tile downloads (`building3d_download._download_file`) support 4-way
  parallel HTTP Range parts (`TILE_CHUNK_SIZE=8 MB`, per-part `.part` resume),
  fresh cache-busted Figshare URLs on each attempt (avoids 403 from expired
  signed redirects), 403/incomplete retries, ZIP header validation, and
  single-stream fallback.
- `network_dialog.AirspaceNetworkDialog` shows three tabs (edges, nodes, OD cuts),
  can add 3-D `PointZ`/`LineStringZ` memory layers named
  `UAM airspace network nodes` / `UAM airspace network edges`, and saves
  `airspace_network.graphml`, `airspace_network_nodes.csv`,
  `airspace_network_edges.csv`, `airspace_network_bottlenecks.json`.
- Dependency: **`networkx>=3.0`** added to `pyproject.toml`; install in QGIS's
  Python if not present (`/usr/bin/python3 -m pip install --user networkx`).
  There is currently no root `requirements.txt`; pyproject/docs are the source of
  truth.

## 7.6 Example city asset repository

Public example datasets are hosted at:

- **Repository:** https://github.com/QHS2020/assets_uam4dtrafficflow
- **Clone:** `git clone https://github.com/QHS2020/assets_uam4dtrafficflow.git`
- **Raw base URL:**
  `https://raw.githubusercontent.com/QHS2020/assets_uam4dtrafficflow/main/`

Layout:

```text
shanghai/
  buildings_3d.gpkg      layer "buildings", EPSG:4326, field height_m
  roads.gpkg             layer "roads", EPSG:4326, fields osm_id/highway/name
  demand_random_7od.xlsx sheets "demand" (canonical columns) and "od_pairs"
  dataset_metadata.json  feature counts, fields, bbox, generation settings
singapore/               same files for Singapore
README.md, DATA_LICENSES.md
```

City parameters:

| City | BBox WGS84 | Target CRS | buildings features | roads features |
|---|---|---|---:|---:|
| Shanghai | `121.35, 31.15, 121.60, 31.30` | `EPSG:32651` | 60,756 | 18,058 |
| Singapore | `103.60, 1.15, 104.05, 1.48` | `EPSG:3414` | 126,264 | 84,191 |

Asset schemas and data provenance:

- Buildings: `osm_id`, `osm_type`, `building`, `name`, `height_m` (usable
  numeric height), `height_source`; Singapore additionally `known_height_m`;
  Shanghai `height_m` = OSM height or median-fill 18 m clamped to ≥3 m;
  Singapore `height_m` includes mean-fill values.
- Roads: `osm_id`, `highway`, `name`, LineString.
- Demand Excel first sheet `demand` has canonical columns
  `origin_lon, origin_lat, destination_lon, destination_lat, flow, hour`
  (168 rows = 7 pairs × 24 h); second sheet `od_pairs` lists 7 unique pairs.
  Generated with `plugin.demand_generator.generate_random_od_demand`:
  `n_pairs=7`, `daily_demand=50`, `profile="urban_typical"`, `seed=42`,
  `road_offset_m=30`, near-road sampling clipped to the city bbox; peak hour 8.
- License: OpenStreetMap-derived data © OpenStreetMap contributors, ODbL 1.0.

Agent usage contract:

1. Clone/download the assets repo and load `buildings_3d.gpkg` (`buildings`) and
   `roads.gpkg` (`roads`) into QGIS or GeoPandas.
2. Plugin dialog: choose `buildings_3d`, height field `height_m`, road layer
   `roads`; set BBox to the city bbox and target CRS to the metric CRS above.
3. Demand: use `demand_random_7od.xlsx` on the CSV/Excel tab (plugin reads first
   sheet) or generate with the Random ODs tab; verify demand and run.
4. Docs page for users: `docs/assets.md` in the main repository / Read the Docs.

## 8. Known bugs / limitations / todos for other agents

1. **Destination height query bug in `plugin/macro_worker.py`**:
   `origins` and `destinations` are built, but `query_building_heights` is called
   only with `origins`; destination endpoints fall back to 0.0 in
   `combine_height_into_flows_od`. Fix by concatenating origin and destination
   details (or querying both) before combining.
2. **Peak-hour trajectory time offset**:
   `extract_peak_hour_demand` keeps hour e.g. 8 while solver horizon starts at
   t=0; `demand_to_initial_states` encodes absolute hour offset (8*3600s).
   Time-dependent tracing can clip to last history slot and hit `min_speed=0.1`
   at jam cells, inflating durations. In Shanghai tests we normalized
   `peak['hour'] = 0` before both solver and trajectory tracing.
3. **Building height selection**:
   `macro_worker.run_macro` calls `grid.set_buildings(buildings.to_crs(crs))`
   without explicit `height_cols=("height_m",)`. If input has
   `known_height_m`/`building:levels` columns, default precedence may use those
   instead of the selected field. Pass explicit `height_cols` when touching this.
4. **No clearance argument**: add buffering/height offset before `set_buildings`.
5. **Road layer is unused**: `road_layer` accepted by `run_macro`/dialog but not
   used in grid/solver; only placeholder for overlay.
6. **Grid vertical resolution**: fixed in `macro_worker.run_macro` — grid now uses
   `build_ceil2z(v_max=fd(0), dt_safety=0.98)` to collapse arbitrary OSM/
   3D-GloBFP heights to `deltaz` levels, avoiding tiny CFL substeps/hangs;
   solver creation emits `Continuum solver ready: grid ... sub-step(s)/slot`
   and fails fast if `n_sub > 5000`.
7. **OSM height coverage**: many OSM buildings lack `height`/`building:levels`;
   `set_buildings` silently drops them. For Shanghai all-building analysis we
   filled missing heights with median 18 m and clamped min 3 m outside plugin;
   plugin itself does not impute.
8. **Overpass reliability**: public endpoints rate-limit/fail; default endpoint
   list lacks `overpass.openstreetmap.fr` (worked during Shanghai tests).
9. **QGIS Python deps**: `pandas`/`geopandas`/`tqdm` not present by default in
   `/usr/bin/python3`; install before testing `_run`, demand IO, export, preview
   map layers. `osgeo` is present in QGIS Python but not in conda env.
10. **`save results` optional outputs**: GDAL GeoTIFF and GPKG writes are
    best-effort; verify agent tests cover both success and fallback paths.

## 9. Test and reference artifacts

- `docs_private/shanghai_test/` contains:
  - `run_shanghai_final.py`, `run_shanghai_all_buildings.py`,
    `check_all_buildings.py`, `plot_results.py`, `prepare_data.py`;
  - `summary_final.json`, `summary_allbuildings.json`,
    `all_buildings_height_check.json`;
  - `shanghai_buildings_all.geojson`, `shanghai_buildings_all_filled.geojson`,
    `shanghai_roads.geojson`, `demand_24h.csv`, `selected_od_pairs.csv`;
  - `result_final_*.npz`, `result_allbuildings_*.npz`, `trajectories_*.csv`;
  - `plots/shanghai_solution_overview.{png,pdf}`,
    `plots/shanghai_density_centerlines_map.png`,
    `plots/shanghai_centerlines_3d.png`.
- Quick static check:

```bash
cd /home/qhs/ProgramApps/Programs/SocialPhysics/UAM4dTrafficFlow
python3 -m py_compile plugin/*.py src/uam4d_traffic_flow/continuum.py
/usr/bin/python3 -m py_compile plugin/*.py
```

- Offscreen PyQGIS smoke pattern:

```bash
QT_QPA_PLATFORM=offscreen /usr/bin/python3 - <<'PY'
import sys
sys.path.insert(0, "/home/qhs/ProgramApps/Programs/SocialPhysics/UAM4dTrafficFlow")
from qgis.core import QgsApplication
app = QgsApplication([], False); app.initQgis()
from plugin.dialog import UAM4dDialog
from plugin import grid_preview, trajectory_tracker, results_export
print("plugin imports OK")
app.exitQgis()
PY
```

Remember: `/tmp` test scripts are ephemeral; persist reusable tests under
`plugin/` only if you intentionally add tracked/ignored test code, otherwise
under `docs_private/`.

## 10. Appendix: external QGIS imagery software (not part of repo plugin)

Context from prior task — downloading open remote-sensing imagery in QGIS:

- **Export current map view**: `Project → Import/Export → Export Map to Image...`,
  check *Append georeference information (embedded or via world file)*; supports
  PNG/JPG/TIFF/PDF. Exports rendered canvas, not raw bands.
- **STAC native tab**: available in QGIS 3.42+, not QGIS 3.34; Earth Search
  STAC endpoint `https://earth-search.aws.element84.com/v1` streams Sentinel-2
  L2A COGs without auth.
- **Plugins** (install via QGIS plugin manager):
  - `Optical Downloader` — Sentinel-2 L2A / Landsat 8/9 from Microsoft Planetary
    Computer, no account, clipped georeferenced GeoTIFF from drawn/polygon AOI.
  - `Sentinel Download` — bulk Sentinel-1/2 from Copernicus Data Space (free
    account) for AOI layer/GPKG; outputs GeoTIFFs/indices/composites.
  - `Sentinel Hub` — Sentinel-1/2/3/5P + Copernicus DEM; CDSE/Sentinel Hub account.
  - `Semi-Automatic Classification Plugin (SCP)` — Download products tab,
    Sentinel-2/Landsat search/download/reflectance; bbox by coords/map clicks.
  - `QuickMapServices` — browse XYZ/WMS basemaps/imagery; use with Export Map to
    Image for snapshots, not raw band downloads.
- Licensing: Sentinel/Landsat open (Copernicus/USGS attribution); Google/Bing/Esri
  World Imagery are not open data; check EOX Sentinel-2 cloudless and tile terms.
