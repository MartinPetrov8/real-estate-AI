"""
Bulgarian Grocery Product Unit Price Normalization

Parses package sizes from Bulgarian product names (Cyrillic and Latin units)
and calculates normalized unit prices (price per kg / price per liter).
"""

import re
from typing import Optional


# Unit mappings: normalize all variations to standard units
WEIGHT_UNITS = {
    # Cyrillic
    'г': 'g',
    'гр': 'g',
    'грам': 'g',
    'грама': 'g',
    'кг': 'kg',
    'килограм': 'kg',
    'килограма': 'kg',
    # Latin
    'g': 'g',
    'gr': 'g',
    'gram': 'g',
    'grams': 'g',
    'kg': 'kg',
    'kilogram': 'kg',
    'kilograms': 'kg',
}

VOLUME_UNITS = {
    # Cyrillic
    'мл': 'ml',
    'л': 'l',
    'литър': 'l',
    'литра': 'l',
    # Latin
    'ml': 'ml',
    'l': 'l',
    'liter': 'l',
    'litre': 'l',
    'liters': 'l',
    'litres': 'l',
}

# Conversion factors to base units (grams and milliliters)
CONVERSIONS = {
    'g': 1,
    'kg': 1000,
    'ml': 1,
    'l': 1000,
}


def _normalize_unit(unit: str) -> tuple[str, str]:
    """
    Normalize a unit string to standard form.
    Returns (normalized_unit, unit_type) where unit_type is 'weight' or 'volume'.
    """
    unit_lower = unit.lower().strip()
    
    if unit_lower in WEIGHT_UNITS:
        return WEIGHT_UNITS[unit_lower], 'weight'
    elif unit_lower in VOLUME_UNITS:
        return VOLUME_UNITS[unit_lower], 'volume'
    
    return None, None


def _to_base_unit(amount: float, unit: str) -> tuple[float, str]:
    """
    Convert amount to base unit (grams or milliliters).
    Returns (converted_amount, base_unit).
    """
    normalized_unit, unit_type = _normalize_unit(unit)
    
    if normalized_unit is None:
        return None, None
    
    base_amount = amount * CONVERSIONS[normalized_unit]
    base_unit = 'g' if unit_type == 'weight' else 'ml'
    
    return base_amount, base_unit


def parse_quantity(text: str) -> tuple[Optional[float], Optional[str]]:
    """
    Parse quantity from product name/description.
    
    Returns (amount, unit) where:
        - amount is in base units (grams for weight, milliliters for volume)
        - unit is 'g' for weight or 'ml' for volume
        - Returns (None, None) if no quantity found
    
    Handles:
        - Simple quantities: "500г", "1.5кг", "200 g", "1 kg"
        - Volumes: "1л", "500мл", "330 ml", "1.5 L"
        - Multi-packs: "6x330мл", "4x125г", "12 x 500ml"
        - Decimal quantities with comma or dot: "1.5 кг", "1,5 л"
        - Spaces between number and unit
    
    Examples:
        >>> parse_quantity("Мляко 1л")
        (1000, 'ml')
        >>> parse_quantity("Сирене 400г")
        (400, 'g')
        >>> parse_quantity("Бира 6x500мл")
        (3000, 'ml')
    """
    if not text:
        return None, None
    
    # Build unit pattern from all known units (sorted by length descending to match longer first)
    all_units = list(WEIGHT_UNITS.keys()) + list(VOLUME_UNITS.keys())
    all_units_sorted = sorted(all_units, key=len, reverse=True)
    unit_pattern = '|'.join(re.escape(u) for u in all_units_sorted)
    
    # Pattern for multi-pack: NxN unit or N x N unit
    # Examples: "6x500мл", "4 x 125 г", "12x330ml"
    multipack_pattern = rf'(\d+(?:[.,]\d+)?)\s*[xхХX×]\s*(\d+(?:[.,]\d+)?)\s*({unit_pattern})'
    
    # Pattern for simple quantity: N unit
    # Examples: "500г", "1.5 кг", "330 ml"
    simple_pattern = rf'(\d+(?:[.,]\d+)?)\s*({unit_pattern})'
    
    # Try multi-pack pattern first
    match = re.search(multipack_pattern, text, re.IGNORECASE)
    if match:
        count = float(match.group(1).replace(',', '.'))
        amount_per_unit = float(match.group(2).replace(',', '.'))
        unit = match.group(3)
        
        total_amount = count * amount_per_unit
        base_amount, base_unit = _to_base_unit(total_amount, unit)
        
        if base_amount is not None:
            return base_amount, base_unit
    
    # Try simple quantity pattern
    match = re.search(simple_pattern, text, re.IGNORECASE)
    if match:
        amount = float(match.group(1).replace(',', '.'))
        unit = match.group(2)
        
        base_amount, base_unit = _to_base_unit(amount, unit)
        
        if base_amount is not None:
            return base_amount, base_unit
    
    return None, None


