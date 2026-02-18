"""
Quantity-aware product matching for PromoBG
Fixes the false match problem (50ml whisky matched to 700ml bottle)

Add this to your existing matcher or replace the matching logic.
"""

import re
from typing import Optional, Tuple, Dict, List
from dataclasses import dataclass


@dataclass
class QuantityInfo:
    """Extracted quantity information from product name"""
    value: float
    unit: str  # normalized: 'ml', 'l', 'g', 'kg', 'бр' (pieces)
    original: str  # original match string
    
    def to_base_unit(self) -> Tuple[float, str]:
        """Convert to base unit (ml for liquids, g for weight)"""
        if self.unit == 'l':
            return self.value * 1000, 'ml'
        if self.unit == 'kg':
            return self.value * 1000, 'g'
        return self.value, self.unit
    
    def is_compatible(self, other: 'QuantityInfo', tolerance: float = 0.25) -> bool:
        """Check if two quantities are compatible (same unit type, similar amount)"""
        base_self = self.to_base_unit()
        base_other = other.to_base_unit()
        
        # Must be same unit type
        if base_self[1] != base_other[1]:
            return False
        
        # Check if within tolerance (default 25%)
        if base_self[0] == 0 or base_other[0] == 0:
            return False
            
        ratio = base_self[0] / base_other[0]
        return (1 - tolerance) <= ratio <= (1 + tolerance)


# Patterns for quantity extraction (Bulgarian + common formats)
QUANTITY_PATTERNS = [
    # Pack patterns FIRST (more specific, must match before single units)
    (r'(\d+)\s*[xх]\s*(\d+(?:[.,]\d+)?)\s*(?:мл|ml)', 'ml'),  # "6x330ml" -> 1980ml
    (r'(\d+)\s*[xх]\s*(\d+(?:[.,]\d+)?)\s*(?:гр?|g)', 'g'),   # "6x125g" -> 750g
    (r'(\d+)\s*[xх]\s*(\d+(?:[.,]\d+)?)\s*(?:л|l)', 'l'),     # "2x1.5l" -> 3l
    
    # Volume patterns
    (r'(\d+(?:[.,]\d+)?)\s*(?:мл|ml)', 'ml'),
    (r'(\d+(?:[.,]\d+)?)\s*(?:л|l|L)(?:\s|$|[^a-zA-Zа-яА-Я])', 'l'),
    (r'(\d+(?:[.,]\d+)?)\s*(?:cl|сл)', 'ml', 10),  # centiliters -> ml (multiply by 10)
    
    # Weight patterns  
    (r'(\d+(?:[.,]\d+)?)\s*(?:гр?|g)(?:\s|$|[^a-zA-Zа-яА-Я])', 'g'),
    (r'(\d+(?:[.,]\d+)?)\s*(?:кг|kg)', 'kg'),
    
    # Piece patterns
    (r'(\d+)\s*(?:бр|бройки|pcs|шт)', 'бр'),
]


def extract_quantity(name: str) -> Optional[QuantityInfo]:
    """
    Extract quantity from product name.
    
    Examples:
        "Bacardi 700ml" -> QuantityInfo(700, 'ml', '700ml')
        "Мляко 1л" -> QuantityInfo(1, 'l', '1л')
        "Кисело мляко 400г" -> QuantityInfo(400, 'g', '400г')
        "Бира 6x330ml" -> QuantityInfo(1980, 'ml', '6x330ml')
    """
    name_lower = name.lower()
    
    for pattern_tuple in QUANTITY_PATTERNS:
        if len(pattern_tuple) == 3:
            pattern, unit, multiplier = pattern_tuple
        else:
            pattern, unit = pattern_tuple
            multiplier = 1
            
        match = re.search(pattern, name_lower)
        if match:
            groups = match.groups()
            
            # Handle "NxM" format (e.g., "6x330ml")
            if len(groups) == 2:
                count = float(groups[0].replace(',', '.'))
                amount = float(groups[1].replace(',', '.'))
                value = count * amount * multiplier
            else:
                value = float(groups[0].replace(',', '.')) * multiplier
                
            return QuantityInfo(
                value=value,
                unit=unit,
                original=match.group(0)
            )
    
    return None


def calculate_unit_price(price: float, quantity: QuantityInfo) -> Optional[float]:
    """Calculate price per base unit (per ml or per g)"""
    if not quantity or quantity.value == 0:
        return None
    
    base_value, base_unit = quantity.to_base_unit()
    return price / base_value


