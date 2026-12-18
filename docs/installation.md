# Installation

## From the QGIS Plugin Repository

Once published, install UAM4dTrafficFlow from:

**Plugins → Manage and Install Plugins → All**, search for
`UAM4dTrafficFlow`, install and enable it.

If the release is marked experimental, enable **Settings → Options → General →
Show experimental plugins** first.

## From the release ZIP

1. Download `uam4d_traffic_flow_qgis-<version>.zip`.
2. In QGIS open **Plugins → Manage and Install Plugins → Install from ZIP**.
3. Select the ZIP, install it, and enable **UAM4dTrafficFlow**.
4. A toolbar icon and the **UAM4dTrafficFlow** menu appear.

The release ZIP bundles the `uam4d_traffic_flow` Python solver package, so no
separate editable install is required.

## Python dependencies

The following libraries must be available in **QGIS's Python interpreter**
(not a separate conda environment unless QGIS is launched from it):

```bash
/usr/bin/python3 -m pip install --user \
  "numpy>=1.24,<2" "pandas>=2.0" "scipy>=1.10" \
  "geopandas>=0.14" "shapely>=2.0" "pyproj>=3.6" \
  "tqdm>=4.66" "networkx>=3.0" "matplotlib>=3.7" openpyxl
```

`openpyxl` is only needed for `.xlsx` demand files; `xlrd` is needed for
legacy `.xls` files.

Verify from QGIS's Python:

```bash
/usr/bin/python3 -c "import qgis.core, numpy, pandas, geopandas, tqdm, networkx; print('OK')"
```

## Proxy configuration

Downloads from OSM/Overpass/Figshare automatically detect an HTTP(S) proxy from:

1. `UAM4D_PROXY` (or `uam4d_proxy`) environment variable;
2. QGIS setting `uam4d_traffic_flow/proxy_url`;
3. `HTTPS_PROXY` / `HTTP_PROXY` environment variables;
4. Linux GNOME `gsettings`, Windows registry Internet Settings, or macOS
   `scutil`.

If your network requires a proxy and auto-detection fails, configure it
explicitly, for example:

```bash
export UAM4D_PROXY=http://127.0.0.1:7890
qgis
```

## Developer installation

For local plugin development from a checkout:

```bash
# 1. install solver package in editable mode + Python deps
/usr/bin/python3 -m pip install --user --no-deps -e /path/to/UAM4dTrafficFlow
/usr/bin/python3 -m pip install --user networkx tqdm geopandas matplotlib openpyxl

# 2. link the plugin into QGIS's plugin directory
ln -s /path/to/UAM4dTrafficFlow/plugin \
  ~/.local/share/QGIS/QGIS3/profiles/default/python/plugins/uam4d_traffic_flow_qgis

# 3. restart/reload QGIS and enable UAM4dTrafficFlow
```

**Important:** name the plugin folder `uam4d_traffic_flow_qgis`, not
`uam4d_traffic_flow`. QGIS imports the plugin under its folder name; naming it
`uam4d_traffic_flow` shadows the solver package and causes
`ImportError: cannot import name 'SpaceTimeUrbanGrid'`.
