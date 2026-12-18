"""Sphinx configuration for UAM4dTrafficFlow documentation."""
from __future__ import annotations

import os
import sys

project = "UAM4dTrafficFlow"
author = "HongSheng QI"
copyright = "2026, HongSheng QI"
release = "1.0.2"
version = "1.0.2"

sys.path.insert(0, os.path.abspath("../src"))

extensions = [
    "myst_parser",
]

source_suffix = {
    ".md": "markdown",
    ".rst": "restructuredtext",
}

master_doc = "index"
exclude_patterns = ["_build"]
myst_heading_anchors = 3
myst_enable_extensions = [
    "colon_fence",
    "deflist",
    "fieldlist",
    "substitution",
    "tasklist",
]

html_theme = "sphinx_rtd_theme"
html_static_path = ["_static"]
html_logo = "_static/icon.png"
html_favicon = "_static/icon.png"
html_title = "UAM4dTrafficFlow Documentation"
html_theme_options = {
    "navigation_depth": 3,
    "collapse_navigation": False,
    "sticky_navigation": True,
    "includehidden": True,
    "titles_only": False,
}
html_context = {
    "display_github": True,
    "github_user": "QHS2020",
    "github_repo": "UAM4dTrafficFlow",
    "github_version": "main",
    "conf_py_path": "/docs/",
}
