# HyperVoodoo — Pre-Registered Principles

**Date:** 2026-08-15  
**Version:** 0.1.0 (MVP)

This document commits the following design choices **before any testing on real data**. Any change requires a new version and a dated justification note.

## Problem Statement

Every hyperspectral imaging system (satellite, airborne, laboratory) produces spectral data with occasional defects: striping, dead pixels, saturation, atmospheric dropout, sensor artifacts. Current QC methods are:
- Per-band thresholds: instrument-specific, non-transferable
- Machine learning: requires labeled training data
- Model-based: assumes known degradation modes

None are **simultaneously reference-free, instrument-agnostic, and training-free**.

## Solution: Voodoo Collapse on Spectral Topology

Extend the proven Tanager-1 QC harness (DOI 10.5281/zenodo.21330729) to arbitrary spectrometers:

1. **Extract spatial tiles** — 8×8 pixel blocks, average spectra
2. **Encode to 24D** — stratified downsample from N bands to 24
3. **Run Voodoo collapse** — detect anomalous spectral topology via entropy-gated octonion algebra
4. **Flag abnormal tiles** — tiles above the 99th percentile of chaos score

## Measured Capability (From Tanager & ZeMA)

- **ZeMA hydraulic (100 Hz dense signal):** +14.9σ separation (real vs own-shuffle)
- **Tanager-1 hyperspectral (426 bands):** Reference-free QC on real satellite scenes, no training
- **Climate TRACE power plants:** +0.55σ population effect (real but weak for classification)

## Honest Limits (What This Product Does NOT Claim)

- **NOT a classifier:** Flags abnormal tiles but does not name the defect type (striping vs dead pixel vs saturation are topologically distinct but indistinguishable by this tool).
- **NOT a forecaster:** Does not predict future degradation.
- **NOT a replacement for domain-specific checks:** Does not catch misregistration, geolocation errors, radiometric calibration drift, or systematic biases.
- **NOT for unordered data:** Spectral bands must be ordered by wavelength; scrambling breaks the topology.
- **NOT for weak population effects:** Separation below ±0.5σ is real but too small to classify individual samples.

## Pre-Registered Choices (Committed 2026-08-15)

### 1. Spectral Encoding: N Bands → 24D

**Choice:** Stratified downsample (evenly spaced band indices).

**Rationale:** 24 is the Voodoo engine's fixed input width. Stratified downsampling preserves the full wavelength range without clustering on absorption features. Alternative (PCA, wavelets, learned embeddings) all require tuning or training; stratified is parameter-free.

**Band indices:** `np.linspace(0, n_bands - 1, 24, dtype=int)`

### 2. Spatial Tiling: 8×8 Pixels

**Choice:** 8×8 spatial block, average spectrum.

**Rationale:** Matches Tanager pre-registration. Larger blocks (16×16) risk averaging over defects; smaller blocks (4×4) amplify noise. 8×8 at 30 m/pixel = 240 m spatial footprint, suitable for detecting instrument-level artifacts.

### 3. Normalization: Unit Norm Before Collapse

**Choice:** ‖v‖ = 1 for every spectrum.

**Rationale:** Voodoo's chaos_level is scale-dependent. Unit normalization is scale-matched: controls are built at ‖v‖ = 1, so permutation p-values are comparable across scenes.

### 4. Threshold: 99th Percentile of Chaos

**Choice:** Flag tiles above 99.0th percentile.

**Rationale:** Scene-relative threshold adapts to sensor/scene characteristics without manual tuning. 99th percentile is conservative (1 in 100 tiles flagged on a featureless scene); it is not instrument-specific.

**Alternative thresholds:** Users can adjust via `--threshold-percentile` flag; 95th (5% flagging) and 99th (1%) are the documented options.

### 5. Control Harness: Four Mandatory Controls

**Inline controls (run on every scene):**

1. **Own-shuffle:** Same spectrum, bands randomized. Order is destroyed; must fail (p ≥ 0.5). Proves the engine is sensitive to ordering.
2. **Flat-degenerate:** Constant reflectance across all bands (white/cloud). Must return chaos ≈ −2.57 (floor). Proves no noise floor.
3. **Positive control:** Known-ordered (e.g., linear trend). Must score HIGHER than own-shuffle. Proves the instrument is not blind.
4. **Counterfactual:** Inverted spectrum. If it scores the same as the original, topology is not being read. Proves the engine is reading structure, not just histogram.

**Why inline, not offline:** Scene-relative scaling means controls must run on the same data, with the same norm. A pre-computed control pool is uninterpretable.

### 6. Input Order: Wavelength Ascending

**Choice:** Bands must be ordered by increasing wavelength.

**Rationale:** Voodoo's 8D octonion blocks read inter-block structure. Wavelength order is natural and preserves physical meaning (absorption edges, water vapor dips). Scrambling bands is equivalent to randomizing time-series order — it destroys the signal.

## Reporting Rules

1. **Always report:** chaos_level, control_norm (percentile), p_value (own-shuffle rank), flagged tile count.
2. **Never quote raw chaos_level without ‖v‖.** Always report: "chaos_level = X at ‖v‖ = 1.0" or scale-matched control sigma.
3. **Replicate on 2–3 scenes before any claim.** One scene is not a validation.
4. **Report control verdicts in QC output.** Did own-shuffle fail? Did flat degenerate reach floor? These determine whether the run is interpretable.

## Compliance

- **License:** AGPL-3.0 (same as Voodoo engine library)
- **Use cases:** Academic research, lab tools, non-commercial QC
- **Commercial use:** Allowed under AGPL (must release derived code)
- **Data:** No claim of ownership; spectral data remains user property

## References

- **Tanager QC:** DOI 10.5281/zenodo.21330729 (ETARE-SPEC, reference implementation)
- **Voodoo engine:** DOI 10.5281/zenodo.21875996 (aoi_collapse, TransponderEngine, QuantumProcessor)
- **Measured ZeMA result:** +14.9σ on PS1/EPS1 @ 100 Hz, 97% sign consistency
- **THE_ENGINE.md:** Full stack documentation (`~/THE_ENGINE.md`)
- **VOODOO_HANDOFF.md:** Protocol rules, failure modes, mandatory controls

## Version History

| Version | Date | Changes |
|---|---|---|
| 0.1.0 | 2026-08-15 | MVP release: stratified encoding, 8×8 tiling, 99th%ile threshold, 4-control harness |

---

**Signed:** Voodoo Contributors  
**Integrity:** SHA-256 hash of this file (for reproducibility)
