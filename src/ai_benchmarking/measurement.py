"""Pure 2D reference-plane measurement helpers for the PyQt desktop UI."""
from __future__ import annotations

from dataclasses import dataclass
from math import hypot, isfinite
from typing import Sequence

import cv2
import numpy as np
from PIL import Image

Point = tuple[float, float]


@dataclass(frozen=True)
class ContourMeasurement:
    """Calibrated outer-contour dimensions and overlay geometry."""

    contour: tuple[Point, ...]
    axis_box: tuple[Point, Point, Point, Point]
    rotated_box: tuple[Point, Point, Point, Point]
    axis_width_px: float
    axis_height_px: float
    rotated_long_px: float
    rotated_short_px: float
    angle_degrees: float
    millimetres_per_pixel: float
    axis_width_mm: float
    axis_height_mm: float
    rotated_long_mm: float
    rotated_short_mm: float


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


def measure_outer_contour(
    image_rgb: np.ndarray | Image.Image,
    scale_mm_per_pixel: float,
) -> ContourMeasurement:
    """Measure the largest valid foreground contour in an 8-bit RGB(A) image."""
    if not isfinite(scale_mm_per_pixel) or scale_mm_per_pixel <= 0:
        raise ValueError("calibration scale must be a positive finite value")
    image = np.asarray(image_rgb)
    if image.dtype != np.uint8:
        raise ValueError("image must use 8-bit pixels")
    if image.ndim == 2:
        gray = image
    elif image.ndim == 3 and image.shape[2] in (3, 4):
        if image.shape[2] == 4:
            alpha = image[:, :, 3:4].astype(np.float32) / 255.0
            image = np.round(image[:, :, :3] * alpha + 255.0 * (1.0 - alpha)).astype(np.uint8)
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    else:
        raise ValueError("image must be grayscale, RGB or RGBA")
    height, width = gray.shape
    if height < 3 or width < 3:
        raise ValueError("image is too small for contour detection")

    border = np.concatenate((gray[0], gray[-1], gray[1:-1, 0], gray[1:-1, -1]))
    background = int(round(float(np.median(border))))
    contrast = cv2.absdiff(gray, np.full_like(gray, background))
    if int(contrast.max()) < 2:
        raise ValueError("no foreground contrast found against the image border")

    _, mask = cv2.threshold(contrast, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    image_area = float(width * height)
    minimum_area = max(25.0, image_area * 0.001)
    valid = []
    for contour in contours:
        area = cv2.contourArea(contour)
        _, _, box_width, box_height = cv2.boundingRect(contour)
        if minimum_area <= area < image_area * 0.95 and box_width > 1 and box_height > 1:
            valid.append(contour)
    if not valid:
        raise ValueError("no valid foreground contour found")

    contour = max(valid, key=cv2.contourArea)
    contour_array = contour.reshape(-1, 2)
    minimum_x, minimum_y = contour_array.min(axis=0)
    maximum_x, maximum_y = contour_array.max(axis=0)
    axis_width = float(maximum_x - minimum_x)
    axis_height = float(maximum_y - minimum_y)
    rotated_rect = cv2.minAreaRect(contour)
    rotated_width, rotated_height = rotated_rect[1]
    if rotated_width <= 0 or rotated_height <= 0:
        raise ValueError("foreground contour has no measurable bounding box")
    if rotated_width >= rotated_height:
        long_side, short_side = rotated_width, rotated_height
        long_angle = rotated_rect[2]
    else:
        long_side, short_side = rotated_height, rotated_width
        long_angle = rotated_rect[2] + 90.0
    long_angle = (long_angle + 90.0) % 180.0 - 90.0
    if abs(long_angle) < 1e-9:
        long_angle = 0.0

    contour_points = tuple((float(point[0]), float(point[1])) for point in contour_array)
    axis_box = (
        (float(minimum_x), float(minimum_y)),
        (float(maximum_x), float(minimum_y)),
        (float(maximum_x), float(maximum_y)),
        (float(minimum_x), float(maximum_y)),
    )
    rotated_box = tuple((float(point[0]), float(point[1])) for point in cv2.boxPoints(rotated_rect))
    scale = float(scale_mm_per_pixel)
    return ContourMeasurement(
        contour=contour_points,
        axis_box=axis_box,
        rotated_box=rotated_box,  # type: ignore[arg-type]
        axis_width_px=axis_width,
        axis_height_px=axis_height,
        rotated_long_px=float(long_side),
        rotated_short_px=float(short_side),
        angle_degrees=float(long_angle),
        millimetres_per_pixel=scale,
        axis_width_mm=axis_width * scale,
        axis_height_mm=axis_height * scale,
        rotated_long_mm=float(long_side) * scale,
        rotated_short_mm=float(short_side) * scale,
    )
