from collections.abc import Iterator

from .errors import DuplicateIdError, InvalidItemError, ItemNotFoundError
from .models import TransportType, Route

class Catalog:
    """Каталог объектов. Итерация — в порядке добавления."""

    def __init__(self) -> None:
        self._items: dict[str, Route] = {}

    def add(self, item: Route) -> None: 
        if not isinstance(item, Route):
            raise InvalidItemError(f"Ожидался Route, получен {type(item).__name__}")
        if item.id in self._items:
            raise DuplicateIdError(f"ID {item.id!r} уже существует")
        self._items[item.id] = item
        
        
    def get(self, item_id: str) -> Route:
        try:
            return self._items[item_id]
        except KeyError:
            raise ItemNotFoundError(f"ID {item_id!r} не найден") from None
    
    def remove(self, item_id: str) -> None: 
        try:
            del self._items[item_id]
        except KeyError:
            raise ItemNotFoundError(f"ID {item_id!r} не найден") from None
        
    def find_by_category(self, category: TransportType) -> list[Route]:
        res = []
        for item in self._items.values():
            if item.transport_type == category:
                res.append(item)
        return res
                
    def find_by_name(self, name: str) -> list[Route]:
        res = []
        for item in self._items.values():
            if item.name.lower() == name.lower():
                res.append(item)
        return res
                        
    def __len__(self) -> int:
        return len(self._items)
    
    def __iter__(self) -> Iterator[Route]:
        return iter(self._items.values())
    
    def __contains__(self, item_id: object) -> bool:
        return item_id in self._items.keys()

    def _replace_all(self, items: dict[str, Route]) -> None:
        self._items = dict(items)