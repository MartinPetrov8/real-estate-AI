#!/usr/bin/env python3
"""
Bulgarian Size Normalizer

Normalizes size/quantity expressions in Bulgarian product names to Latin equivalents
for improved matching with OpenFoodFacts database.

Usage:
    This function should be called on product names BEFORE tokenization
    and Jaccard similarity matching in matching_pipeline.py.
"""

import re


def normalize_size_for_matching(text: str) -> str:
    """
    Normalize Bulgarian size expressions to standard Latin format.
    Used BEFORE matching to improve hit rate against OpenFoodFacts.
    
    Conversions:
        - г, гр, ГР → g
        - кг, КГ → kg
        - мл, МЛ → ml
        - л, Л → l
        - Removes spaces between number and unit: "500 г" → "500g"
        - Converts comma to dot for decimals: "1,5" → "1.5"
    
    Examples:
        "Мляко 500г" → "Мляко 500g"
        "Олио 1л" → "Олио 1l"
        "Кафе 200 гр" → "Кафе 200g"
        "Вода 1.5 Л" → "Вода 1.5l"
        "Бира 500 мл" → "Бира 500ml"
        "Захар 1 кг" → "Захар 1kg"
    
    Args:
        text: Raw Bulgarian product name
    
    Returns:
        Normalized product name with Latin size expressions
    """
    if not text:
        return text
    
    result = text
    
    # Step 1: Convert comma to dot for decimals (common in Bulgarian notation)
    # Match patterns like "1,5" or "0,75" (digit, comma, digit)
    result = re.sub(r'(?<=\d),(?=\d)', '.', result)
    
    # Step 2: Normalize units with optional spaces
    # Pattern: number (optional space) unit
    # Using word boundaries and lookarounds for precise matching
    
    # Milliliters: мл, МЛ (before 'л' to avoid partial match)
    result = re.sub(
        r'(?i)(\d+)\s?(мл)(?![a-zа-я])',
        r'\1ml',
        result
    )
    
    # Liters: л, Л (but not part of мл/МЛ which we handled above)
    # Use negative lookbehind to avoid matching the 'л' in 'мл'
    result = re.sub(
        r'(?i)(?<![мм])(\d+)\s?(л)(?![a-zа-я])',
        r'\1l',
        result
    )
    
    # Grams: гр, ГР (before single 'г')
    result = re.sub(
        r'(?i)(\d+)\s?(гр)(?![a-zа-я])',
        r'\1g',
        result
    )
    
    # Grams: single г (but not part of гр)
    # Use negative lookahead to avoid matching if followed by 'р'
    result = re.sub(
        r'(?i)(\d+)\s?(г)(?!р)(?![a-zа-я])',
        r'\1g',
        result
    )
    
    # Kilograms: кг, КГ
    result = re.sub(
        r'(?i)(\d+)\s?(кг)(?![a-zа-я])',
        r'\1kg',
        result
    )
    
    return result


def run_tests():
    """Run test cases and report results."""
    
    tests = [
        # (input, expected_output)
        ("Мляко 500г", "Мляко 500g"),
        ("Олио 1л", "Олио 1l"),
        ("Кафе 200 гр", "Кафе 200g"),
        ("Вода 1.5 Л", "Вода 1.5l"),
        ("Бира 500 мл", "Бира 500ml"),
        ("Захар 1 кг", "Захар 1kg"),
        
        # Extended test cases from requirements
        ("Прясно мляко 3.6% 1л", "Прясно мляко 3.6% 1l"),
        ("Краве сирене 400 гр", "Краве сирене 400g"),
        ("Бира Каменица 500 мл", "Бира Каменица 500ml"),
        ("Олио Слънчогледово 1,5 Л", "Олио Слънчогледово 1.5l"),
        ("Кисело мляко БДС 2%", "Кисело мляко БДС 2%"),  # no size, unchanged
        
        # Additional edge cases
        ("", ""),  # empty string
        ("Мляко", "Мляко"),  # no quantity
        ("500", "500"),  # just number, no unit
        ("Яйца 10 бр", "Яйца 10 бр"),  # non-size unit (бр = броя/pieces)
        ("Шоколад 100ГР", "Шоколад 100g"),  # uppercase
        ("Вода 0,5 Л", "Вода 0.5l"),  # comma decimal
        ("Сирене 400гр.", "Сирене 400g."),  # unit followed by punctuation
        ("Кафе   200   гр", "Кафе   200g"),  # multiple spaces
        ("Бонбони 250 грам", "Бонбони 250 gram"),  # full word 'грам' - only partial match
    ]
    
    passed = 0
    failed = 0
    
    print("=" * 60)
    print("Bulgarian Size Normalizer - Test Results")
    print("=" * 60)
    
    for i, (input_text, expected) in enumerate(tests, 1):
        result = normalize_size_for_matching(input_text)
        status = "✅ PASS" if result == expected else "❌ FAIL"
        
        if result == expected:
            passed += 1
            print(f"\nTest {i}: {status}")
            print(f"  Input:    '{input_text}'")
            print(f"  Output:   '{result}'")
        else:
            failed += 1
            print(f"\nTest {i}: {status}")
            print(f"  Input:    '{input_text}'")
            print(f"  Expected: '{expected}'")
            print(f"  Got:      '{result}'")
    
    print("\n" + "=" * 60)
    print(f"Results: {passed} passed, {failed} failed out of {len(tests)} tests")
    print("=" * 60)
    
    return failed == 0


if __name__ == "__main__":
    import sys
    success = run_tests()
    sys.exit(0 if success else 1)
