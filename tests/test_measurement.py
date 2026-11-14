import pytest

from ai_benchmarking.measurement import measure_mm, millimetres_per_pixel, pixel_distance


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
