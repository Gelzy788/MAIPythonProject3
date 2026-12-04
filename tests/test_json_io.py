import json
from datetime import date
from pathlib import Path

import pytest

from objcatalog.catalog import Catalog
from objcatalog.constants import FORMAT_VERSION
from objcatalog.errors import CatalogError, CorruptedFileError, UnsupportedVersionError
from objcatalog.json_io import dict_to_routes, load, read_json, save
from objcatalog.models import TransportType

DATA = Path(__file__).parent / "data"


def raw_route(**overrides) -> dict:
    route = {
        "id": "R-1",
        "name": "Сокол — Аэропорт",
        "transport_type": "bus",
        "opened": "2015-09-01",
        "stops": ["Сокол", "Аэропорт"],
        "length": 12.5,
    }
    route.update(overrides)
    return route


def document(*routes, version=FORMAT_VERSION) -> dict:
    return {"format_version": version, "routes": list(routes)}


def write(path: Path, data) -> Path:
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return path


@pytest.fixture
def filled_catalog(make_route):
    catalog = Catalog()
    catalog.add(make_route(id="R-1", name="Сокол — Аэропорт"))
    catalog.add(make_route(id="R-2", name="Чистые пруды — Сокольники", transport_type=TransportType.TRAM))
    return catalog


def test_load_example_file():
    catalog = Catalog()
    load(catalog, DATA / "routes.json")
    assert len(catalog) == 5
    route = catalog.get("R-001")
    assert route.transport_type is TransportType.BUS
    assert route.opened == date(2015, 9, 1)
    assert route.stops == ("Сокол", "Улица Алабяна", "Песчаная площадь", "Аэропорт")
    assert catalog.get("R-003").length == 11


def test_round_trip_keeps_all_fields_and_order(filled_catalog, tmp_path):
    path = tmp_path / "catalog.json"
    save(filled_catalog, path)
    loaded = Catalog()
    load(loaded, path)
    assert list(loaded) == list(filled_catalog)
    for route in loaded:
        assert isinstance(route.stops, tuple)
        assert isinstance(route.opened, date)
        assert isinstance(route.transport_type, TransportType)


def test_saved_file_has_format_version_and_readable_text(filled_catalog, tmp_path):
    path = tmp_path / "catalog.json"
    save(filled_catalog, path)
    data = read_json(path)
    assert data["format_version"] == FORMAT_VERSION
    assert "Сокол" in path.read_text(encoding="utf-8")


def test_round_trip_empty_catalog(tmp_path):
    path = tmp_path / "empty.json"
    save(Catalog(), path)
    loaded = Catalog()
    load(loaded, path)
    assert len(loaded) == 0


def test_load_replaces_previous_content(filled_catalog, tmp_path):
    path = write(tmp_path / "one.json", document(raw_route(id="R-9")))
    load(filled_catalog, path)
    assert [route.id for route in filled_catalog] == ["R-9"]


@pytest.mark.parametrize("version", [2, 0, 99, "1", 1.5, True, None])
def test_unknown_version_is_rejected(version):
    with pytest.raises(UnsupportedVersionError):
        dict_to_routes(document(raw_route(), version=version))


def test_unsupported_version_is_catalog_error():
    with pytest.raises(CatalogError):
        dict_to_routes(document(raw_route(), version=99))


@pytest.mark.parametrize(
    "doc",
    [
        [],
        "routes",
        None,
        {"routes": []},
        {"format_version": FORMAT_VERSION},
        {"format_version": FORMAT_VERSION, "routes": {}},
        {"format_version": FORMAT_VERSION, "routes": "R-1"},
    ],
)
def test_broken_document_structure_is_rejected(doc):
    with pytest.raises(CorruptedFileError):
        dict_to_routes(doc)


@pytest.mark.parametrize(
    "route",
    [
        "R-1",
        None,
        {k: v for k, v in raw_route().items() if k != "id"},
        {k: v for k, v in raw_route().items() if k != "stops"},
        raw_route(transport_type="spaceship"),
        raw_route(transport_type=None),
        raw_route(opened="01.09.2015"),
        raw_route(opened="2015-13-01"),
        raw_route(opened=20150901),
        raw_route(opened="2100-01-01"),
        raw_route(stops="Сокол, Аэропорт"),
        raw_route(stops=["Сокол"]),
        raw_route(stops=["Сокол", ""]),
        raw_route(length=-1),
        raw_route(length="12.5"),
        raw_route(id=""),
    ],
)
def test_broken_route_is_rejected(route):
    with pytest.raises(CorruptedFileError):
        dict_to_routes(document(route))


def test_duplicate_id_in_file_is_rejected():
    with pytest.raises(CorruptedFileError):
        dict_to_routes(document(raw_route(id="R-1"), raw_route(id="R-1")))


def test_invalid_json_syntax_is_rejected(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text('{"format_version": 1, "routes": [', encoding="utf-8")
    with pytest.raises(CorruptedFileError):
        read_json(path)


def test_missing_file_is_rejected(tmp_path):
    with pytest.raises(CorruptedFileError):
        read_json(tmp_path / "nope.json")


def test_directory_instead_of_file_is_rejected(tmp_path):
    with pytest.raises(CorruptedFileError):
        read_json(tmp_path)


def test_partially_broken_file_does_not_change_catalog(filled_catalog, tmp_path):
    before = list(filled_catalog)
    path = write(
        tmp_path / "partial.json",
        document(
            raw_route(id="R-10"),
            raw_route(id="R-11"),
            raw_route(id="R-12", length=-5),
            raw_route(id="R-13"),
        ),
    )
    with pytest.raises(CorruptedFileError):
        load(filled_catalog, path)
    assert list(filled_catalog) == before
    assert "R-10" not in filled_catalog


def test_unknown_version_does_not_change_catalog(filled_catalog, tmp_path):
    before = list(filled_catalog)
    path = write(tmp_path / "future.json", document(raw_route(id="R-10"), version=99))
    with pytest.raises(UnsupportedVersionError):
        load(filled_catalog, path)
    assert list(filled_catalog) == before


def test_invalid_json_does_not_change_catalog(filled_catalog, tmp_path):
    before = list(filled_catalog)
    path = tmp_path / "broken.json"
    path.write_text("{oops", encoding="utf-8")
    with pytest.raises(CorruptedFileError):
        load(filled_catalog, path)
    assert list(filled_catalog) == before

