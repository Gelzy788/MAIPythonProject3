from collections.abc import Iterator

from .errors import DuplicateIdError, InvalidItemError, ItemNotFoundError
from .models import Category, Obj

class Catalog:
    """Каталог объектов. Итерация — в порядке добавления."""

    def __init__(self) -> None:
        self._items: dict[str, Obj] = {}

    def add(self, item: Obj) -> None: 
        if not isinstance(item, Obj):
            raise InvalidItemError(f"Ожидался Obj, получен {type(item).__name__}")
        if item.id in self._items:
            raise DuplicateIdError(f"ID {item.id!r} уже существует")
        self._items[item.id] = item
        
        
    def get(self, item_id: str) -> Obj:
        try:
            return self._items[item_id]
        except KeyError:
            raise ItemNotFoundError(f"ID {item_id!r} не найден") from None
    
    def remove(self, item_id: str) -> None: 
        try:
            del self._items[item_id]
        except KeyError:
            raise ItemNotFoundError(f"ID {item_id!r} не найден") from None
        
    def find_by_category(self, category: Category) -> list[Obj]:
        res = []
        for item in self._items.values():
            if item.category == category:
                res.append(item)
        return res
                
    def find_by_name(self, name: str) -> list[Obj]:
        res = []
        for item in self._items.values():
            if item.name.lower() == name.lower():
                res.append(item)
        return res
                        
    def __len__(self) -> int:
        return len(self._items)
    
    def __iter__(self) -> Iterator[Obj]:
        return iter(self._items.values())
    
    def __contains__(self, item_id: object) -> bool:
        return item_id in self._items.keys()

    def _replace_all(self, items: dict[str, Obj]) -> None:
        pass