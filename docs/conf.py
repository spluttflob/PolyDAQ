"""Minimal Sphinx configuration for local and GitHub Pages builds."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
project = "PolyDAQ"
extensions = ["myst_parser", "sphinx.ext.autodoc", "sphinx.ext.napoleon"]
exclude_patterns = ["_build"]
html_theme = "alabaster"
