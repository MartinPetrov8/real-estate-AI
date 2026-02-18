"""
Quantity and Unit Parser for PromoBG
====================================
Extract quantity and unit from product names.
"""

import re
from typing import Optional, Tuple
from dataclasses import dataclass


@dataclass
class ParsedQuantity:
    """Parsed quantity information."""
    value: float
    unit: str
    normalized_unit: str  # ml, g, or бр
    base_value: float     # Value in base units (ml or g)
    original_text: str    # Original matched text


# Unit normalization mapping
UNIT_ALIASES = {
    # Volume
    'ml': 'ml', 'мл': 'ml',
    'l': 'l', 'л': 'l', 'liter': 'l', 'litre': 'l', 'литра': 'l', 'литър': 'l',
    'cl': 'cl', 'сл': 'cl',
    
    # Weight
    'g': 'g', 'г': 'g', 'гр': 'g', 'gram': 'g', 'грам': 'g', 'грама': 'g',
    'kg': 'kg', 'кг': 'kg', 'kilogram': 'kg', 'килограм': 'kg',
    'mg': 'mg', 'мг': 'mg',
    
    # Count
    'бр': 'бр', 'бр.': 'бр', 'броя': 'бр', 'брой': 'бр',
    'pk': 'бр', 'pack': 'бр', 'пак': 'бр', 'пакет': 'бр',
    'x': 'бр',  # "6 x 100ml"
    'шт': 'бр',
    'опаковка': 'бр', 'оп': 'бр', 'оп.': 'бр',
}

# Conversion to base units (ml or g)
UNIT_TO_BASE = {
    # Volume → ml
    'ml': 1,
    'cl': 10,
    'l': 1000,
    
    # Weight → g
    'mg': 0.001,
    'g': 1,
    'kg': 1000,
    
    # Count (no conversion)
    'бр': None,
}


