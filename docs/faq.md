# FAQ and Troubleshooting

## The plugin does not appear in QGIS

- Ensure the folder name under QGIS's plugin directory is
  `uam4d_traffic_flow_qgis`, not `uam4d_traffic_flow`.
- Restart QGIS and check **Plugins → Manage and Install Plugins → Installed**.
- If the release is experimental, enable experimental plugins in QGIS options.

## `ImportError: cannot import name 'SpaceTimeUrbanGrid'`

The plugin was imported under the same package name as the solver
(`uam4d_traffic_flow`). Rename the plugin symlink/folder to
`uam4d_traffic_flow_qgis` so it does not shadow the solver package.

## Missing Python packages

Install the required libraries into **QGIS's Python**, for example:

```bash
/usr/bin/python3 -m pip install --user numpy pandas scipy geopandas \
  shapely pyproj tqdm networkx matplotlib openpyxl
```

The plugin's metadata `about` field also lists the external dependencies.

## Download fails with HTTP 403 (Figshare / 3D-GloBFP)

Figshare blocks direct connections in some networks. Configure a proxy or ensure
the OS proxy is set; the plugin auto-detects `UAM4D_PROXY`, environment proxies,
GNOME system proxy, Windows Internet Settings, or macOS system proxy. Example:

```bash
export UAM4D_PROXY=http://127.0.0.1:7890
qgis
```

OSM/PBF downloads use the same proxy detection.

## Solver seems stuck at step 0

Very thin vertical cells can produce extremely small CFL time steps. The plugin
now builds the grid with `build_ceil2z` and reports `n_sub` in the progress
message; if `n_sub > 5000` it fails fast and asks you to increase `deltaz` or
horizontal spacing.

## OSM/Overpass download is slow or interrupted

- Downloads are already split into ~100 km² tiles with retries and resume from
  cache.
- For Singapore-scale data, prefer **OSM PBF roads → Download Singapore PBF
  extract** or **Load local .osm.pbf**; this avoids Overpass limits.
- Reduce the BBox or choose fewer road classes if needed.

## Demand generation says no road layer selected

When **Sample O/D near road network** is checked, select a Road layer first
(Load OSM roads / OSM PBF roads / own line layer) or uncheck the option for
uniform sampling inside the BBox.

## Excel demand files fail

Install `openpyxl` (for `.xlsx`) or `xlrd` (for `.xls`) in QGIS's Python.

## Building heights are missing

OSM buildings often lack height tags. Use **Optional 3D buildings (GloBFP)** for
open 3D-GloBFP footprints/heights or provide a building layer with a numeric
height field. Buildings with unresolved heights are not used as obstacles.

## Dialog is too large for my screen

The dialog now fits within the available screen area and scrolls its form
content; the action buttons stay fixed at the bottom. Resize the window or use
a larger display if needed.

## Proxy or network behavior changes

Proxy auto-detection runs once per QGIS process. Restart QGIS after changing
`UAM4D_PROXY`, QGIS proxy settings, or OS proxy settings.