def calculate_unit_price(price: float, quantity: float, unit: str) -> dict:
    """
    Calculate normalized unit prices.
    
    Args:
        price: Product price
        quantity: Quantity in base units (grams or milliliters)
        unit: Base unit ('g' for weight, 'ml' for volume)
    
    Returns:
        Dictionary with:
            - price_per_kg: Price per kilogram (if weight unit) or None
            - price_per_liter: Price per liter (if volume unit) or None
    
    Examples:
        >>> calculate_unit_price(5.99, 400, 'g')
        {'price_per_kg': 14.975, 'price_per_liter': None}
        >>> calculate_unit_price(2.49, 1000, 'ml')
        {'price_per_kg': None, 'price_per_liter': 2.49}
    """
    result = {
        'price_per_kg': None,
        'price_per_liter': None,
    }
    
    if quantity is None or quantity <= 0:
        return result
    
    if unit == 'g':
        # Convert price to per-kg (quantity is in grams)
        result['price_per_kg'] = round((price / quantity) * 1000, 4)
    elif unit == 'ml':
        # Convert price to per-liter (quantity is in milliliters)
        result['price_per_liter'] = round((price / quantity) * 1000, 4)
    
    return result


def get_unit_price(product_name: str, price: float) -> dict:
    """
    Convenience function: parse quantity and calculate unit price in one call.
    
    Args:
        product_name: Product name/description containing quantity
        price: Product price
    
    Returns:
        Dictionary with:
            - quantity: Parsed quantity in base units (or None)
            - unit: Base unit ('g' or 'ml') or None
            - price_per_kg: Price per kilogram or None
            - price_per_liter: Price per liter or None
    
    Example:
        >>> get_unit_price("Кашкавал 400г", 5.99)
        {'quantity': 400, 'unit': 'g', 'price_per_kg': 14.975, 'price_per_liter': None}
    """
    quantity, unit = parse_quantity(product_name)
    unit_prices = calculate_unit_price(price, quantity, unit) if quantity else {
        'price_per_kg': None,
        'price_per_liter': None,
    }
    
    return {
        'quantity': quantity,
        'unit': unit,
        **unit_prices,
    }


# =============================================================================
# TESTS
# =============================================================================

def test_parse_quantity():
    """Test quantity parsing with various formats."""
    test_cases = [
        # Simple weights - Cyrillic
        ("Сирене 400г", (400, 'g')),
        ("Сирене 400 г", (400, 'g')),
        ("Захар 1кг", (1000, 'g')),
        ("Захар 1 кг", (1000, 'g')),
        ("Брашно 1.5кг", (1500, 'g')),
        ("Брашно 1,5 кг", (1500, 'g')),
        
        # Simple weights - Latin
        ("Cheese 400g", (400, 'g')),
        ("Cheese 400 g", (400, 'g')),
        ("Sugar 1kg", (1000, 'g')),
        ("Sugar 1 kg", (1000, 'g')),
        ("Flour 1.5 kg", (1500, 'g')),
        
        # Simple volumes - Cyrillic
        ("Мляко 1л", (1000, 'ml')),
        ("Мляко 1 л", (1000, 'ml')),
        ("Сок 500мл", (500, 'ml')),
        ("Сок 500 мл", (500, 'ml')),
        ("Олио 1.5л", (1500, 'ml')),
        ("Олио 1,5 л", (1500, 'ml')),
        
        # Simple volumes - Latin
        ("Milk 1L", (1000, 'ml')),
        ("Milk 1 l", (1000, 'ml')),
        ("Juice 500ml", (500, 'ml')),
        ("Juice 500 ml", (500, 'ml')),
        ("Oil 1.5 L", (1500, 'ml')),
        
        # Multi-packs - Cyrillic
        ("Бира 6x500мл", (3000, 'ml')),
        ("Бира 6 x 500 мл", (3000, 'ml')),
        ("Кисело мляко 4x400г", (1600, 'g')),
        ("Кисело мляко 4 x 400 г", (1600, 'g')),
        
        # Multi-packs - Latin
        ("Beer 6x500ml", (3000, 'ml')),
        ("Beer 6 x 500 ml", (3000, 'ml')),
        ("Yogurt 4x125g", (500, 'g')),
        ("Yogurt 4 x 125 g", (500, 'g')),
        
        # Multi-packs with Cyrillic 'х'
        ("Бира 6х500мл", (3000, 'ml')),
        
        # Edge cases
        ("Продукт без количество", (None, None)),
        ("", (None, None)),
        ("Product 0.5л", (500, 'ml')),
        ("Продукт 0,33 л", (330, 'ml')),
    ]
    
    print("Testing parse_quantity()...")
    passed = 0
    failed = 0
    
    for text, expected in test_cases:
        result = parse_quantity(text)
        if result == expected:
            passed += 1
            print(f"  ✓ '{text}' → {result}")
        else:
            failed += 1
            print(f"  ✗ '{text}' → {result} (expected {expected})")
    
    print(f"\nparse_quantity: {passed}/{len(test_cases)} passed\n")
    return failed == 0


