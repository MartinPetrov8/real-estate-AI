"""
Brand Extraction for PromoBG
============================
Extract brand names from product titles using dictionary + pattern matching.
"""

import re
from typing import Optional, Dict, Set


# Brand database with categories
KNOWN_BRANDS: Dict[str, Set[str]] = {
    # Premium international brands
    'premium': {
        'Coca-Cola', 'Coca Cola', 'Pepsi', 'Fanta', 'Sprite', '7UP',
        'Nestlé', 'Nestle', 'Nescafé', 'Nescafe', 'Maggi', 'Nesquik',
        'Danone', 'Activia', 'Actimel',
        'Milka', 'Oreo', 'Toblerone', 'Cadbury',
        'Ferrero', 'Ferrero Rocher', 'Nutella', 'Kinder', 'Raffaello',
        'Lindt', 'Ritter Sport',
        'Lavazza', 'Illy', 'Jacobs', 'Tchibo', 'Nespresso',
        'Heinz', 'Hellmann', "Hellmann's",
        'Barilla', 'Panzani', 'Buitoni',
        'Knorr', 'Unilever',
        'Pringles', 'Doritos', "Lay's", 'Lays',
        'Red Bull', 'Monster', 'Burn',
        'Haribo', 'Mentos', 'Orbit', 'Tic Tac',
        'Palmolive', 'Colgate', 'Oral-B', 'Sensodyne',
        'Nivea', 'Dove', 'Head & Shoulders', 'Pantene', "L'Oreal", 'Garnier',
        'Finish', 'Fairy', 'Ariel', 'Persil', 'Lenor',
        'Pampers', 'Huggies',
        'Gillette', 'Venus', 'Braun',
        'Smirnoff', 'Absolut', 'Johnnie Walker', 'Jack Daniel', 'Jameson',
        'Heineken', 'Carlsberg', 'Stella Artois', 'Corona', 'Budweiser',
    },
    
    # Bulgarian national brands
    'national': {
        'Верея', 'Vereia',
        'Елена', 'Elena',
        'Olympus', 'Олимпус',
        'Калиакра', 'Kaliakra',
        'Престиж', 'Prestige',
        'Арома', 'Aroma',
        'Деликатес Житница', 'Деликатес',
        'Тандем', 'Tandem',
        'Перелик', 'Perelik',
        'Маджаров', 'Madjarov',
        'Българска Ферма',
        'Родопско', 'Родопа',
        'Чудни', 'Chudni',
        'Меркурий', 'Mercury',
        'Дерони', 'Deroni',
        'Загорка', 'Zagorka',
        'Каменица', 'Kamenitza',
        'Пиринско', 'Pirinsko',
        'Шуменско', 'Shumensko',
    },
    
    # Kaufland house brands
    'house_kaufland': {
        'K-Classic', 'K Classic',
        'K-Bio', 'K Bio',
        'K-Purland',
        'K-take it veggie',
        'Exquisit',
        'Bevola',
        'BRIO',
        "LIV&BO", 'Liv&Bo', 'LivBo',
        'OYANDA',
        'Parkside', 'PARKSIDE',
        'Kotanyi',  # Not house but heavily sold at Kaufland
    },
    
    # Lidl house brands
    'house_lidl': {
        'Pilos',
        'Milbona',
        'Solevita',
        'Freeway',
        'Cien', 'Cien Men',
        'Silvercrest', 'SILVERCREST',
        'Parkside', 'PARKSIDE',
        'Esmara', 'Esmara Men',
        'Livarno', 'LIVARNO',
        'Lupilu',
        'CRIVIT', 'Crivit',
        'Tronic',
        'Favorina',
        'Deluxe',
        'W5',
        'Dentalux',
        'Formil',
    },
    
    # Billa house brands
    'house_billa': {
        'Clever',
        'S-Budget', 'S Budget',
        'BILLA', 'Billa',
        'BILLA Premium', 'Billa Premium',
        'La Provincia',
        'Cammino D\'oro', "Cammino D'oro",
    },
    
    # Additional common brands
    'other': {
        'Hochland', 'HOCHLAND',
        'Philadelphia',
        'President', 'Président',
        'Bonduelle',
        'Iglo',
        'Dr. Oetker', 'Dr Oetker',
        'Knorr',
        'Schweppes',
        'Lipton',
        'Ahmad', 'Ahmad Tea',
        'Twinings',
        'Born Winner',
        'Nucrema',
        'Jogobella',
        'Paulaner',
        'William Peel',
        'Роден край',
        'Мираж',
        'Златна Добруджа',
        'Ека', 'EKA',
        'ЕКО МЕС', 'Еко Мес',
        'КФМ',
    }
}

