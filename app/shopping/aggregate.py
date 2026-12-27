"""Сборка списка покупок из недельного меню.

Без Mongo и без FastAPI — чистые функции над обычными dict/list, см.
tests/test_shopping_aggregate.py. Хранение чек-боксов и сам эндпоинт — в
service.py / router.py этого же пакета.
"""

from typing import Iterable, Optional


def item_key(item: str, unit: Optional[str]) -> str:
    """Стабильный ключ ингредиента для дедупликации и для хранения галочки.

    Пробелы/регистр не должны давать "Лук" и "лук " разными строками в списке.
    """
    return f"{item.strip().lower()}|{(unit or '').strip().lower()}"


def aggregate_ingredients(menu_days: Iterable[dict]) -> list[dict]:
    """Сворачивает ингредиенты всех рецептов недели в плоский список без дублей.

    Количества с одинаковым item+unit складываются, если все они числа (в т.ч.
    числовые строки вроде "200"); если хотя бы одно не парсится как число
    (дробь "1/2", "по вкусу" и т.п.) — просто перечисляем все варианты через
    "+", чтобы не потерять и не исказить данные.
    """
    buckets: dict[str, dict] = {}

    for day in menu_days:
        for recipe in day.get("recipes", []) or []:
            for ing in recipe.get("ingredients", []) or []:
                item = (ing.get("item") or "").strip()
                if not item:
                    continue
                unit = ing.get("unit")
                key = item_key(item, unit)

                bucket = buckets.get(key)
                if bucket is None:
                    bucket = {"key": key, "item": item, "unit": unit, "amounts": []}
                    buckets[key] = bucket

                amount = ing.get("amount")
                if amount not in (None, ""):
                    bucket["amounts"].append(amount)

    items = [
        {
            "key": b["key"],
            "item": b["item"],
            "unit": b["unit"],
            "amount": _combine_amounts(b["amounts"]),
        }
        for b in buckets.values()
    ]
    items.sort(key=lambda i: i["item"].lower())
    return items


def _combine_amounts(amounts: list) -> Optional[str]:
    if not amounts:
        return None

    numeric = []
    for a in amounts:
        try:
            numeric.append(float(str(a).replace(",", ".")))
        except ValueError:
            numeric = None
            break

    if numeric is not None:
        total = sum(numeric)
        return str(int(total)) if total.is_integer() else str(round(total, 2))

    return " + ".join(str(a) for a in amounts)
