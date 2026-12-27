from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError

from ..db.mongodb import shopping_lists
from ..menu.service import get_or_create_current_menu
from .aggregate import aggregate_ingredients


class ItemNotFoundError(Exception):
    """item_key не найден в списке покупок этой недели."""


def _build_doc(user: dict, menu: dict) -> dict:
    return {
        "user_id": user["_id"],
        "year": menu["year"],
        "week": menu["week"],
        "items": aggregate_ingredients(menu["days"]),
        "purchased": False,
        "generated_at": datetime.now(timezone.utc),
    }


def get_or_create_shopping_list(user: dict) -> dict:
    """Список для текущей недели пользователя.

    Состав (что купить) всегда пересобирается из актуального меню; галочки
    "куплено" по каждому товару переносятся по `key`, чтобы правка меню
    (например, смена диеты) не сбрасывала уже отмеченные покупки.
    """
    menu = get_or_create_current_menu(user)
    key = {"user_id": user["_id"], "year": menu["year"], "week": menu["week"]}

    fresh_items = aggregate_ingredients(menu["days"])
    existing = shopping_lists.find_one(key)

    if existing is None:
        doc = _build_doc(user, menu)
        try:
            result = shopping_lists.insert_one(doc)
            doc["_id"] = result.inserted_id
            return doc
        except DuplicateKeyError:
            existing = shopping_lists.find_one(key)

    checked_by_key = {i["key"]: i.get("checked", False) for i in existing.get("items", [])}
    merged = [{**item, "checked": checked_by_key.get(item["key"], False)} for item in fresh_items]

    if merged != existing.get("items"):
        shopping_lists.update_one({"_id": existing["_id"]}, {"$set": {"items": merged}})
    existing["items"] = merged
    return existing


def toggle_item(user: dict, item_key: str) -> dict:
    lst = get_or_create_shopping_list(user)
    for item in lst["items"]:
        if item["key"] == item_key:
            item["checked"] = not item["checked"]
            break
    else:
        raise ItemNotFoundError(item_key)

    shopping_lists.update_one({"_id": lst["_id"]}, {"$set": {"items": lst["items"]}})
    return lst


def mark_purchased(user: dict) -> dict:
    lst = get_or_create_shopping_list(user)
    shopping_lists.update_one({"_id": lst["_id"]}, {"$set": {"purchased": True}})
    lst["purchased"] = True
    return lst
