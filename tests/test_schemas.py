import unittest
from datetime import datetime

from pydantic import ValidationError

from app.menu.schemas import CookRequest, MenuRecipe
from app.recipes.schemas import Recipe
from app.shopping.schemas import ShoppingItem, ShoppingList

RECIPE_FIELDS = dict(
    week="3", meal_type="dinner", menu="menu", title="Паста",
    intro="", tips=[], ingredients=[], instructions=["Сварить"], source="a.pdf",
)

MENU_RECIPE_FIELDS = dict(recipe_id="507f1f77bcf86cd799439011", title="Паста")


class RecipeSchemaTests(unittest.TestCase):
    def test_new_ui_fields_default_to_empty_so_old_documents_still_validate(self):
        recipe = Recipe(**RECIPE_FIELDS)
        self.assertIsNone(recipe.image)
        self.assertIsNone(recipe.time_minutes)
        self.assertIsNone(recipe.difficulty)
        self.assertEqual(recipe.tags, [])

    def test_new_ui_fields_can_be_set(self):
        recipe = Recipe(**RECIPE_FIELDS, image="/x.png", time_minutes=25, difficulty="Легко",
                        tags=["Быстрый"])
        self.assertEqual(recipe.time_minutes, 25)
        self.assertEqual(recipe.tags, ["Быстрый"])


class MenuRecipeSchemaTests(unittest.TestCase):
    def test_defaults_to_not_cooked(self):
        mr = MenuRecipe(**MENU_RECIPE_FIELDS)
        self.assertFalse(mr.cooked)
        self.assertIsNone(mr.rating)
        self.assertIsNone(mr.cooked_at)

    def test_can_record_a_cook(self):
        mr = MenuRecipe(**MENU_RECIPE_FIELDS, cooked=True, rating=5, cooked_at=datetime.now())
        self.assertTrue(mr.cooked)
        self.assertEqual(mr.rating, 5)


class CookRequestSchemaTests(unittest.TestCase):
    def test_rating_out_of_range_is_rejected(self):
        with self.assertRaises(ValidationError):
            CookRequest(recipe_id="x", rating=6)
        with self.assertRaises(ValidationError):
            CookRequest(recipe_id="x", rating=0)

    def test_valid_rating_is_accepted(self):
        req = CookRequest(recipe_id="x", rating=4)
        self.assertEqual(req.rating, 4)


class ShoppingSchemaTests(unittest.TestCase):
    def test_item_defaults_to_unchecked(self):
        item = ShoppingItem(key="лук|шт", item="Лук")
        self.assertFalse(item.checked)

    def test_list_round_trips(self):
        doc = {
            "year": 2026, "week": 3, "purchased": False,
            "generated_at": datetime.now(),
            "items": [{"key": "лук|шт", "item": "Лук", "amount": "3", "checked": True}],
        }
        lst = ShoppingList.model_validate(doc)
        self.assertEqual(lst.items[0].amount, "3")
        self.assertTrue(lst.items[0].checked)


if __name__ == "__main__":
    unittest.main()
