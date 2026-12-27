from fastapi import APIRouter, Depends, HTTPException, status

from ..auth.dependencies import get_current_user
from .schemas import ShoppingList
from .service import ItemNotFoundError, get_or_create_shopping_list, mark_purchased, toggle_item

shopping_router = APIRouter(prefix="/shopping", tags=["shopping"])


@shopping_router.get("/current-week", response_model=ShoppingList)
def get_current_shopping_list(current_user: dict = Depends(get_current_user)):
    return ShoppingList.model_validate(get_or_create_shopping_list(current_user))


@shopping_router.patch(
    "/current-week/items/{item_key}",
    response_model=ShoppingList,
    responses={404: {"description": "No such item in this week's shopping list"}},
)
def toggle_shopping_item(item_key: str, current_user: dict = Depends(get_current_user)):
    try:
        return ShoppingList.model_validate(toggle_item(current_user, item_key))
    except ItemNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No such item in this week's shopping list",
        )


@shopping_router.post("/current-week/purchased", response_model=ShoppingList)
def mark_shopping_purchased(current_user: dict = Depends(get_current_user)):
    # Чисто косметический флаг для анимации на фронте (MVP): он НЕ скрывает
    # рецепты недели — /menu/current-week их и так всегда отдаёт.
    return ShoppingList.model_validate(mark_purchased(current_user))
