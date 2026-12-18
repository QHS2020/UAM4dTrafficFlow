# Visualization and Result Analysis

## 3-D grid preview

**Show 3D grid** opens a sub-menu:

- **Grid only (fast)** — no building/road extraction;
- **Grid + roads**;
- **Grid + buildings**;
- **Grid + roads + buildings**.

Buildings/roads are extracted only when selected. The preview supports drag
rotate, wheel zoom, right-drag pan, double-click reset, face transparency,
vertical level range, and per-axis/boundary edge styles. When context is loaded,
**Show buildings** / **Show roads** checkboxes toggle visibility. Context is
hidden while actively dragging for responsiveness.

## Solver results on the QGIS map

After solving, two layers are added:

- **UAM density (…)** — raster of `rho_total` at peak total-density time and a
  low-altitude slice; styled with transparent zero background and 65% opacity;
- **UAM trajectories** — orange trajectory centre lines (1.8 mm) with `veh` and
  `z_mean` attributes.

## Aircraft trajectory tracker

**Track aircraft** opens a dialog to inspect individual aircraft as grid-cell
sequences:

- aircraft selector and Previous/Next buttons;
- sequence table: Step, Slot, `i`, `j`, `k`, Enter (s), Exit (s), Event/face;
- step slider, row click, Play/Pause with interval control;
- map layers **UAM tracked path** and **UAM tracked aircraft**;
- **Zoom to aircraft**.

## 3-D solution plot

**Plot 3D solution** shows all tracked vehicle centerlines in 3-D, colored by OD
class with an origin/destination legend. Sub-options select optional road and
building context. The plot dialog has checkboxes to toggle trajectories,
buildings and roads, Reset view, and **Save image…**.

## Airspace network and bottlenecks

**Airspace network** builds a directed NetworkX graph from all trajectories:

- nodes: occupied 3-D grid cells `(i, j, k)` with cell-centre coordinates,
  aircraft/visit counts, OD classes and origin/destination flags;
- edges: consecutive distinct cells along trajectories, with `length_m`,
  `aircraft`, `traversals`, `classes`, mean `travel_time_s`;
- analysis: length-weighted edge/node betweenness centrality, OD shortest-path
  counts, bridges, articulation points, per-OD reachability, edge connectivity
  and minimum edge cuts;
- dialog tabs: Bottleneck edges, Bottleneck nodes, OD connectivity/cuts;
- **Add network to map** adds `UAM airspace network nodes` (`PointZ`) and
  `UAM airspace network edges` (`LineStringZ`);
- **Save network…** writes GraphML, node/edge CSVs and bottleneck JSON.

## Save results

**Save results** opens a folder chooser starting in the OS Documents folder's
`UAM4dTrafficFlow_results` subfolder. Files:

| File | Contents |
|---|---|
| `density_timeseries.npz` | `rho_total`, result arrays, grid axes, `valid` mask |
| `density_slice.tif` | peak density slice GeoTIFF (when GDAL available) |
| `trajectory_grid_sequences.csv` | one row per aircraft grid step |
| `trajectories_summary.csv` | per-aircraft summary |
| `centerlines.csv` | centerline point coordinates |
| `centerlines.gpkg` | 3-D centerline LineStrings |
| `metadata.json` | CRS, grid metadata, counts, solver totals, file list |
