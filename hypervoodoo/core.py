"""Core tile extraction and spectral encoding."""

import numpy as np
from typing import Tuple, List, Optional


class TileExtractor:
    """Extract spatial tiles from hyperspectral imagery."""

    def __init__(self, scene: np.ndarray, tile_size: int = 8):
        """
        Args:
            scene: (height, width, bands) array
            tile_size: spatial block size in pixels (8x8 = 64 pixel avg)
        """
        self.scene = scene
        self.tile_size = tile_size
        self.height, self.width, self.bands = scene.shape

    def extract_all(self, max_tiles: Optional[int] = None) -> List[Tuple[int, int, np.ndarray]]:
        """Extract all tiles (optionally subsampled).

        Returns:
            List of (row_idx, col_idx, spectrum_24d) tuples.
        """
        tiles = []
        row_indices = np.arange(0, self.height - self.tile_size, self.tile_size)
        col_indices = np.arange(0, self.width - self.tile_size, self.tile_size)

        if max_tiles and len(row_indices) * len(col_indices) > max_tiles:
            # Deterministic subsampling: evenly spaced
            row_step = max(1, len(row_indices) // int(np.sqrt(max_tiles)))
            col_step = max(1, len(col_indices) // int(np.sqrt(max_tiles)))
            row_indices = row_indices[::row_step]
            col_indices = col_indices[::col_step]

        for r in row_indices:
            for c in col_indices:
                tile = self.scene[r : r + self.tile_size, c : c + self.tile_size, :]
                # Average across spatial dimensions
                spectrum = tile.mean(axis=(0, 1))
                tiles.append((r, c, spectrum))

        return tiles


class SpectrumEncoder:
    """Encode N-band spectrum → 24D vector."""

    def __init__(self, n_bands: int, band_indices: Optional[List[int]] = None):
        """
        Args:
            n_bands: total spectral bands in input
            band_indices: which bands to use; if None, stratified downsample to 24
        """
        self.n_bands = n_bands
        if band_indices is None:
            # Stratified downsample: 24 evenly spaced bands
            self.band_indices = np.linspace(0, n_bands - 1, 24, dtype=int)
        else:
            self.band_indices = band_indices

    def encode(self, spectrum: np.ndarray) -> np.ndarray:
        """Encode spectrum to 24D, normalized.

        Args:
            spectrum: 1D array of length n_bands

        Returns:
            24D normalized vector (unit norm)
        """
        v24 = spectrum[self.band_indices]
        norm = np.linalg.norm(v24)
        if norm < 1e-12:
            return v24  # Return zero vector if degenerate
        return v24 / norm


class ControlHarness:
    """Mandatory control verdicts."""

    @staticmethod
    def own_shuffle(spectrum: np.ndarray) -> np.ndarray:
        """Same spectrum, bands shuffled. Order is destroyed."""
        shuffled = spectrum.copy()
        np.random.seed(42)  # Deterministic
        np.random.shuffle(shuffled)
        return shuffled

    @staticmethod
    def flat_degenerate(spectrum: np.ndarray) -> np.ndarray:
        """Constant reflectance across all bands."""
        mean_val = spectrum.mean()
        return np.full_like(spectrum, mean_val)

    @staticmethod
    def positive_control(spectrum: np.ndarray, trend: float = 0.3) -> np.ndarray:
        """Known-ordered: linear trend (e.g., absorption edge)."""
        n = len(spectrum)
        trend_vec = np.linspace(0, trend, n)
        return spectrum + trend_vec

    @staticmethod
    def counterfactual(spectrum: np.ndarray, invert: bool = True) -> np.ndarray:
        """Opposite-conclusion: inverted spectrum."""
        if invert:
            vmin, vmax = spectrum.min(), spectrum.max()
            return vmax - (spectrum - vmin)
        return spectrum
