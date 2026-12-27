from fastapi import APIRouter, Depends, HTTPException, status

from ..auth.dependencies import get_current_user
from ..db.mongodb import menus, users
from .schemas import CookRequest, WeeklyMenu
from .service import (
    DAYS, AlreadyCookedError, NotEnoughRecipesError, RecipeNotFoundInMenuError,
    get_or_create_current_menu, record_cooked,
)

menu_router = APIRouter(prefix="/menu", tags=["menu"])


@menu_router.get(
    "/current-week",
    response_model=WeeklyMenu,
    responses={404: {"description": "Not enough suitable recipes for this user's profile"}},
)
def get_current_week_menu(current_user: dict = Depends(get_current_user)):
    # Неделя всегда вычисляется на сервере: параметров year/week у эндпоинта нет,
    # поэтому запросить прошлую или будущую неделю через него нельзя.
    try:
        menu = get_or_create_current_menu(current_user)
    except NotEnoughRecipesError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "message": "Not enough suitable recipes to build a menu for this week",
                "found": e.found,
                "required": e.required,
                "hint": "Relax dietary preferences or allergies, or add more recipes",
            },
        )
    return WeeklyMenu.model_validate(menu)


@menu_router.post(
    "/current-week/days/{day_of_week}/cook",
    response_model=WeeklyMenu,
    responses={
        404: {"description": "Unknown day, or this recipe isn't scheduled for that day"},
        409: {"description": "This day's recipe is already marked as cooked"},
    },
)
def cook_recipe(
    day_of_week: str,
    body: CookRequest,
    current_user: dict = Depends(get_current_user),
):
    if day_of_week not in DAYS:
        raise HTTPException(status_code=422, detail=f"day_of_week must be one of {DAYS}")

    menu = get_or_create_current_menu(current_user)

    try:
        updated_menu, user_patch = record_cooked(
            current_user, menu, day_of_week, body.recipe_id, body.rating,
        )
    except RecipeNotFoundInMenuError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except AlreadyCookedError:
        raise HTTPException(
            status_code=409, detail="This day's recipe is already marked as cooked",
        )

    # Два отдельных апдейта, не транзакция: для MVP с горсткой пользователей
    # риск гонки ничтожен, а транзакции в Mongo требуют replica set.
    menus.update_one({"_id": updated_menu["_id"]}, {"$set": {"days": updated_menu["days"]}})
    users.update_one({"_id": current_user["_id"]}, {"$set": user_patch})

    return WeeklyMenu.model_validate(updated_menu)