def validate_match(
    product1: Dict,
    product2: Dict,
    quantity_tolerance: float = 0.25,
    price_ratio_max: float = 3.0
) -> Tuple[bool, str]:
    """
    Validate if two products should be matched.
    
    Returns:
        (is_valid, reason)
    """
    name1 = product1.get('name', '')
    name2 = product2.get('name', '')
    price1 = product1.get('price', 0)
    price2 = product2.get('price', 0)
    
    qty1 = extract_quantity(name1)
    qty2 = extract_quantity(name2)
    
    # Case 1: Both have quantities - must be compatible
    if qty1 and qty2:
        if not qty1.is_compatible(qty2, tolerance=quantity_tolerance):
            return False, f"Quantity mismatch: {qty1.original} vs {qty2.original}"
    
    # Case 2: One has quantity, other doesn't - flag for review
    elif qty1 or qty2:
        # Be stricter: if prices differ significantly, likely different products
        if price1 > 0 and price2 > 0:
            ratio = max(price1, price2) / min(price1, price2)
            if ratio > price_ratio_max:
                qty_str = (qty1 or qty2).original
                return False, f"Price ratio {ratio:.1f}x with partial quantity ({qty_str})"
    
    # Case 3: Neither has quantity - use price ratio as sanity check
    else:
        if price1 > 0 and price2 > 0:
            ratio = max(price1, price2) / min(price1, price2)
            if ratio > price_ratio_max:
                return False, f"Extreme price ratio {ratio:.1f}x without quantities"
    
    return True, "OK"


def filter_matches(matches: List[Dict], products_by_id: Dict) -> List[Dict]:
    """
    Filter existing matches to remove invalid ones.
    
    Args:
        matches: List of match dicts with 'product_id_1', 'product_id_2'
        products_by_id: Dict mapping product_id to product dict
        
    Returns:
        Filtered list of valid matches
    """
    valid_matches = []
    rejected = []
    
    for match in matches:
        p1 = products_by_id.get(match['product_id_1'])
        p2 = products_by_id.get(match['product_id_2'])
        
        if not p1 or not p2:
            continue
            
        is_valid, reason = validate_match(p1, p2)
        
        if is_valid:
            valid_matches.append(match)
        else:
            rejected.append({
                'match': match,
                'product1': p1.get('name'),
                'product2': p2.get('name'),
                'reason': reason
            })
    
    # Log rejected matches
    if rejected:
        print(f"\n⚠️  Rejected {len(rejected)} invalid matches:")
        for r in rejected[:10]:  # Show first 10
            print(f"  ❌ {r['product1'][:40]} <-> {r['product2'][:40]}")
            print(f"     Reason: {r['reason']}")
        if len(rejected) > 10:
            print(f"  ... and {len(rejected) - 10} more")
    
    return valid_matches


# =============================================================================
# Integration with existing matcher
# =============================================================================

def enhanced_match_score(
    product1: Dict,
    product2: Dict,
    base_score: float,
    config: Dict
) -> float:
    """
    Adjust match score based on quantity compatibility.
    Call this after your existing token similarity calculation.
    
    Args:
        product1, product2: Product dicts with 'name', 'price'
        base_score: Original similarity score (0-1)
        config: Matching config dict
        
    Returns:
        Adjusted score (0-1), or 0 if match should be rejected
    """
    is_valid, reason = validate_match(product1, product2)
    
    if not is_valid:
        return 0.0  # Reject match
    
    # Bonus for matching quantities
    qty1 = extract_quantity(product1.get('name', ''))
    qty2 = extract_quantity(product2.get('name', ''))
    
    if qty1 and qty2 and qty1.is_compatible(qty2, tolerance=0.1):
        # Tight match (within 10%) - boost score
        base_score = min(1.0, base_score + 0.15)
    
    return base_score


# =============================================================================
# Test cases
# =============================================================================

if __name__ == "__main__":
    print("Testing quantity extraction...")
    
    test_cases = [
        ("Bacardi Whisky 700ml", 700, 'ml'),
        ("Bacardi Whisky 50ml", 50, 'ml'),
        ("Мляко прясно 1л", 1, 'l'),
        ("Кисело мляко 400г", 400, 'g'),
        ("Сирене 1кг", 1, 'kg'),
        ("Бира Каменица 6x330ml", 1980, 'ml'),
        ("Яйца 10 бр", 10, 'бр'),
        ("Вода 1.5L", 1.5, 'l'),
        ("Шоколад 100 g", 100, 'g'),
    ]
    
    for name, expected_value, expected_unit in test_cases:
        result = extract_quantity(name)
        if result:
            status = "✅" if (result.value == expected_value and result.unit == expected_unit) else "❌"
            print(f"{status} '{name}' -> {result.value} {result.unit}")
        else:
            print(f"❌ '{name}' -> No match (expected {expected_value} {expected_unit})")
    
    print("\nTesting match validation...")
    
    # Should REJECT: different sizes
    p1 = {'name': 'Bacardi Whisky 50ml', 'price': 2.29}
    p2 = {'name': 'Bacardi Whisky 700ml', 'price': 24.98}
    valid, reason = validate_match(p1, p2)
    print(f"{'✅' if not valid else '❌'} 50ml vs 700ml whisky: valid={valid}, {reason}")
    
    # Should ACCEPT: same size
    p1 = {'name': 'Бисквити 200г', 'price': 2.99}
    p2 = {'name': 'Бисквити Макси 200g', 'price': 2.99}
    valid, reason = validate_match(p1, p2)
    print(f"{'✅' if valid else '❌'} Same size biscuits: valid={valid}, {reason}")
    
    # Should ACCEPT: similar size (within tolerance)
    p1 = {'name': 'Мляко 1л', 'price': 1.50}
    p2 = {'name': 'Мляко 900ml', 'price': 1.40}
    valid, reason = validate_match(p1, p2)
    print(f"{'✅' if valid else '❌'} 1L vs 900ml milk: valid={valid}, {reason}")