# Flatten for quick lookup
ALL_BRANDS: Set[str] = set()
for brands in KNOWN_BRANDS.values():
    ALL_BRANDS.update(brands)


# Promotional prefixes to strip (store-specific)
PROMO_PREFIXES = {
    'billa': [
        r'^King оферта\s*[-–—]\s*',
        r'^Само с Billa (?:Card|App)\s*[-–—]\s*',
        r'^Супер цена\s*[-–—]\s*',
        r'^Сега в Billa\s*[-–—]\s*',
        r'^Онлайн оферта\s*[-–—]\s*',
        r'^Гранде уикенд\s*[-–—]\s*',
    ],
    'lidl': [
        r'^\s*\|\s*LIDL\s*$',
        r'\s*\|\s*LIDL\s*',
    ],
    'kaufland': [
        r'^Kaufland\s+',
        r'^K-\s*',
    ],
}

# Patterns for extracting brand from product name
BRAND_PATTERNS = [
    # Brand at start: "Milka Шоколад 100г"
    r'^([A-ZА-Я][a-zA-Zа-яА-Я\'\-&]+(?:\s+[A-ZА-Я][a-zA-Zа-яА-Я\'\-]+)?)\s+',
    # Brand with possessive: "Ferrero Rocher Бонбони"
    r'^([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)?)\s+[А-Я]',
]


class BrandExtractor:
    """Extract brand names from product titles."""
    
    def __init__(self, additional_brands: Set[str] = None):
        """Initialize with optional additional brands."""
        self.brands = ALL_BRANDS.copy()
        if additional_brands:
            self.brands.update(additional_brands)
        
        # Sort by length (longest first) for greedy matching
        self.brands_sorted = sorted(self.brands, key=len, reverse=True)
    
    def clean_name(self, name: str, store: str) -> str:
        """Remove promotional prefixes from product name."""
        cleaned = name.strip()
        
        if store in PROMO_PREFIXES:
            for prefix_pattern in PROMO_PREFIXES[store]:
                cleaned = re.sub(prefix_pattern, '', cleaned, flags=re.IGNORECASE)
        
        return cleaned.strip()
    
    def extract_brand(self, name: str, store: str = None) -> Optional[str]:
        """
        Extract brand from product name.
        
        Returns the canonical brand name if found, None otherwise.
        """
        # Clean the name first
        if store:
            name = self.clean_name(name, store)
        
        # Try dictionary matching (case-insensitive)
        name_lower = name.lower()
        for brand in self.brands_sorted:
            brand_lower = brand.lower()
            # Word boundary match
            pattern = r'\b' + re.escape(brand_lower) + r'\b'
            if re.search(pattern, name_lower):
                return brand  # Return canonical case
        
        # Try pattern matching for unknown brands
        for pattern in BRAND_PATTERNS:
            match = re.match(pattern, name)
            if match:
                potential_brand = match.group(1).strip()
                # Validate: should be capitalized, not common words
                if self._is_valid_brand(potential_brand):
                    return potential_brand
        
        return None
    
    def _is_valid_brand(self, text: str) -> bool:
        """Check if extracted text looks like a valid brand."""
        if len(text) < 2 or len(text) > 50:
            return False
        
        # Exclude common non-brand words
        common_words = {
            'шоколад', 'мляко', 'кисело', 'прясно', 'пълномаслено',
            'бисквити', 'вафли', 'бонбони', 'кафе', 'чай',
            'различни', 'видове', 'вкусове', 'избрани',
            'свежа', 'свежо', 'пресен', 'нов', 'нова',
            'промо', 'promo', 'оферта', 'супер', 'king',
        }
        
        if text.lower() in common_words:
            return False
        
        # Should start with capital letter
        if not text[0].isupper():
            return False
        
        return True
    
    def get_brand_tier(self, brand: str) -> Optional[str]:
        """Get the tier of a brand."""
        if not brand:
            return None
        
        brand_lower = brand.lower()
        
        for tier, brands in KNOWN_BRANDS.items():
            for b in brands:
                if b.lower() == brand_lower:
                    return tier
        
        return 'unknown'


# Singleton instance
_extractor = None


def get_extractor() -> BrandExtractor:
    """Get the singleton brand extractor instance."""
    global _extractor
    if _extractor is None:
        _extractor = BrandExtractor()
    return _extractor


def extract_brand(name: str, store: str = None) -> Optional[str]:
    """Convenience function to extract brand from product name."""
    return get_extractor().extract_brand(name, store)


def clean_product_name(name: str, store: str) -> str:
    """Convenience function to clean product name."""
    return get_extractor().clean_name(name, store)
