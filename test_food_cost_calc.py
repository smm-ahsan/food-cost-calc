import unittest

from food_cost_calc import (
    food_cost_percent,
    ingredient_cost,
    recipe_totals,
    suggested_price,
)

RECIPE = {
    "name": "Test Wrap",
    "portions": 10,
    "ingredients": [
        {"name": "Chicken", "qty": 1.5, "unit": "kg",
         "cost_per_unit": 6.40, "waste_percent": 10},
        {"name": "Wrap", "qty": 10, "unit": "pc", "cost_per_unit": 0.35},
    ],
}


class IngredientCostTests(unittest.TestCase):
    def test_no_waste(self):
        self.assertAlmostEqual(
            ingredient_cost({"qty": 10, "cost_per_unit": 0.35}), 3.50)

    def test_waste_means_buying_more(self):
        # 1.5 kg at 6.40 with 10% waste: buy 1.5/0.9 kg worth.
        self.assertAlmostEqual(
            ingredient_cost({"qty": 1.5, "cost_per_unit": 6.40,
                             "waste_percent": 10}),
            10.6667, places=3)

    def test_bad_waste_raises(self):
        with self.assertRaises(ValueError):
            ingredient_cost({"qty": 1, "cost_per_unit": 1, "waste_percent": 100})


class RecipeTests(unittest.TestCase):
    def test_totals_and_portion_cost(self):
        totals = recipe_totals(RECIPE)
        self.assertAlmostEqual(totals["total_cost"], 14.1667, places=3)
        self.assertAlmostEqual(totals["cost_per_portion"], 1.4167, places=3)

    def test_empty_recipe_raises(self):
        with self.assertRaises(ValueError):
            recipe_totals({"name": "Empty", "portions": 1, "ingredients": []})


class PricingTests(unittest.TestCase):
    def test_food_cost_percent(self):
        self.assertAlmostEqual(food_cost_percent(3.00, 10.00), 30.0)

    def test_suggested_price_with_malta_vat(self):
        result = suggested_price(3.00, 30, vat_percent=18)
        self.assertAlmostEqual(result["ex_vat"], 10.00)
        self.assertAlmostEqual(result["inc_vat"], 11.80)

    def test_suggested_price_no_vat(self):
        result = suggested_price(2.50, 25, vat_percent=0)
        self.assertAlmostEqual(result["ex_vat"], 10.00)
        self.assertAlmostEqual(result["inc_vat"], 10.00)

    def test_bad_target_raises(self):
        with self.assertRaises(ValueError):
            suggested_price(3.00, 0)


if __name__ == "__main__":
    unittest.main()
