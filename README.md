# food-cost-calc

A recipe food-cost calculator for small kitchens, cafes, and takeaways. No dependencies, Python 3 standard library only.

Guessing menu prices is how small food businesses quietly lose money. This tool totals what a recipe really costs (including prep waste), gives the cost per portion, and either tells you the food-cost percentage of a price you already charge or suggests a price that hits your target percentage, with VAT added.

## Install and run

Nothing to install. Clone the repo and run:

```bash
python3 food_cost_calc.py --help
```

A recipe is a small JSON file. See `examples/chicken_shawarma_wrap.json`:

```json
{
  "name": "Chicken Shawarma Wrap",
  "portions": 10,
  "ingredients": [
    {"name": "Chicken thigh", "qty": 1.5, "unit": "kg", "cost_per_unit": 6.40, "waste_percent": 10},
    {"name": "Flatbread wraps", "qty": 10, "unit": "pc", "cost_per_unit": 0.35}
  ]
}
```

`qty` is how much ends up on the plate, `cost_per_unit` is what one unit costs you, and `waste_percent` is optional: with 10% waste you must buy more than you plate, and the tool charges you for what you buy.

## Examples

Suggested menu price at a 30% food cost, with Malta's 18% VAT:

```bash
$ python3 food_cost_calc.py examples/chicken_shawarma_wrap.json --target 30
Chicken Shawarma Wrap  (10 portion(s))
----------------------------------------------------
Chicken thigh                    1.5 kg       €10.67
Flatbread wraps                   10 pc        €3.50
Garlic sauce                     0.4 kg        €1.68
Pickles and salad                0.8 kg        €2.73
Fries inside wrap                1 kg        €1.80
Foil and packaging                10 pc        €0.80
----------------------------------------------------
Total ingredient cost                        €21.18
Cost per portion                              €2.12

Suggested menu price at 30% food cost:
  ex VAT:        €7.06
  inc 18% VAT:   €8.33
```

Checking a price you already charge:

```bash
$ python3 food_cost_calc.py examples/chicken_shawarma_wrap.json --price 9.50
...
Menu price (ex VAT): €9.50
Food cost: 22.3% of the selling price
Gross profit per portion before labour and overheads: €7.38
```

Other VAT rates or none at all: `--vat 5`, `--vat 0`. Other currencies for display: `--currency GBP`.

## Features

- Per-ingredient waste allowance, so prep loss is costed honestly
- Cost per portion for batch recipes of any size
- Food-cost percentage of an existing menu price, plus gross profit per portion
- Suggested price from a target food-cost percentage, ex VAT and VAT-inclusive
- VAT rate configurable (Malta 18% by default), currency symbol configurable

## Tests

```bash
python3 -m unittest -v
```

## License

MIT, see [LICENSE](LICENSE). Built by [SMM Ahsan](https://smmahsan.com), a social media agency in Malta.
