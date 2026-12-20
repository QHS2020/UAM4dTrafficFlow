# Data Sources and Downloads

## OpenStreetMap buildings and roads

- **Download OSM buildings** and **Load OSM roads** use the Overpass API.
- Requests are split into bounded tiles (~100 km² each, max 64; Singapore island
  ≈24 tiles) to avoid huge single queries.
- Tiles are fetched with 2 parallel workers, a 0.5 s politeness pause, gzip
  compression and endpoint fallback/retry.
- Each tile is cached as GeoJSON; a partial failure keeps completed tiles, and
  clicking again resumes missing tiles.
- Downloads run in a background `QThread` with a progress bar and
  **Cancel download**; closing the dialog cancels the active download.
- Overpass endpoints: `overpass.openstreetmap.fr`, `overpass-api.de`,
  `overpass.kumi.systems`.

## OSM PBF roads

The **OSM PBF roads** menu button offers:

1. **Download Singapore PBF extract (~38 MB) & load roads**
   - downloads `singapore-latest.osm.pbf` from `download.openstreetmap.fr`
     with BBBike as mirror;
   - 4-way parallel HTTP Range download with per-part resume;
   - validates OSM PBF header and size;
   - parses roads locally via GDAL OSM driver/`pyogrio`;
   - caches parsed roads as GeoPackage.
2. **Load local .osm.pbf file…**
   - loads a local PBF and extracts highway lines matching the road classes.

Using a PBF extract is recommended for city-scale or repeated runs; it avoids
Overpass rate limits and is much faster.

## Optional 3D buildings: 3D-GloBFP

The **Optional 3D buildings (GloBFP)** button downloads open-source 3D-GloBFP
building footprints and heights from Figshare (Che et al., 2025; **CC BY 4.0**):

- fetches/caches the 3D-GloBFP tile index (about 2,554 tiles);
- finds tiles intersecting the current BBox;
- downloads large tiles with parallel HTTP Range parts, resume and fresh
  redirects (retries 403/incomplete responses);
- filters features spatially to the BBox, normalizes `Height` to `height_m`;
- loads **3D-GloBFP buildings (bbox)** and selects `height_m`;
- caches downloaded tiles and filtered GeoJSON.

For the default Singapore BBox, the covering tile is
`2058_102.5_0.0_105.0_2.5_ID_MY_SN.zip` (~143 MB, shared with Indonesia/Malaysia),
so the first download may take time; later runs use the cache.

## Caching locations

| Data | Location |
|---|---|
| OSM Overpass extracts | `<QStandardPaths.CacheLocation>/UAM4dTrafficFlow/osm` |
| OSM PBF + parsed road cache | `<QStandardPaths.CacheLocation>/UAM4dTrafficFlow/osm_pbf` |
| 3D-GloBFP tiles + filtered cache | `<QStandardPaths.CacheLocation>/UAM4dTrafficFlow/3d_buildings` |

Typical Linux paths are under `~/.cache/`; macOS under `~/Library/Caches/`;
Windows under `%LOCALAPPDATA%`.

## Ready-to-use example city assets

Prepared Shanghai and Singapore datasets (3-D buildings, roads, random OD
spreadsheets) are available at
[github.com/QHS2020/assets_uam4dtrafficflow](https://github.com/QHS2020/assets_uam4dtrafficflow).
See [Example City Assets](assets.md) for file schemas and plugin usage.

## Licensing and attribution

- OpenStreetMap data © OpenStreetMap contributors, **ODbL**.
- 3D-GloBFP: **CC BY 4.0** (Che et al., 2025).
- Always preserve attributions when redistributing derived layers.
