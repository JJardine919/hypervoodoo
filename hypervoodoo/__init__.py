"""HyperVoodoo: Reference-free spectral integrity QC for hyperspectral sensors."""

__version__ = "0.1.0"
__author__ = "Voodoo Contributors"
__license__ = "AGPL-3.0"

from hypervoodoo.core import TileExtractor, SpectrumEncoder
from hypervoodoo.engines import VoodooCollapseWrapper, run_collapse

__all__ = [
    "TileExtractor",
    "SpectrumEncoder",
    "VoodooCollapseWrapper",
    "run_collapse",
]
