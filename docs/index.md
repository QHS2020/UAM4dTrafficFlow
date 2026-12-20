# UAM4dTrafficFlow

**UAM4dTrafficFlow** is a QGIS plugin and Python solver for multiclass 4-D
continuum traffic-flow modelling of Urban Air Mobility (UAM) with obstacle
awareness. It models eVTOL traffic as a density field over a space-time grid,
routes traffic with an Eikonal-based method, respects 3-D buildings as
impassable cells, and traces trajectories through grid-cell sequences.

```{toctree}
:maxdepth: 2
:caption: User Guide

installation
quickstart
demand
data_sources
assets
visualization
network
```

```{toctree}
:maxdepth: 2
:caption: Reference

developer_guide
faq
license
```

## Key features

- Obstacle-aware 3-D space-time grid (`SpaceTimeUrbanGrid`) with 3-D buildings
  and optional road context.
- Multiclass continuum solver (`MultiClassContinuumModel3DSolverGivenIrregularGrid`)
  with per-OD Eikonal routing and 4-D density histories.
- QGIS plugin workflow:
  - load OSM buildings, custom building layers or optional 3D-GloBFP buildings;
  - load OSM roads via tiled Overpass, OSM PBF, or local vector layers;
  - demand input from CSV/Excel, map clicks, or random OD generation
    (with optional near-road sampling);
  - demand validation, 3-D grid preview, background solving with progress and
    cancellation;
  - individual aircraft grid-sequence tracking, 3-D trajectory plots, and
    NetworkX airspace-network bottleneck analysis;
  - result export as NPZ, CSV, GeoJSON/GeoPackage, GeoTIFF and GraphML.
- Cross-platform download caching and proxy auto-detection.

## Example city assets

Ready-to-use example datasets for **Shanghai** and **Singapore** are provided
in a separate public repository:

**https://github.com/QHS2020/assets_uam4dtrafficflow**

Each city folder contains 3-D building footprints with a usable `height_m`
field, road network lines, and a randomly generated 7-OD-pair demand
spreadsheet (24-hour `urban_typical` profile, near-road sampling). The
datasets are ready to load in the plugin's building, road and CSV/Excel demand
inputs. See [Example City Assets](assets.md) for the file layout, schemas,
city bounding boxes, target CRS values, and step-by-step usage.

## Requirements at a glance

- QGIS **3.34–3.99** (plugin tested with QGIS 3.34)
- Bundled solver: `uam4d_traffic_flow` (included in the release ZIP)
- External Python libraries in QGIS Python: `numpy`, `pandas`, `scipy`,
  `geopandas`, `shapely`, `pyproj`, `tqdm`, `networkx`, `matplotlib`;
  `openpyxl` is optional for Excel demand files.

See [Installation](installation.md) for details.

## Citation and data attribution

If you use this software in academic work, please cite the associated paper:

> **Multiclass 4D Continuum model and solver for Urban Air Mobility Traffic Flow
> with obstacle awareness**, submitted to the 2027 IEEE Intelligent Vehicles
> Symposium (IV).

Downloaded data attribution:

- OpenStreetMap data © OpenStreetMap contributors, ODbL.
- 3D-GloBFP data: Che et al. (2025), CC BY 4.0.

## License

The plugin and solver are distributed under **GPL-3.0-or-later**. See
[License](license.md).
