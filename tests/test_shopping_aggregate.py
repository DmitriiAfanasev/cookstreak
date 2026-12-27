import unittest

from app.shopping.aggregate import aggregate_ingredients, item_key


def day(*recipes):
    return {"day_of_week": "monday", "recipes": list(recipes)}


def recipe(*ingredients):
    return {"ingredients": list(ingredients)}


def ing(item, amount=None, unit=None):
    return {"item": item, "amount": amount, "unit": unit}


class AggregateIngredientsTests(unittest.TestCase):
    def test_same_item_and_unit_are_summed(self):
        days = [
            day(recipe(ing("Лук", "1", "шт"))),
            day(recipe(ing("Лук", "2", "шт"))),
        ]
        items = aggregate_ingredients(days)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["item"], "Лук")
        self.assertEqual(items[0]["amount"], "3")

    def test_different_units_are_kept_separate(self):
        days = [day(recipe(ing("Молоко", "200", "мл"), ing("Молоко", "1", "л")))]
        items = aggregate_ingredients(days)
        self.assertEqual(len(items), 2)

    def test_case_and_whitespace_insensitive_dedup(self):
        days = [day(recipe(ing(" лук "), ing("Лук")))]
        items = aggregate_ingredients(days)
        self.assertEqual(len(items), 1)

    def test_non_numeric_amounts_are_joined_not_summed(self):
        days = [day(recipe(ing("Соль", "по вкусу"), ing("Соль", "щепотка")))]
        items = aggregate_ingredients(days)
        self.assertEqual(items[0]["amount"], "по вкусу + щепотка")

    def test_missing_amount_is_ignored_not_crashing(self):
        # Оба без unit -> один и тот же бакет; у первого просто нет amount.
        days = [day(recipe(ing("Соль", None), ing("Соль", "1")))]
        items = aggregate_ingredients(days)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["amount"], "1")

    def test_empty_item_name_is_skipped(self):
        days = [day(recipe(ing("  "), ing("Лук")))]
        items = aggregate_ingredients(days)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["item"], "Лук")

    def test_results_are_sorted_alphabetically(self):
        days = [day(recipe(ing("Яблоко"), ing("Авокадо")))]
        items = aggregate_ingredients(days)
        self.assertEqual([i["item"] for i in items], ["Авокадо", "Яблоко"])

    def test_every_item_carries_a_stable_key(self):
        days = [day(recipe(ing("Лук", "1", "шт")))]
        items = aggregate_ingredients(days)
        self.assertEqual(items[0]["key"], item_key("Лук", "шт"))


if __name__ == "__main__":
    unittest.main()
