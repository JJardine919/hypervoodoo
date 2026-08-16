# HyperVoodoo: Reference-Free Spectral Integrity QC

![Build Status](https://img.shields.io/badge/status-MVP-blue)
![License](https://img.shields.io/badge/license-AGPL--3.0-green)

**Reference-free topological quality control for hyperspectral imaging sensors.**

Extend the proven Tanager-1 QC harness to arbitrary spectrometers (AVIRIS, Sentinel-2, Landsat, airborne, lab). No training data, no reference spectra, no per-instrument tuning.

## Quick Start

```bash
pip install -e .

hypervoodoo --scene scene.tif \
            --config configs/aviris.yaml \
            --out results/ \
            --max-tiles 4000 \
            --threshold-percentile 99
```

Outputs:
- `integrity_map.npy` — spectral integrity scores per tile
- `flagged_tiles.json` — locations and chaos scores of anomalous tiles
- `qc_report.json` — scene summary, control verdicts, thresholds

## What It Does

1. **Tile extraction**: Extract 8×8 pixel spatial blocks from hyperspectral scene
2. **Spectral encoding**: Downsample N bands → 24D normalized spectrum
3. **Voodoo collapse**: Run entropy-gated octonion algebra to detect anomalous topology
4. **Flagging**: Mark tiles above scene-relative percentile threshold

**Measured capability (from Tanager-1 + ZeMA):**
- +14.9σ separation on dense, high-rate, correctly-aligned spectral data
- Zero false positives on white/cloud (flat spectrum)
- Reference-free: no training, no labeled defects needed

## Honest Limits

- **NOT a defect classifier** — flags abnormal topology but does not identify the failure type
- **NOT a forecaster** — detects current degradation, not future trends
- **NOT for scrambled wavelengths** — bands must be wavelength-ordered
- **Population effects below ±0.5σ are too weak to classify** individual tiles

See `PRINCIPLES.md` for full pre-registered design choices and rationale.

## Design Principles

All constants and thresholds are **pre-registered before testing on real data:**

- **Band encoding**: Stratified downsample to 24 evenly-spaced bands
- **Tile size**: 8×8 pixels (240 m @ 30 m/pixel)
- **Normalization**: Unit norm (‖v‖ = 1)
- **Threshold**: 99th percentile of scene chaos scores
- **Controls**: Own-shuffle, flat-degenerate, positive, counterfactual (inline)

These choices are committed in `PRINCIPLES.md` with full justification. Any change requires versioning and a dated note.

## Installation

### Requirements

- Python ≥ 3.9
- numpy, scipy
- rasterio (optional, for .tif files)
- click, pyyaml
- Voodoo collapse engine (from `~/claude_collapse/aoi_collapse.py`)

### Setup

```bash
git clone https://github.com/YOUR_ORG/hypervoodoo
cd hypervoodoo
pip install -e .
```

The tool defaults to calling `python3 ~/.claude/collapse/voodoo_run.py --nums` for collapse. You can override with `--use-voodoo-cli` flag to use direct `aoi_collapse` module import (faster but requires module availability).

## Usage

### Command-Line Interface

```bash
hypervoodoo --scene <input> \
            --config <config.yaml> \
            --out <output_dir> \
            [options]
```

**Options:**
- `--max-tiles N` — Subsample to at most N tiles (deterministic, evenly spaced; default 4000)
- `--threshold-percentile P` — Flag tiles above P-th percentile (default 99)
- `--use-voodoo-cli` — Call voodoo_run.py (200 controls, slower) vs direct aoi_collapse (faster)

### Python API

```python
import numpy as np
from hypervoodoo.core import TileExtractor, SpectrumEncoder
from hypervoodoo.engines import VoodooCollapseWrapper

# Load scene (height, width, bands)
scene = np.load("scene.npy")

# Extract tiles
extractor = TileExtractor(scene, tile_size=8)
tiles = extractor.extract_all(max_tiles=4000)

# Encode and collapse
encoder = SpectrumEncoder(n_bands=scene.shape[2])
wrapper = VoodooCollapseWrapper(use_cli=True)

for r, c, spectrum in tiles:
    v24 = encoder.encode(spectrum)
    result = wrapper.run(v24)
    print(f"Tile ({r},{c}): chaos={result['chaos_level']:.4f}")
```

## Example Datasets

### AVIRIS L2 (Free, 224 Bands)

Download from [NEON Data Portal](https://data.neonscience.org/):
```bash
# Example: California (TEAK site)
wget https://data.neonscience.org/api/v0/data/..../NEON_L2_Reflectance.tif
```

### Sentinel-2 (Free, 11 Bands)

Download from [Copernicus Open Access Hub](https://scihub.copernicus.eu/):
```bash
# 13-band resampling to 24D applied automatically
```

## Architecture

```
hypervoodoo/
├── core.py          # TileExtractor, SpectrumEncoder, ControlHarness
├── engines.py       # VoodooCollapseWrapper, run_collapse()
├── cli.py           # Command-line interface
└── configs/
    ├── aviris.yaml  # 224 bands → 24D
    ├── sentinel2.yaml
    └── modis.yaml
```

## References

- **Tanager QC (Reference Implementation):** DOI 10.5281/zenodo.21330729
- **Voodoo Engine Library:** DOI 10.5281/zenodo.21875996 (AGPL-3.0, `aoi_collapse`, `TransponderEngine`, `QuantumProcessor`)
- **ZeMA Hydraulic Result:** +14.9σ on PS1/EPS1 100 Hz signals
- **Principles:** See `PRINCIPLES.md` (pre-registered choices committed 2026-08-15)

## Contributing

This is an academic tool released under AGPL-3.0. Contributions welcome; all derivative work must be released under AGPL-3.0.

## License

AGPL-3.0. See `LICENSE` file.

## Citation

If you use HyperVoodoo in published research, please cite:

```bibtex
@software{hypervoodoo2026,
  title={HyperVoodoo: Reference-Free Spectral Integrity QC for Hyperspectral Sensors},
  author={Voodoo Contributors},
  year={2026},
  url={https://github.com/YOUR_ORG/hypervoodoo},
  license={AGPL-3.0}
}
```

and cite the original Tanager QC paper:

```bibtex
@article{tanager_qc_2026,
  title={Reference-Free Topological QC for Planet Tanager-1 Hyperspectral Radiance},
  doi={10.5281/zenodo.21330729},
  year={2026}
}
```

## Contact

For questions, issues, or collaboration: voodoo.fit@example.com
