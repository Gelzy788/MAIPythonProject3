import pytest

from objcatalog.catalog import Catalog
from objcatalog.errors import (
    CatalogError,
    DuplicateIdError,
    InvalidItemError,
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


def test_new_catalog_is_empty():
    assert len(Catalog()) == 0


def test_add_and_get(make_route):
    catalog = Catalog()
    route = make_route()
    catalog.add(route)
    assert catalog.get("R-1") is route
    assert len(catalog) == 1


def test_add_duplicate_id_is_rejected(catalog, make_route):
    with pytest.raises(DuplicateIdError):
        catalog.add(make_route(id="R-1", name="Другой маршрут"))
    assert len(catalog) == 3
    assert catalog.get("R-1").name == "Сокол — Аэропорт"


def test_add_not_a_route_is_rejected():
    catalog = Catalog()
    with pytest.raises(InvalidItemError):
        catalog.add("R-1")
    assert len(catalog) == 0


def test_get_missing_id_raises(catalog):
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


def test_errors_are_catalog_errors(catalog, make_route):
    with pytest.raises(CatalogError):
        catalog.add(make_route(id="R-1"))
    with pytest.raises(CatalogError):
        catalog.get("R-404")
    with pytest.raises(CatalogError):
        catalog.remove("R-404")


def test_id_can_be_reused_after_remove(catalog, make_route):
    catalog.remove("R-1")
    catalog.add(make_route(id="R-1", name="Новый маршрут"))
    assert catalog.get("R-1").name == "Новый маршрут"


def test_find_by_category(catalog):
    found = catalog.find_by_category(TransportType.BUS)
    assert [route.id for route in found] == ["R-1", "R-3"]


def test_find_by_category_without_matches(catalog):
    catalog.remove("R-2")
    assert catalog.find_by_category(TransportType.TRAM) == []


@pytest.mark.parametrize(
    "query",
    ["Сокол — Аэропорт", "сокол — аэропорт", "СОКОЛ — АЭРОПОРТ", "сОкОл — аЭрОпОрТ"],
)
def test_find_by_name_ignores_case(catalog, query):
    assert [route.id for route in catalog.find_by_name(query)] == ["R-1"]


def test_find_by_name_without_matches(catalog):
    assert catalog.find_by_name("Несуществующий маршрут") == []


def test_find_by_category_result_does_not_change_catalog(catalog):
    found = catalog.find_by_category(TransportType.BUS)
    found.clear()
    assert len(catalog.find_by_category(TransportType.BUS)) == 2
    assert len(catalog) == 3


def test_find_by_name_result_does_not_change_catalog(catalog):
    found = catalog.find_by_name("Сокол — Аэропорт")
    found.clear()
    assert len(catalog.find_by_name("Сокол — Аэропорт")) == 1
    assert len(catalog) == 3


def test_len(catalog):
    assert len(catalog) == 3


def test_contains(catalog):
    assert "R-1" in catalog
    assert "R-404" not in catalog


def test_iteration_follows_insertion_order(catalog):
    assert [route.id for route in catalog] == ["R-1", "R-2", "R-3"]


def test_iteration_twice_gives_same_order(catalog):
    assert [route.id for route in catalog] == [route.id for route in catalog]


def test_readded_route_goes_to_the_end(catalog):
    route = catalog.get("R-1")
    catalog.remove("R-1")
    catalog.add(route)
    assert [route.id for route in catalog] == ["R-2", "R-3", "R-1"]


class NoScanDict(dict):
    def __iter__(self):
        raise AssertionError("перебор всего словаря")

    def values(self):
        raise AssertionError("перебор всего словаря")

    def items(self):
        raise AssertionError("перебор всего словаря")


def test_get_contains_remove_do_not_scan_catalog(catalog):
    catalog._items = NoScanDict(catalog._items)
    assert catalog.get("R-2").id == "R-2"
    assert "R-2" in catalog
    assert "R-404" not in catalog
    with pytest.raises(ItemNotFoundError):
        catalog.get("R-404")
    catalog.remove("R-2")
    assert "R-2" not in catalog


def test_remove_updates_category_search(catalog):
    catalog.remove("R-1")
    assert [route.id for route in catalog.find_by_category(TransportType.BUS)] == ["R-3"]


def test_remove_updates_name_search(catalog):
    catalog.remove("R-1")
    assert catalog.find_by_name("Сокол — Аэропорт") == []


def test_remove_updates_iteration(catalog):
    catalog.remove("R-2")
    assert [route.id for route in catalog] == ["R-1", "R-3"]


def test_failed_remove_keeps_order(catalog):
    with pytest.raises(ItemNotFoundError):
        catalog.remove("R-404")
    assert [route.id for route in catalog] == ["R-1", "R-2", "R-3"]
