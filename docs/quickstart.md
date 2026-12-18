# Quick Start

This walkthrough runs the plugin on a Singapore example.

## 1. Load building and road data

- **Building layer (3D):** choose a polygon layer with a numeric height field.
  - Click **Download OSM buildings** for OSM buildings in the BBox.
  - Or choose **Optional 3D buildings (GloBFP)** to download 3D-GloBFP
    footprints/heights (CC BY 4.0) for the BBox.
  - Or select your own building polygon layer and height field.
- **Road layer (overlay):**
  - **Load OSM roads** downloads tiled OSM roads for the BBox;
  - **OSM PBF roads** offers:
    - **Download Singapore PBF extract (~38 MB) & load roads**;
    - **Load local .osm.pbf file…**.
  - Or select your own line layer.

The BBox fields are prefilled to Singapore island:
`103.60, 1.15, 104.05, 1.48`.

## 2. Define demand

The default **Random ODs** tab can generate seven OD pairs and 24-hour demand
curves:

1. set **Number of OD pairs** (default 7) and **Daily demand / OD** (default 50);
2. choose an hourly **Profile** and (optional) **Seed**;
3. to sample O/D near the road network, check **Sample O/D near road network**
   and set **Max offset from road (m)** (default 30 m);
4. click **Generate random OD demand**;
5. optionally click **Verify demand**.

See [Demand](demand.md) for CSV/Excel and map-selection modes.

## 3. Set the target CRS and grid parameters

- Set **Target CRS** to a local projected CRS in metres, e.g.
  `EPSG:3414` for Singapore or `EPSG:32651` for Shanghai.
- Adjust `deltax`, `deltay`, `deltaz`, `deltat`, `T`, `Z1` and the Drew FD
  parameters if needed.
- Click **Verify demand** to check coordinate ranges, flow/hour validity, and
  that all OD endpoints lie inside the verification box.

## 4. Preview the grid

Click **Show 3D grid** and choose a sub-option:

- **Grid only (fast)**
- **Grid + roads**
- **Grid + buildings**
- **Grid + roads + buildings**

The preview is interactive: drag to rotate, wheel to zoom, right-drag to pan,
double-click to reset. Use **Show buildings** / **Show roads** checkboxes to
toggle loaded context.

## 5. Run the solver

Click **Run**. The solver runs in a background thread with a progress bar and
stage messages. You can:

- click **Cancel solver** to stop at the next stage/slot boundary;
- close the dialog, which cancels the solve cleanly;
- keep working in QGIS while it runs.

After completion, the plugin adds:

- **UAM density (…)** — transparent-background density raster;
- **UAM trajectories** — bright orange trajectory lines.

## 6. Inspect trajectories and 3-D results

- **Track aircraft** opens the individual grid-sequence tracker.
- **Plot 3D solution** opens a 3-D plot of all tracked vehicles with optional
  road/building context.
- **Airspace network** builds a NetworkX 3-D graph from trajectories and shows
  bottleneck analysis.
- **Save results** exports the full result bundle.

## 7. Save results

Click **Save results** and choose a folder (default: OS Documents folder under
`UAM4dTrafficFlow_results`). The exported files are described in
[Visualization](visualization.md).
