# MAIPythonProject3# objcatalog — каталог транспортных маршрутов

Лабораторная работа №3 по Python (МАИ). Пакет с предметной моделью маршрута, каталогом с поиском и хранением в JSON.
---

## Установка

Требуется Python 3.11+.

**Windows (PowerShell):**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -e ".[dev]"
```
---

## Работа через консоль

```bash
python -m objcatalog.main                      # пустой каталог
python -m objcatalog.main tests/data/routes.json   # сразу загрузить файл
```

---

## Структура

```
MAIPythonProject3/
├── src/objcatalog/
│   ├── models.py      # Route и TransportType, проверки при создании
│   ├── catalog.py     # Catalog: хранение, поиск, протоколы
│   ├── json_io.py     # чтение/запись JSON, преобразование, save/load
│   ├── errors.py      # иерархия исключений CatalogError
│   ├── constants.py   # FORMAT_VERSION
│   └── main.py        # интерактивное меню
├── tests/
│   ├── conftest.py    # фикстура make_route
│   ├── test_models.py
│   ├── test_catalog.py
│   ├── test_json_io.py
│   ├── test_errors.py
│   └── data/routes.json
└── pyproject.toml
```
---
## Маршрут (`Route`)

Неизменяемый `dataclass` (`frozen=True`). Все проверки выполняются в `__post_init__`, поэтому неверный маршрут нельзя создать — ни напрямую, ни при загрузке из файла.

| Поле | Тип | Пример | Ограничение |
|---|---|---|---|
| `id` | `str` | `"R-001"` | непустая строка |
| `name` | `str` | `"Сокол — Аэропорт"` | непустая строка |
| `transport_type` | `TransportType` | `TransportType.BUS` | значение перечисления |
| `opened` | `date` | `date(2015, 9, 1)` | не позже сегодняшнего дня |
| `stops` | `tuple[str, ...]` | `("Сокол", "Аэропорт")` | кортеж, минимум 2 остановки, каждая — непустая строка |
| `length` | `float` | `4.8` | число (не `bool`), больше 0 |

Типы транспорта (`TransportType`): `bus`, `tram`, `train`, `subway`, `trolley`, `ferry`.

При нарушении любого ограничения выбрасывается `InvalidItemError`.
---

## Формат JSON

```json
{
  "format_version": 1,
  "routes": [
    {
      "id": "R-001",
      "name": "Сокол — Аэропорт",
      "transport_type": "bus",
      "opened": "2015-09-01",
      "stops": ["Сокол", "Улица Алабяна", "Песчаная площадь", "Аэропорт"],
      "length": 4.8
    }
  ]
}
```
---
## Исключения

```
CatalogError
├── InvalidItemError         неверные поля маршрута
├── DuplicateIdError         ID уже есть в каталоге
├── ItemNotFoundError        маршрута с таким ID нет
├── UnsupportedVersionError  неизвестная format_version
└── CorruptedFileError       файл не читается или содержит неверные данные
```
---
## Атомарная загрузка

Ошибка загрузки не изменяет каталог. Сначала весь документ разбирается и проверяется во временный словарь (`dict_to_routes`), и только если ошибок нет, содержимое каталога заменяется одной операцией (`Catalog._replace_all`). Если файл повреждён в середине, исключение возникает до замены, и каталог остаётся прежним.