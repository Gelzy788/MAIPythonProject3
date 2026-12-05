from dataclasses import dataclass
from datetime import date
from enum import StrEnum

from .errors import InvalidItemError


class TransportType(StrEnum):
    BUS = "bus"
    TRAM = "tram"
    TRAIN = "train"
    SUBWAY = "subway"
    TROLLEY = "trolley"
    FERRY = "ferry"


@dataclass(frozen=True)
class Route:
    id: str
    name: str
    transport_type: TransportType
    opened: date
    stops: tuple[str, ...]
    length: float

    def __post_init__(self) -> None:
        self._check_id()
        self._check_name()
        self._check_transport_type()
        self._check_opened()
        self._check_stops()
        self._check_length()

    def _check_id(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise InvalidItemError(f"id должен быть непустой строкой: {self.id!r}")

    def _check_name(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise InvalidItemError(f"name должен быть непустой строкой: {self.name!r}")

    def _check_transport_type(self) -> None:
        if not isinstance(self.transport_type, TransportType):
            raise InvalidItemError(f"неизвестный тип транспорта: {self.transport_type!r}")

    def _check_opened(self) -> None:
        if not isinstance(self.opened, date):
            raise InvalidItemError(f"opened должен быть date: {self.opened!r}")
        if self.opened > date.today():
            raise InvalidItemError(f"дата открытия в будущем: {self.opened}")

    def _check_stops(self) -> None:
        if not isinstance(self.stops, tuple):
            raise InvalidItemError(f"stops должен быть tuple: {type(self.stops).__name__}")
        if len(self.stops) < 2:
            raise InvalidItemError(f"в маршруте меньше двух остановок: {self.stops!r}")
        for stop in self.stops:
            if not isinstance(stop, str) or not stop.strip():
                raise InvalidItemError(f"остановка должна быть непустой строкой: {stop!r}")

    def _check_length(self) -> None:
        if isinstance(self.length, bool) or not isinstance(self.length, (int, float)):
            raise InvalidItemError(f"length должен быть числом: {self.length!r}")
        if self.length <= 0:
            raise InvalidItemError(f"length должен быть больше 0: {self.length}")
