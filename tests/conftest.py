from datetime import date

import pytest

from objcatalog.models import Route, TransportType


@pytest.fixture
def make_route():
    def _make(**overrides) -> Route:
        fields = {
            "id": "R-1",
            "name": "Сокол — Аэропорт",
            "transport_type": TransportType.BUS,
            "opened": date(2015, 9, 1),
            "stops": ("Сокол", "Аэропорт"),
            "length": 12.5,
        }
        fields.update(overrides)
        return Route(**fields)

    return _make