def test_calculate_unit_price():
    """Test unit price calculations."""
    test_cases = [
        # (price, quantity, unit, expected_price_per_kg, expected_price_per_liter)
        (5.99, 400, 'g', 14.975, None),      # 5.99 / 400 * 1000 = 14.975
        (2.49, 1000, 'ml', None, 2.49),       # 2.49 / 1000 * 1000 = 2.49
        (2.19, 1000, 'g', 2.19, None),        # 2.19 / 1000 * 1000 = 2.19
        (4.49, 1500, 'ml', None, 2.9933),     # 4.49 / 1500 * 1000 ≈ 2.9933
        (7.99, 3000, 'ml', None, 2.6633),     # 7.99 / 3000 * 1000 ≈ 2.6633
        (3.99, 1600, 'g', 2.4938, None),      # 3.99 / 1600 * 1000 ≈ 2.4938
    ]
    
    print("Testing calculate_unit_price()...")
    passed = 0
    failed = 0
    
    for price, quantity, unit, exp_kg, exp_liter in test_cases:
        result = calculate_unit_price(price, quantity, unit)
        
        # Check with small tolerance for floating point
        kg_ok = (result['price_per_kg'] == exp_kg) or \
                (result['price_per_kg'] is not None and exp_kg is not None and 
                 abs(result['price_per_kg'] - exp_kg) < 0.001)
        liter_ok = (result['price_per_liter'] == exp_liter) or \
                   (result['price_per_liter'] is not None and exp_liter is not None and 
                    abs(result['price_per_liter'] - exp_liter) < 0.001)
        
        if kg_ok and liter_ok:
            passed += 1
            print(f"  ✓ ({price}, {quantity}, '{unit}') → kg:{result['price_per_kg']}, l:{result['price_per_liter']}")
        else:
            failed += 1
            print(f"  ✗ ({price}, {quantity}, '{unit}') → kg:{result['price_per_kg']}, l:{result['price_per_liter']} "
                  f"(expected kg:{exp_kg}, l:{exp_liter})")
    
    print(f"\ncalculate_unit_price: {passed}/{len(test_cases)} passed\n")
    return failed == 0


def test_integration():
    """Integration tests from the requirements."""
    test_cases = [
        ("Прясно мляко 1л", 2.49, None, 2.49),           # → price_per_liter: 2.49
        ("Кашкавал 400г", 5.99, 14.975, None),            # → price_per_kg: 14.975
        ("Бира Загорка 6x500мл", 7.99, None, 2.6633),     # → price_per_liter: ≈2.66
        ("Кисело мляко 4x400г", 3.99, 2.4938, None),      # → price_per_kg: ≈2.49
        ("Олио 1.5 L", 4.49, None, 2.9933),               # → price_per_liter: ≈2.99
        ("Захар 1 кг", 2.19, 2.19, None),                 # → price_per_kg: 2.19
    ]
    
    print("Testing integration (full workflow)...")
    passed = 0
    failed = 0
    
    for name, price, exp_kg, exp_liter in test_cases:
        result = get_unit_price(name, price)
        
        # Check with tolerance
        kg_ok = (result['price_per_kg'] == exp_kg) or \
                (result['price_per_kg'] is not None and exp_kg is not None and 
                 abs(result['price_per_kg'] - exp_kg) < 0.01)
        liter_ok = (result['price_per_liter'] == exp_liter) or \
                   (result['price_per_liter'] is not None and exp_liter is not None and 
                    abs(result['price_per_liter'] - exp_liter) < 0.01)
        
        if kg_ok and liter_ok:
            passed += 1
            status = "✓"
        else:
            failed += 1
            status = "✗"
        
        print(f"  {status} '{name}' @ {price} лв")
        print(f"      quantity: {result['quantity']} {result['unit']}")
        if result['price_per_kg']:
            print(f"      price_per_kg: {result['price_per_kg']:.2f} лв")
        if result['price_per_liter']:
            print(f"      price_per_liter: {result['price_per_liter']:.2f} лв")
    
    print(f"\nintegration: {passed}/{len(test_cases)} passed\n")
    return failed == 0


def run_all_tests():
    """Run all tests and report results."""
    print("=" * 60)
    print("Bulgarian Unit Price Normalization - Test Suite")
    print("=" * 60 + "\n")
    
    results = [
        test_parse_quantity(),
        test_calculate_unit_price(),
        test_integration(),
    ]
    
    print("=" * 60)
    if all(results):
        print("ALL TESTS PASSED ✓")
    else:
        print("SOME TESTS FAILED ✗")
    print("=" * 60)
    
    return all(results)


if __name__ == "__main__":
    run_all_tests()