class QuantityParser:
    """Parse quantity and unit from product text."""
    
    def __init__(self):
        # Patterns for quantity extraction (ordered by specificity)
        self.patterns = [
            # "2 x 1,5 l" or "2x1.5l" (multipack)
            (r'(\d+)\s*[xх×]\s*(\d+(?:[.,]\d+)?)\s*(ml|мл|l|л|g|г|kg|кг)', self._parse_multipack),
            
            # "1,5 л" or "500 мл" or "100g"
            (r'(\d+(?:[.,]\d+)?)\s*(ml|мл|l|л|cl|сл|g|г|гр|kg|кг|mg|мг|бр|броя)', self._parse_simple),
            
            # "500" followed by unit on next word
            (r'(\d+(?:[.,]\d+)?)\s+(ml|мл|l|л|g|г|кг|бр)', self._parse_simple),
            
            # "0,5 литра" or "1 килограм"
            (r'(\d+(?:[.,]\d+)?)\s*(литра?|литър|килограм|грама?)', self._parse_long_unit),
            
            # "XXX г" pattern (weight in grams)
            (r'(\d{2,4})\s*г\b', self._parse_grams),
            
            # "X бр." or "X броя"
            (r'(\d+)\s*(бр\.?|броя|брой)', self._parse_count),
        ]
    
    def parse(self, text: str) -> Optional[ParsedQuantity]:
        """
        Parse quantity from text.
        
        Args:
            text: Product name or description
            
        Returns:
            ParsedQuantity or None if no quantity found
        """
        text_lower = text.lower()
        
        for pattern, handler in self.patterns:
            match = re.search(pattern, text_lower)
            if match:
                result = handler(match)
                if result:
                    return result
        
        return None
    
    def _parse_simple(self, match: re.Match) -> Optional[ParsedQuantity]:
        """Parse simple "500 мл" pattern."""
        value_str = match.group(1).replace(',', '.')
        unit_raw = match.group(2).lower()
        
        value = float(value_str)
        unit = UNIT_ALIASES.get(unit_raw, unit_raw)
        
        base_multiplier = UNIT_TO_BASE.get(unit)
        base_value = value * base_multiplier if base_multiplier else value
        
        # Determine normalized unit type
        if unit in ('ml', 'cl', 'l'):
            normalized = 'ml'
        elif unit in ('mg', 'g', 'kg'):
            normalized = 'g'
        else:
            normalized = 'бр'
        
        return ParsedQuantity(
            value=value,
            unit=unit,
            normalized_unit=normalized,
            base_value=base_value,
            original_text=match.group(0)
        )
    
    def _parse_multipack(self, match: re.Match) -> Optional[ParsedQuantity]:
        """Parse multipack "2 x 1,5 л" pattern."""
        count = int(match.group(1))
        value_str = match.group(2).replace(',', '.')
        unit_raw = match.group(3).lower()
        
        single_value = float(value_str)
        total_value = count * single_value
        
        unit = UNIT_ALIASES.get(unit_raw, unit_raw)
        base_multiplier = UNIT_TO_BASE.get(unit)
        base_value = total_value * base_multiplier if base_multiplier else total_value
        
        if unit in ('ml', 'cl', 'l'):
            normalized = 'ml'
        elif unit in ('mg', 'g', 'kg'):
            normalized = 'g'
        else:
            normalized = 'бр'
        
        return ParsedQuantity(
            value=total_value,
            unit=unit,
            normalized_unit=normalized,
            base_value=base_value,
            original_text=match.group(0)
        )
    
    def _parse_long_unit(self, match: re.Match) -> Optional[ParsedQuantity]:
        """Parse long unit names like "литра", "килограм"."""
        value_str = match.group(1).replace(',', '.')
        unit_raw = match.group(2).lower()
        
        value = float(value_str)
        
        # Map long names
        if 'литр' in unit_raw:
            unit = 'l'
            normalized = 'ml'
            base_value = value * 1000
        elif 'килограм' in unit_raw:
            unit = 'kg'
            normalized = 'g'
            base_value = value * 1000
        elif 'грам' in unit_raw:
            unit = 'g'
            normalized = 'g'
            base_value = value
        else:
            return None
        
        return ParsedQuantity(
            value=value,
            unit=unit,
            normalized_unit=normalized,
            base_value=base_value,
            original_text=match.group(0)
        )
    
    def _parse_grams(self, match: re.Match) -> Optional[ParsedQuantity]:
        """Parse weight in grams like "500 г"."""
        value = float(match.group(1))
        
        return ParsedQuantity(
            value=value,
            unit='g',
            normalized_unit='g',
            base_value=value,
            original_text=match.group(0)
        )
    
    def _parse_count(self, match: re.Match) -> Optional[ParsedQuantity]:
        """Parse count like "6 бр"."""
        value = float(match.group(1))
        
        return ParsedQuantity(
            value=value,
            unit='бр',
            normalized_unit='бр',
            base_value=value,
            original_text=match.group(0)
        )


def strip_html(text: str) -> str:
    """Remove HTML tags from text."""
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', ' ', text)
    # Decode HTML entities
    text = text.replace('&nbsp;', ' ')
    text = text.replace('&ndash;', '-')
    text = text.replace('&mdash;', '-')
    text = text.replace('&euro;', '€')
    text = text.replace('&amp;', '&')
    text = re.sub(r'&[a-z]+;', '', text)
    # Collapse whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    return text


# Singleton instance
_parser = None


def get_parser() -> QuantityParser:
    """Get the singleton parser instance."""
    global _parser
    if _parser is None:
        _parser = QuantityParser()
    return _parser


def parse_quantity(text: str) -> Optional[ParsedQuantity]:
    """Convenience function to parse quantity from text."""
    return get_parser().parse(text)


def extract_quantity_unit(text: str) -> Tuple[Optional[float], Optional[str]]:
    """Extract quantity and unit as a simple tuple."""
    result = parse_quantity(text)
    if result:
        return (result.base_value, result.normalized_unit)
    return (None, None)
