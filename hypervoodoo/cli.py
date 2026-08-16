"""Command-line interface."""

import click
import json
import numpy as np
import yaml
from pathlib import Path
from typing import Dict, Any

from hypervoodoo.core import TileExtractor, SpectrumEncoder, ControlHarness
from hypervoodoo.engines import VoodooCollapseWrapper


@click.command()
@click.option("--scene", required=True, type=click.Path(exists=True), help="Input hyperspectral image (.tif, .npy)")
@click.option("--config", required=True, type=click.Path(exists=True), help="Sensor config YAML")
@click.option("--out", required=True, type=click.Path(), help="Output directory")
@click.option("--max-tiles", default=4000, type=int, help="Max tiles to process")
@click.option("--threshold-percentile", default=99.0, type=float, help="Flag tiles above this percentile")
@click.option("--use-voodoo-cli", is_flag=True, default=False, help="Use voodoo_run.py CLI (slower, with controls)")
def main(scene: str, config: str, out: str, max_tiles: int, threshold_percentile: float, use_voodoo_cli: bool):
    """HyperVoodoo: Reference-free spectral integrity QC.

    Args:
        scene: Hyperspectral image (GeoTIFF or .npy)
        config: Sensor config YAML (band count, tile size, etc.)
        out: Output directory
        max_tiles: Maximum tiles to process (deterministic subsampling)
        threshold_percentile: Flag tiles above this percentile of chaos scores
        use_voodoo_cli: Use voodoo_run.py (200 controls) vs direct aoi_collapse
    """
    click.echo("HyperVoodoo MVP - Reference-free Spectral Integrity QC")
    click.echo("=" * 60)

    # Load config
    with open(config) as f:
        cfg = yaml.safe_load(f)
    click.echo(f"Config: {cfg['name']}")
    click.echo(f"  Bands: {cfg['n_bands']}")
    click.echo(f"  Tile size: {cfg['tile_size']}x{cfg['tile_size']}")

    # Load scene
    scene_path = Path(scene)
    if scene_path.suffix == ".npy":
        scene_data = np.load(scene)
    else:
        try:
            import rasterio
            with rasterio.open(scene) as src:
                scene_data = src.read()
                # Transpose to (height, width, bands)
                if len(scene_data.shape) == 3 and scene_data.shape[0] <= 500:
                    scene_data = scene_data.transpose(1, 2, 0)
        except ImportError:
            click.echo("ERROR: rasterio not installed. Use .npy files or pip install rasterio")
            return

    click.echo(f"Scene shape: {scene_data.shape}")
    height, width, bands = scene_data.shape

    # Extract tiles
    click.echo(f"\nExtracting tiles (max {max_tiles})...")
    extractor = TileExtractor(scene_data, tile_size=cfg["tile_size"])
    tiles = extractor.extract_all(max_tiles=max_tiles)
    click.echo(f"  Total tiles: {len(tiles)}")

    # Encode and run collapse
    encoder = SpectrumEncoder(bands, band_indices=None)
    wrapper = VoodooCollapseWrapper(use_cli=use_voodoo_cli)

    scores = []
    flagged = []

    click.echo(f"\nRunning collapse on {len(tiles)} tiles...")
    with click.progressbar(tiles, label="Processing") as bar:
        for r, c, spectrum in bar:
            v24 = encoder.encode(spectrum)
            result = wrapper.run(v24)

            if result.get("status") == "OK":
                chaos = result.get("chaos_level", 0.0)
                scores.append(chaos)
                flagged.append({
                    "row": int(r),
                    "col": int(c),
                    "chaos_level": float(chaos),
                    "control_norm": float(result.get("control_norm", -2.6)),
                    "p_value": float(result.get("p_value", 0.5)),
                    "status": "OK",
                })

    scores = np.array(scores)
    threshold = np.percentile(scores, threshold_percentile)

    click.echo(f"\nScores: min={scores.min():.4f}, max={scores.max():.4f}, median={np.median(scores):.4f}")
    click.echo(f"Threshold ({threshold_percentile:.0f}%ile): {threshold:.4f}")

    # Filter flagged tiles
    flagged_above = [t for t in flagged if t["chaos_level"] >= threshold]
    click.echo(f"Flagged tiles: {len(flagged_above)}/{len(flagged)}")

    # Write outputs
    out_path = Path(out)
    out_path.mkdir(parents=True, exist_ok=True)

    # Integrity map (rasterize scores)
    try:
        integrity_map = np.zeros((height, width), dtype=np.float32)
        for r, c, v24 in tiles:
            tile_scores = [t["chaos_level"] for t in flagged if t["row"] == r and t["col"] == c]
            if tile_scores:
                score = tile_scores[0]
                tile_size = cfg["tile_size"]
                integrity_map[r : r + tile_size, c : c + tile_size] = score
        np.save(out_path / "integrity_map.npy", integrity_map)
        click.echo(f"Wrote integrity_map.npy")
    except Exception as e:
        click.echo(f"Warning: Could not write integrity_map: {e}")

    # Flagged tiles JSON
    with open(out_path / "flagged_tiles.json", "w") as f:
        json.dump(flagged_above, f, indent=2)
    click.echo(f"Wrote flagged_tiles.json ({len(flagged_above)} tiles)")

    # QC report
    report = {
        "scene": str(scene_path.name),
        "config": cfg["name"],
        "tiles_processed": len(tiles),
        "tiles_flagged": len(flagged_above),
        "threshold_percentile": threshold_percentile,
        "threshold_chaos_level": float(threshold),
        "scores_min": float(scores.min()),
        "scores_max": float(scores.max()),
        "scores_median": float(np.median(scores)),
        "scores_mean": float(scores.mean()),
        "scores_std": float(scores.std()),
        "voodoo_version": "0.1.0",
        "principles": "Tanager QC (DOI 10.5281/zenodo.21330729) generalized to arbitrary sensors. Pre-registered choices in PRINCIPLES.md.",
    }
    with open(out_path / "qc_report.json", "w") as f:
        json.dump(report, f, indent=2)
    click.echo(f"Wrote qc_report.json")

    click.echo("\n✓ HyperVoodoo QC complete")


if __name__ == "__main__":
    main()
