"""Exploratory scenario calculations for RAUVIA acquisition-channel analysis.

These functions implement the documented NOX, CIV and ECI equations. They do
not turn the outputs into calibrated probabilities.
"""
from __future__ import annotations

import math


def _unit(value: float, name: str) -> float:
    value = float(value)
    if not 0 <= value <= 1:
        raise ValueError(f"{name} must be within [0, 1]")
    return value


def nox(factors: list) -> float:
    """NOX = five ordinal opacity factors (0–2) divided by 10."""
    if len(factors) != 5:
        raise ValueError("NOX requires exactly five factors")
    values = [float(value) for value in factors]
    if any(value < 0 or value > 2 for value in values):
        raise ValueError("Each NOX factor must be within [0, 2]")
    return sum(values) / 10


def civ_base(factors: list) -> float:
    """CIV = .25D + .20P + .15A + .15B + .15F + .10L."""
    if len(factors) != 6:
        raise ValueError("CIV requires exactly six factors")
    values = [_unit(value, "CIV factor") for value in factors]
    return sum(weight * value for weight, value in zip((0.25, 0.20, 0.15, 0.15, 0.15, 0.10), values))


def civ_adjusted(civ: float, target: float) -> float:
    """Return CIV_A, or commercial-intent fit to a chosen channel target."""
    civ = _unit(civ, "CIV")
    target = _unit(target, "CIV target")
    if target in {0, 1}:
        raise ValueError("CIV target must be strictly between zero and one")
    return 100 * (1 - abs(civ - target) / max(target, 1 - target))


def eci(
    readiness: list,
    weights: list,
    alignment: float,
    dependencies: float,
    persistence: float,
    efficiency: float,
    nox_value: float,
    bottleneck: float,
    lambda_nox: float = 0.5,
) -> float:
    """Exploratory ELYTHERION Convergence Index under stated inputs."""
    if not readiness or len(readiness) != len(weights):
        raise ValueError("Readiness and weights must be non-empty and match")
    readiness = [_unit(value, "readiness") for value in readiness]
    weights = [_unit(value, "weight") for value in weights]
    if not math.isclose(sum(weights), 1.0, rel_tol=0, abs_tol=1e-9):
        raise ValueError("Readiness weights must sum to 1")
    alignment = _unit(alignment, "alignment")
    dependencies = _unit(dependencies, "dependencies")
    persistence = _unit(persistence, "persistence")
    efficiency = _unit(efficiency, "efficiency")
    nox_value = _unit(nox_value, "NOX")
    bottleneck = _unit(bottleneck, "bottleneck")
    lambda_nox = _unit(lambda_nox, "lambda_nox")
    convergence_readiness = math.prod(value ** weight for value, weight in zip(readiness, weights))
    return 100 * convergence_readiness * alignment * dependencies * persistence * efficiency * (1 - lambda_nox * nox_value) * (1 - bottleneck)
