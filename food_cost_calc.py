#!/usr/bin/env python3
"""Recipe food-cost calculator for small kitchens and cafes.

Reads a recipe from a JSON file, totals the ingredient cost (including an
optional waste percentage per ingredient), works out the cost per portion,
and either reports the food-cost percentage of a menu price you give it or
suggests a menu price that hits a target food-cost percentage. VAT can be
added on top (Malta's standard 18% by default).

Example:
    python3 food_cost_calc.py examples/chicken_shawarma_wrap.json --target 30
    python3 food_cost_calc.py examples/chicken_shawarma_wrap.json --price 9.50
"""

import argparse
import json
import sys

DEFAULT_VAT_PERCENT = 18.0  # Malta standard rate
DEFAULT_TARGET_PERCENT = 30.0


def ingredient_cost(ingredient: dict) -> float:
    """Cost of one ingredient line, including its waste allowance."""
    qty = float(ingredient["qty"])
    cost_per_unit = float(ingredient["cost_per_unit"])
    waste = float(ingredient.get("waste_percent", 0))
    if qty < 0 or cost_per_unit < 0:
        raise ValueError(f"negative qty or cost in {ingredient!r}")
    if not 0 <= waste < 100:
        raise ValueError(f"waste_percent must be 0 to under 100 in {ingredient!r}")
    # If 10% is wasted in prep, you must buy qty / 0.9 to plate qty.
    return qty * cost_per_unit / (1 - waste / 100)


def recipe_totals(recipe: dict) -> dict:
    """Return total cost, portions, and cost per portion for a recipe."""
    portions = float(recipe.get("portions", 1))
    if portions <= 0:
        raise ValueError("portions must be more than 0")
    lines = []
    for ingredient in recipe.get("ingredients", []):
        lines.append({
            "name": str(ingredient.get("name", "ingredient")),
            "qty": float(ingredient["qty"]),
            "unit": str(ingredient.get("unit", "")),
            "cost": ingredient_cost(ingredient),
        })
    if not lines:
        raise ValueError("recipe has no ingredients")
    total = sum(line["cost"] for line in lines)
    return {
        "name": str(recipe.get("name", "Recipe")),
        "portions": portions,
        "lines": lines,
        "total_cost": total,
        "cost_per_portion": total / portions,
    }


def food_cost_percent(cost_per_portion: float, menu_price_ex_vat: float) -> float:
    """Food cost as a percentage of the selling price (before VAT)."""
    if menu_price_ex_vat <= 0:
        raise ValueError("menu price must be more than 0")
    return cost_per_portion / menu_price_ex_vat * 100


def suggested_price(cost_per_portion: float, target_percent: float,
                    vat_percent: float = DEFAULT_VAT_PERCENT) -> dict:
    """Menu price that makes food cost equal the target percentage."""
    if not 0 < target_percent < 100:
        raise ValueError("target food-cost percent must be between 0 and 100")
    if vat_percent < 0:
        raise ValueError("VAT percent cannot be negative")
    ex_vat = cost_per_portion / (target_percent / 100)
    return {
        "ex_vat": ex_vat,
        "vat_percent": vat_percent,
        "inc_vat": ex_vat * (1 + vat_percent / 100),
    }


def money(amount: float, currency: str = "EUR") -> str:
    symbol = {"EUR": "€", "GBP": "£", "USD": "$"}.get(currency.upper())
    return f"{symbol}{amount:,.2f}" if symbol else f"{amount:,.2f} {currency.upper()}"


def format_report(recipe: dict, price=None, target=DEFAULT_TARGET_PERCENT,
                  vat=DEFAULT_VAT_PERCENT, currency="EUR") -> str:
    totals = recipe_totals(recipe)
    out = [f"{totals['name']}  ({totals['portions']:g} portion(s))", "-" * 52]
    for line in totals["lines"]:
        out.append(
            f"{line['name']:<28} {line['qty']:>7g} {line['unit']:<4} "
            f"{money(line['cost'], currency):>10}"
        )
    out.append("-" * 52)
    out.append(f"{'Total ingredient cost':<40} {money(totals['total_cost'], currency):>10}")
    out.append(f"{'Cost per portion':<40} {money(totals['cost_per_portion'], currency):>10}")
    out.append("")

    if price is not None:
        pct = food_cost_percent(totals["cost_per_portion"], price)
        out.append(f"Menu price (ex VAT): {money(price, currency)}")
        out.append(f"Food cost: {pct:.1f}% of the selling price")
        gross = price - totals["cost_per_portion"]
        out.append(f"Gross profit per portion before labour and overheads: "
                   f"{money(gross, currency)}")
    else:
        suggestion = suggested_price(totals["cost_per_portion"], target, vat)
        out.append(f"Suggested menu price at {target:g}% food cost:")
        out.append(f"  ex VAT:        {money(suggestion['ex_vat'], currency)}")
        if vat:
            out.append(f"  inc {vat:g}% VAT:   {money(suggestion['inc_vat'], currency)}")
    return "\n".join(out)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Work out recipe cost, portion cost, and a menu price."
    )
    parser.add_argument("recipe", help="path to a recipe JSON file")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--price", type=float,
                       help="your menu price ex VAT; reports its food-cost %%")
    group.add_argument("--target", type=float, default=DEFAULT_TARGET_PERCENT,
                       help="target food-cost %% for a suggested price (default: 30)")
    parser.add_argument("--vat", type=float, default=DEFAULT_VAT_PERCENT,
                        help="VAT %% added to the suggested price (default: 18, Malta; use 0 for none)")
    parser.add_argument("--currency", default="EUR",
                        help="currency code for display (default: EUR)")
    args = parser.parse_args(argv)

    try:
        with open(args.recipe, encoding="utf-8") as handle:
            recipe = json.load(handle)
        print(format_report(recipe, price=args.price, target=args.target,
                            vat=args.vat, currency=args.currency))
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
