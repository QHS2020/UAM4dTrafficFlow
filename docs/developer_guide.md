# Developer Guide

## Package layout

```text
plugin/                       QGIS plugin package
  __init__.py                 classFactory; adds plugin dir to sys.path
  metadata.txt                QGIS plugin metadata
  dialog.py                   main dialog and background workers
  macro_worker.py             pipeline orchestration, progress/cancellation
  demand_generator.py         random OD + hourly curves
  demand_io.py                CSV/Excel loading, canonicalization, verification
  road_sampling.py            extract road lines for near-road sampling
  osm_download.py             tiled Overpass roads/buildings + cache
  osm_pbf.py                  OSM PBF download + local road parsing/cache
  building3d_download.py      3D-GloBFP Figshare download + filtering
  grid_preview.py             interactive 3-D grid preview + context rendering
  solution_plot.py            post-solve 3-D trajectory plot dialog
  trajectory_tracker.py       individual aircraft sequence tracker
  airspace_network.py         NetworkX network construction/bottleneck
  results_export.py           result bundle export + OS default folder
  visualize.py                density raster + trajectories map layers
  net.py                      proxy detection + HTTPS URL validation
src/uam4d_traffic_flow/       solver package
  grid.py                     SpaceTimeUrbanGrid, StructuredGrid3D
  continuum.py                Eikonal solver, continuum solver, tracing
  demand_od.py                OD demand tables, peak-hour extraction
  inverse_edie.py             DrewFD, generate_24h_flow (+ optional neural code)
  geo_utils.py                GIS/building heights/trajectory plotting helpers
```

## Solver result tuple

`macro_worker.run_macro(...)` returns:

```python
(grid, res, trajs, center_lines)
```

- `grid`: `SpaceTimeUrbanGrid` with `xs`, `ys`, `z_planes`, `valid`, grid shape,
  `cell_bounds(i, j, k)`, `crs`.
- `res`: solver output dictionary, including:
  - `rho_total` shape `(Nt+1, Nx, Ny, Nz)`;
  - `rho_final`, `vehicles_by_class` `(Nt+1, P)`;
  - `injected`, `blocked`, `arrivals`, `clipped` (length P);
  - `origin_cells`, `dest_cells`, `deltat`, `rho_max`.
- `trajs`: one dict per aircraft trajectory:
  - `p` (OD class), `t0`, `od` endpoints;
  - `cells` `(N, 4)` columns `[slot, i, j, k]`;
  - `faces` events; `times` `(N, 2)` enter/exit seconds.
- `center_lines`: list of `(N, 3)` arrays `[x, y, z]` in grid CRS (metres).

## Threading and processing

- The solve and all downloads run in background `QThread` workers, with
  progress signals delivered to the dialog.
- Long-running tasks are cancellable via `threading.Event`:
  - solver uses `SolveCancelled` checked at stages/slot boundaries;
  - downloads use `DownloadCancelled` checked between tiles/chunks.
- Closing the dialog cancels active background tasks.
- Building features are converted to a GeoDataFrame on the main thread before
  starting the solver worker, avoiding QGIS layer access from background
  threads.

## Important solver details

- `grid.build_ceil2z(v_max=fd(0), dt_safety=0.98)` snaps arbitrary building roof
  heights to `deltaz` levels, avoiding thin vertical cells and excessive CFL
  substeps. The plugin fails fast if `solver.n_sub > 5000`.
- Heights are treated as metres; geometry coordinates are transformed into the
  target CRS (default `EPSG:3414`). Users outside Singapore should choose an
  appropriate projected CRS.
- OD coordinates are matched to buildings in EPSG:4326, then projected to the
  target CRS by `combine_height_into_flows_od`.
- The plugin extracts the peak hour from a demand curve for the 1-hour solve.

## Development and testing

```bash
python3 -m py_compile plugin/*.py src/uam4d_traffic_flow/*.py
```

Development install:

```bash
/usr/bin/python3 -m pip install --user --no-deps -e .
ln -s "$(pwd)/plugin" \
  ~/.local/share/QGIS/QGIS3/profiles/default/python/plugins/uam4d_traffic_flow_qgis
```

The release ZIP bundles `uam4d_traffic_flow` inside the plugin directory; the
plugin `__init__.py` inserts its own directory into `sys.path` so that the
bundled solver is imported.

## Security notes

- Pickle path loading in the bundled solver is intentionally disabled; pass
  trajectory dictionaries directly.
- Network access uses `net.open_url()` with HTTPS-only URL validation and proxy
  support.
- Intentional best-effort exception fallbacks are annotated with Bandit
  `# nosec` codes; see `plugin/net.py` for proxy/URL handling.
