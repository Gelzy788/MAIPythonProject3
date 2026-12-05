import pytest

from objcatalog.catalog import Catalog
from objcatalog.errors import (
    CatalogError,
    DuplicateIdError,
    ItemNotFoundError,
)
from objcatalog.models import TransportType


@pytest.fixture
def catalog(make_route):
    catalog = Catalog()
    catalog.add(make_route(id="R-1", name="Сокол — Аэропорт", transport_type=TransportType.BUS))
    catalog.add(make_route(id="R-2", name="Тверская — Пушкинская", transport_type=TransportType.TRAM))
    catalog.add(make_route(id="R-3", name="Речной вокзал — Динамо", transport_type=TransportType.BUS))
    return catalog

def test_add_and_get(make_route):
    catalog = Catalog()
    route = make_route()
    catalog.add(route)
    assert catalog.get("R-1") is route
    assert len(catalog) == 1


def test_add_duplicate_id(catalog, make_route):
    with pytest.raises(DuplicateIdError):
        catalog.add(make_route(id="R-1", name="Другой маршрут"))
    assert len(catalog) == 3
    assert catalog.get("R-1").name == "Сокол — Аэропорт"
    

def test_missing_id_raises(catalog):
    with pytest.raises(ItemNotFoundError):
        catalog.get("R-404")


def test_remove(catalog):
    catalog.remove("R-2")
    assert len(catalog) == 2
    assert "R-2" not in catalog
    with pytest.raises(ItemNotFoundError):
        catalog.get("R-2")


def test_remove_missing_id_raises(catalog):
    with pytest.raises(ItemNotFoundError):
        catalog.remove("R-404")
    assert len(catalog) == 3


def test_catalog_errors(catalog, make_route):
    with pytest.raises(CatalogError):
        catalog.add(make_route(id="R-1"))
    with pytest.raises(CatalogError):
        catalog.get("R-404")
    with pytest.raises(CatalogError):
        catalog.remove("R-404")


def test_find_by_category(catalog):
    found = catalog.find_by_category(TransportType.BUS)
    assert [route.id for route in found] == ["R-1", "R-3"]


@pytest.mark.parametrize(
    "query",
    ["Сокол — Аэропорт", "сокол — аэропорт", "СОКОЛ — АЭРОПОРТ", "сОкОл — аЭрОпОрТ"],
)
def test_find_by_name(catalog, query):
    assert [route.id for route in catalog.find_by_name(query)] == ["R-1"]


def test_contains(catalog):
    assert "R-1" in catalog
    assert "R-404" not in catalog