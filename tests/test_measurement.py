import cv2
import numpy as np
import pytest

from ai_benchmarking.measurement import (
    measure_mm,
    measure_outer_contour,
    millimetres_per_pixel,
    pixel_distance,
)


def test_measure_same_plane_target_from_reference():
    result = measure_mm((0, 0), (100, 0), (10, 10), (60, 10), 50)
    assert result["millimetres_per_pixel"] == pytest.approx(.5)
    assert result["target_pixels"] == pytest.approx(50)
    assert result["target_mm"] == pytest.approx(25)


@pytest.mark.parametrize("first, second", [((0,), (1, 1)), ((1, 1), (1, 1))])
def test_reject_invalid_points(first, second):
    with pytest.raises(ValueError):
        pixel_distance(first, second)


@pytest.mark.parametrize("pixels, length", [(0, 50), (10, 0), (-1, 10)])
def test_reject_invalid_calibration(pixels, length):
    with pytest.raises(ValueError):
        millimetres_per_pixel(pixels, length)


def test_measure_largest_axis_aligned_contour_with_calibration():
    image = np.full((200, 300, 3), 255, dtype=np.uint8)
    image[60:120, 80:200] = 0
    image[20:30, 20:30] = 0

    result = measure_outer_contour(image, millimetres_per_pixel(100, 50))

    assert result.axis_width_px == pytest.approx(119, abs=1)
    assert result.axis_height_px == pytest.approx(59, abs=1)
    assert result.rotated_long_px == pytest.approx(119, abs=1)
    assert result.rotated_short_px == pytest.approx(59, abs=1)
    assert result.axis_width_px == pytest.approx(result.rotated_long_px, abs=1)
    assert result.axis_height_px == pytest.approx(result.rotated_short_px, abs=1)
    assert result.axis_width_mm == pytest.approx(59.5, abs=.5)
    assert result.rotated_short_mm == pytest.approx(29.5, abs=.5)


def test_measure_rotated_contour_long_short_and_angle():
    image = np.full((240, 320, 3), 255, dtype=np.uint8)
    rectangle = ((160, 120), (120, 40), 30)
    corners = np.int32(np.round(cv2.boxPoints(rectangle)))
    cv2.fillConvexPoly(image, corners, (0, 0, 0))

    result = measure_outer_contour(image, .25)

    assert result.rotated_long_px == pytest.approx(120, abs=2)
    assert result.rotated_short_px == pytest.approx(40, abs=2)
    assert result.angle_degrees == pytest.approx(30, abs=1.5)
    assert result.rotated_long_mm == pytest.approx(30, abs=.5)
    assert result.axis_width_px > result.rotated_short_px
    assert result.axis_height_px > result.rotated_short_px


def test_reject_image_without_foreground_contrast():
    image = np.full((100, 120, 3), 255, dtype=np.uint8)

    with pytest.raises(ValueError, match="no foreground contrast"):
        measure_outer_contour(image, .5)


def test_transparent_cutout_is_composited_on_white_background():
    image = np.zeros((120, 180, 4), dtype=np.uint8)
    image[30:90, 40:140, :3] = (20, 20, 20)
    image[30:90, 40:140, 3] = 255

    result = measure_outer_contour(image, 1.0)

    assert result.axis_width_px == pytest.approx(99, abs=1)
    assert result.axis_height_px == pytest.approx(59, abs=1)


def test_thin_dominant_part_survives_morphological_cleanup():
    image = np.full((1000, 1000, 3), 255, dtype=np.uint8)
    image[498:502, 100:900] = 0

    result = measure_outer_contour(image, .1)

    assert result.axis_width_px == pytest.approx(799, abs=1)
    assert result.axis_height_px == pytest.approx(3, abs=1)
