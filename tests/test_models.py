from dataclasses import FrozenInstanceError, replace
from datetime import date

import pytest

from objcatalog.errors import CatalogError, InvalidItemError
from objcatalog.models import TransportType


def test_valid_route_is_created(make_route):
    route = make_route()
    assert route.id == "R-1"
    assert route.name == "Сокол — Аэропорт"
    assert route.transport_type is TransportType.BUS
    assert route.opened == date(2015, 9, 1)
    assert route.stops == ("Сокол", "Аэропорт")
    assert route.length == 12.5


def test_integer_length_is_allowed(make_route):
    assert make_route(length=10).length == 10


@pytest.mark.parametrize(
    "field, value",
    [
        ("id", ""),
        ("id", "   "),
        ("id", 42),
        ("name", ""),
        ("name", "   "),
        ("name", None),
        ("transport_type", "bus"),
        ("transport_type", None),
        ("opened", "2015-09-01"),
        ("opened", 2015),
        ("opened", date(2100, 1, 1)),
        ("stops", ["Сокол", "Аэропорт"]),
        ("stops", ("Сокол",)),
        ("stops", ()),
        ("stops", ("Сокол", "")),
        ("stops", ("Сокол", "   ")),
        ("stops", ("Сокол", 5)),
        ("length", 0),
        ("length", -1.5),
        ("length", "12.5"),
        ("length", True),
        ("length", None),
    ],
)
def test_invalid_route_is_rejected(make_route, field, value):
    with pytest.raises(InvalidItemError):
        make_route(**{field: value})


def test_invalid_item_error_is_catalog_error(make_route):
    with pytest.raises(CatalogError):
        make_route(id="")


def test_route_is_immutable(make_route):
    route = make_route()
    with pytest.raises(FrozenInstanceError):
        route.length = 100


def test_replace_runs_validation(make_route):
    route = make_route()
    with pytest.raises(InvalidItemError):
        replace(route, length=-1)


def test_replace_creates_new_valid_route(make_route):
    route = make_route()
    updated = replace(route, length=20.0)
    assert updated.length == 20.0
    assert route.length == 12.5
