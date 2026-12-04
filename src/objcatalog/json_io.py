from datetime import date
from pathlib import Path
import json

from .catalog import Catalog
from .constants import FORMAT_VERSION
from .errors import CorruptedFileError, InvalidItemError, UnsupportedVersionError
from .models import Route, TransportType


def read_json(filedir: str | Path) -> object:
    path = Path(filedir)
    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except OSError as err:
        raise CorruptedFileError(f"Не получилось прочитать файл {path}: {err}")
    except json.JSONDecodeError as err:
        raise CorruptedFileError(f"Некорректный файле {path}: {err}")


def write_json(filedir: str | Path, data: dict) -> None:
    path = Path(filedir)
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
    except OSError as err:
        raise CorruptedFileError(f"Не получилось записать файл {path}: {err}") 


def route_to_dict(route: Route) -> dict:
    return {
        "id": route.id,
        "name": route.name,
        "transport_type": route.transport_type.value,
        "opened": route.opened.isoformat(),
        "stops": list(route.stops),
        "length": route.length,
    }


def catalog_to_dict(catalog: Catalog) -> dict:
    return {
        "format_version": FORMAT_VERSION,
        "routes": [route_to_dict(route) for route in catalog],
    }


def dict_to_route(raw: dict) -> Route:
    if not isinstance(raw, dict):
        raise CorruptedFileError(f"Маршрут должен быть объектом, получено: {type(raw).__name__}")
    try:
        opened = raw["opened"]
        stops = raw["stops"]
        if not isinstance(opened, str):
            raise CorruptedFileError(f"opened должен быть строкой: {opened!r}")
        if not isinstance(stops, list):
            raise CorruptedFileError(f"stops должен быть списком: {stops!r}")
        return Route(
            raw["id"],
            raw["name"],
            TransportType(raw["transport_type"]),
            date.fromisoformat(opened),
            tuple(stops),
            raw["length"],
        )
    except KeyError as err:
        raise CorruptedFileError(f"У маршрута нет поля {err}") 
    except (ValueError, TypeError, InvalidItemError) as err:
        raise CorruptedFileError(f"Неверный маршрут: {err}") 


def dict_to_routes(parsed_json: object) -> dict[str, Route]:
    if not isinstance(parsed_json, dict):
        raise CorruptedFileError("Корень документа должен быть объектом")
    if "format_version" not in parsed_json:
        raise CorruptedFileError("В документе нет поля format_version")
    version = parsed_json["format_version"]
    if isinstance(version, bool) or version != FORMAT_VERSION:
        raise UnsupportedVersionError(f"Неподдерживаемая версия формата: {version!r}")
    raw_routes = parsed_json.get("routes")
    if not isinstance(raw_routes, list):
        raise CorruptedFileError("Поле routes должно быть списком")

    routes: dict[str, Route] = {}
    for index, raw in enumerate(raw_routes):
        try:
            route = dict_to_route(raw)
        except CorruptedFileError as err:
            raise CorruptedFileError(f"Маршрут #{index}: {err}") 
        if route.id in routes:
            raise CorruptedFileError(f"Маршрут #{index}: повторяющийся id {route.id!r}")
        routes[route.id] = route
    return routes


def save(catalog: Catalog, filedir: str | Path) -> None:
    write_json(filedir, catalog_to_dict(catalog))


def load(catalog: Catalog, filedir: str | Path) -> None:
    routes = dict_to_routes(read_json(filedir))
    catalog._replace_all(routes)
