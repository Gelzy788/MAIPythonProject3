import sys
from datetime import date
from pathlib import Path

from .catalog import Catalog
from .errors import CatalogError, DuplicateIdError, ExitMenu
from .json_io import dict_to_routes, load, read_json, save
from .models import Route, TransportType

MENU = [
    ("Показать все маршруты", menu_list),
    ("Показать маршрут по ID", menu_show),
    ("Добавить один маршрут", menu_add),
    ("Добавить маршруты из файла", menu_add_from_file),
    ("Удалить маршрут", menu_remove),
    ("Найти по типу транспорта", menu_find_type),
    ("Найти по названию", menu_find_name),
    ("Загрузить каталог из файла (заменить текущий)", menu_load),
    ("Сохранить каталог в файл", menu_save),
]

class Session:
    def __init__(self) -> None:
        self.catalog = Catalog()
        self.path: Path | None = None
        self.changed = False


def ask(prompt: str) -> str:
    try:
        return input(prompt).strip()
    except EOFError:
        raise ExitMenu from None


def ask_nonempty(prompt: str) -> str:
    while True:
        value = ask(prompt)
        if value:
            return value
        print("Значение не может быть пустым")


def ask_yes(prompt: str) -> bool:
    return ask(f"{prompt} [д/н]: ").lower() in ("д", "да", "y", "yes")


def ask_date(prompt: str) -> date:
    while True:
        value = ask(prompt)
        try:
            return date.fromisoformat(value)
        except ValueError:
            print("Дата должна быть в формате ГГГГ-ММ-ДД")


def ask_float(prompt: str) -> float:
    while True:
        value = ask(prompt).replace(",", ".")
        try:
            return float(value)
        except ValueError:
            print("Треубется вещественное число")


def ask_transport_type() -> TransportType:
    types = list(TransportType)
    for number, transport in enumerate(types, start=1):
        print(f"  {number}. {transport.value}")
    while True:
        value = ask("Тип транспорта (номер): ")
        if value.isdigit() and 1 <= int(value) <= len(types):
            return types[int(value) - 1]
        print(f"Введите номер от 1 до {len(types)}")


def ask_stops() -> tuple[str, ...]:
    print("Остановки по одной в строке, пустая строка — конец ввода:")
    stops = []
    while True:
        stop = ask(f"  {len(stops) + 1}. ")
        if not stop:
            return tuple(stops)
        stops.append(stop)


def ask_path(prompt: str, default: Path | None = None) -> Path:
    hint = f" [{default}]" if default else ""
    while True:
        value = ask(f"{prompt}{hint}: ")
        if value:
            return Path(value)
        if default:
            return default
        print("Путь не может быть пустым")


def format_route(route: Route) -> str:
    return (
        f"{route.id} {route.transport_type.value} {route.name}"
        f"  ({route.opened}, {route.length} км, остановок: {len(route.stops)})"
    )


def print_routes(routes: list[Route]) -> None:
    if not routes:
        print("Ничего не найдено")
        return
    for route in routes:
        print(format_route(route))


def menu_list(session: Session) -> None:
    print_routes(list(session.catalog))
    print(f"Всего маршрутов: {len(session.catalog)}")


def menu_show(session: Session) -> None:
    route = session.catalog.get(ask_nonempty("ID маршрута: "))
    print(f"ID:          {route.id}")
    print(f"Название:    {route.name}")
    print(f"Транспорт:   {route.transport_type.value}")
    print(f"Открыт:      {route.opened}")
    print(f"Длина:       {route.length} км")
    print("Остановки:")
    for number, stop in enumerate(route.stops, start=1):
        print(f"  {number}. {stop}")


def menu_add(session: Session) -> None:
    route = Route(
        id=ask_nonempty("ID: "),
        name=ask_nonempty("Название: "),
        transport_type=ask_transport_type(),
        opened=ask_date("Дата открытия (ГГГГ-ММ-ДД): "),
        stops=ask_stops(),
        length=ask_float("Длина, км: "),
    )
    session.catalog.add(route)
    session.changed = True
    print(f"Добавлен маршрут {route.id}")


def menu_add_from_file(session: Session) -> None:
    path = ask_path("Файл для добавления")
    routes = dict_to_routes(read_json(path))
    duplicates = [route_id for route_id in routes if route_id in session.catalog]
    if duplicates:
        raise DuplicateIdError(f"Уже есть в каталоге: {', '.join(duplicates)}. Ничего не добавлено")
    for route in routes.values():
        session.catalog.add(route)
    if routes:
        session.changed = True
    print(f"Добавлено маршрутов: {len(routes)}")


def menu_remove(session: Session) -> None:
    route_id = ask_nonempty("ID маршрута: ")
    route = session.catalog.get(route_id)
    if not ask_yes(f"Удалить «{route.name}»?"):
        print("Отменено")
        return
    session.catalog.remove(route_id)
    session.changed = True
    print(f"Удалён маршрут {route_id}")


def menu_find_type(session: Session) -> None:
    print_routes(session.catalog.find_by_category(ask_transport_type()))


def menu_find_name(session: Session) -> None:
    print_routes(session.catalog.find_by_name(ask_nonempty("Название: ")))


def menu_load(session: Session) -> None:
    if session.changed and not ask_yes("Есть несохранённые изменения, они пропадут. Продолжить?"):
        print("Отменено")
        return
    path = ask_path("Файл для загрузки", session.path)
    load(session.catalog, path)
    session.path = path
    session.changed = False
    print(f"Загружено маршрутов: {len(session.catalog)} из {path}")


def menu_save(session: Session) -> None:
    path = ask_path("Файл для сохранения", session.path)
    save(session.catalog, path)
    session.path = path
    session.changed = False
    print(f"Сохранено маршрутов: {len(session.catalog)} в {path}")


def menu_exit(session: Session) -> None:
    if session.changed and not ask_yes("Есть несохранённые изменения. Выйти без сохранения?"):
        return
    raise ExitMenu


def print_menu(session: Session) -> None:
    file_name = session.path if session.path else "не выбран"
    mark = " *" if session.changed else ""
    print()
    print(f"=== Каталог маршрутов: {len(session.catalog)} шт., файл: {file_name}{mark} ===")
    for number, (title, _) in enumerate(MENU, start=1):
        print(f"{number}. {title}")
    print("0. Выход")


def run(session: Session) -> None:
    while True:
        print_menu(session)
        choice = ask("Выберите пункт: ")
        if choice == "0":
            menu_exit(session)
            continue
        if not choice.isdigit() or not 1 <= int(choice) <= len(MENU):
            print("Нет такого пункта")
            continue
        _, action = MENU[int(choice) - 1]
        try:
            action(session)
        except CatalogError as err:
            print(f"Ошибка: {err}")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    session = Session()
    if args:
        try:
            load(session.catalog, Path(args[0]))
            session.path = Path(args[0])
            print(f"Загружено маршрутов: {len(session.catalog)} из {session.path}")
        except CatalogError as err:
            print(f"Ошибка: {err}")
    try:
        run(session)
    except (ExitMenu, KeyboardInterrupt):
        print()
    print("До свидания")
    return 0


if __name__ == "__main__":
    sys.exit(main())
