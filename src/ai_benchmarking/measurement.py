"""Pure 2D reference-plane measurement helpers for the PyQt desktop UI."""
from __future__ import annotations

from math import hypot
from typing import Sequence

Point = tuple[float, float]


def pixel_distance(first: Sequence[float], second: Sequence[float]) -> float:
    """Return Euclidean pixel distance between two image coordinates."""
    if len(first) != 2 or len(second) != 2:
        raise ValueError("each point must contain x and y")
    distance = hypot(float(second[0]) - float(first[0]), float(second[1]) - float(first[1]))
    if distance <= 0:
        raise ValueError("points must be distinct")
    return distance


def millimetres_per_pixel(reference_pixels: float, reference_length_mm: float) -> float:
    """Calibrate a scale from a known, same-plane reference length."""
    if reference_pixels <= 0:
        raise ValueError("reference pixel distance must be positive")
    if reference_length_mm <= 0:
        raise ValueError("reference length must be positive")
    return float(reference_length_mm) / float(reference_pixels)


def measure_mm(
    reference_first: Sequence[float],
    reference_second: Sequence[float],
    target_first: Sequence[float],
    target_second: Sequence[float],
    reference_length_mm: float,
) -> dict[str, float]:
    """Measure a target segment using two reference and two target clicks."""
    reference_pixels = pixel_distance(reference_first, reference_second)
    target_pixels = pixel_distance(target_first, target_second)
    scale = millimetres_per_pixel(reference_pixels, reference_length_mm)
    return {
        "reference_pixels": reference_pixels,
        "target_pixels": target_pixels,
        "millimetres_per_pixel": scale,
        "target_mm": target_pixels * scale,
    }
