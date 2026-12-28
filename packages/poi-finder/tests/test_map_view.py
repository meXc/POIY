"""Unit tests for center-origin map pixel mapping."""

import pytest

from poi_finder.map_view import map_pixel

SIZE = (10240.0, 10240.0)
IMAGE = (1280, 1280)


def test_world_center_maps_to_image_center():
    assert map_pixel(0, 0, SIZE[0], SIZE[1], IMAGE[0], IMAGE[1]) == (640.0, 640.0)


def test_known_poi_position():
    px, py = map_pixel(3177, 3648, SIZE[0], SIZE[1], IMAGE[0], IMAGE[1])
    assert px == pytest.approx((3177 + 5120) / 10240 * 1280)
    assert py == pytest.approx((5120 - 3648) / 10240 * 1280)


def test_positive_z_drawn_above_center():
    _, py = map_pixel(0, 100, SIZE[0], SIZE[1], IMAGE[0], IMAGE[1])
    assert py < 640.0
    _, py = map_pixel(0, -100, SIZE[0], SIZE[1], IMAGE[0], IMAGE[1])
    assert py > 640.0


def test_negative_coordinates_stay_on_map():
    px, py = map_pixel(-5120, -5120, SIZE[0], SIZE[1], IMAGE[0], IMAGE[1])
    assert (px, py) == (0.0, 1280.0)
    px, py = map_pixel(5120, 5120, SIZE[0], SIZE[1], IMAGE[0], IMAGE[1])
    assert (px, py) == (1280.0, 0.0)
