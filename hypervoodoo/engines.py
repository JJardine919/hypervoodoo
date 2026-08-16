"""Voodoo collapse engine integration."""

import subprocess
import json
import numpy as np
from typing import Dict, Any, Tuple


class VoodooCollapseWrapper:
    """Wrap voodoo_run.py or direct aoi_collapse."""

    def __init__(self, use_cli: bool = True):
        """
        Args:
            use_cli: True = voodoo_run.py (200 controls), False = direct aoi_collapse
        """
        self.use_cli = use_cli

    def run(self, vector: np.ndarray) -> Dict[str, Any]:
        """Run collapse on normalized 24D vector.

        Args:
            vector: normalized (‖v‖=1) 24-element array

        Returns:
            dict with keys: chaos_level, intent_magnitude, control_norm, p_value, sigma
        """
        if self.use_cli:
            return self._run_cli(vector)
        else:
            return self._run_direct(vector)

    def _run_cli(self, vector: np.ndarray) -> Dict[str, Any]:
        """Call voodoo_run.py --nums."""
        norm = np.linalg.norm(vector)
        if norm < 1e-12:
            return self._degenerate_result()

        nums_str = " ".join(f"{v:.8f}" for v in vector)
        cmd = f'python3 ~/.claude/collapse/voodoo_run.py --nums "{nums_str}"'

        try:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
            output = result.stdout + result.stderr

            # Parse output for chaos_level, intent_magnitude, control_norm
            chaos_level = self._parse_key(output, "chaos_level", default=0.0)
            intent_mag = self._parse_key(output, "intent_magnitude", default=0.0)
            control_norm = self._parse_key(output, "control_norm", default=-2.6)
            p_value = self._parse_key(output, "p_value", default=0.5)

            return {
                "chaos_level": chaos_level,
                "intent_magnitude": intent_mag,
                "control_norm": control_norm,
                "p_value": p_value,
                "sigma": (chaos_level - 0.0) / 0.5,  # Rough estimate
                "status": "OK",
            }
        except subprocess.TimeoutExpired:
            return {"status": "TIMEOUT", "chaos_level": None}
        except Exception as e:
            return {"status": "ERROR", "error": str(e), "chaos_level": None}

    def _run_direct(self, vector: np.ndarray) -> Dict[str, Any]:
        """Call aoi_collapse directly (requires module import)."""
        try:
            import sys
            sys.path.insert(0, "/home/voodoo/claude_collapse")
            from aoi_collapse import aoi_collapse

            result = aoi_collapse(vector)
            return {
                "chaos_level": result.get("chaos_level", 0.0),
                "intent_magnitude": result.get("intent_magnitude", 0.0),
                "control_norm": result.get("control_norm", -2.6),
                "p_value": 0.5,  # Not computed in direct mode
                "status": "OK",
            }
        except Exception as e:
            return {"status": "ERROR", "error": str(e), "chaos_level": None}

    @staticmethod
    def _parse_key(text: str, key: str, default: float = 0.0) -> float:
        """Extract key=value from text."""
        for line in text.split("\n"):
            if key in line:
                try:
                    parts = line.split("=")
                    if len(parts) >= 2:
                        return float(parts[-1].strip())
                except ValueError:
                    pass
        return default

    @staticmethod
    def _degenerate_result() -> Dict[str, Any]:
        """Return floor result for zero/degenerate vectors."""
        return {
            "chaos_level": 0.0,
            "intent_magnitude": -1.5,
            "control_norm": -2.6,  # Flat floor
            "p_value": 1.0,
            "sigma": 0.0,
            "status": "DEGENERATE",
        }


def run_collapse(vector: np.ndarray, use_cli: bool = True) -> Dict[str, Any]:
    """Convenience function: run collapse on a single vector.

    Args:
        vector: normalized 24D array
        use_cli: use voodoo_run.py (True) or direct import (False)

    Returns:
        Collapse result dict
    """
    wrapper = VoodooCollapseWrapper(use_cli=use_cli)
    return wrapper.run(vector)
