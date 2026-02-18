"""
Standard Product Schema for PromoBG
===================================
All scrapers must produce products conforming to this schema.
"""

from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime
import re


@dataclass
class StandardProduct:
    """Standard product schema for cross-store matching."""
    
    # === Required Fields ===
    name: str                    # Product name (cleaned, no promo prefixes)
    store: str                   # 'kaufland' | 'lidl' | 'billa'
    price: float                 # Current price in EUR
    source_url: str              # Product URL on store website
    
    # === Extracted Fields (critical for matching) ===
    brand: Optional[str] = None          # Brand name
    quantity: Optional[float] = None     # Numeric quantity (e.g., 500)
    unit: Optional[str] = None           # Normalized unit (ml, g, бр)
    
    # === Calculated Fields ===
    normalized_name: str = ""            # Lowercase, no punctuation
    price_per_unit: Optional[float] = None  # Price per 100ml/100g/1pc
    category_id: Optional[int] = None    # Category from taxonomy
    
    # === Optional Fields ===
    barcode_ean: Optional[str] = None    # EAN/UPC barcode
    image_url: Optional[str] = None      # Product image
    description: Optional[str] = None    # Product description
    promo_text: Optional[str] = None     # Original promo text (preserved)
    valid_from: Optional[datetime] = None
    valid_until: Optional[datetime] = None
    
    # === Metadata ===
    scraped_at: datetime = field(default_factory=datetime.utcnow)
    data_quality_score: int = 0          # 0-100 quality score
    
    def __post_init__(self):
        """Validate and calculate derived fields."""
        # Validate required fields
        if not self.name:
            raise ValueError("name is required")
        if not self.store:
            raise ValueError("store is required")
        if self.store not in ('kaufland', 'lidl', 'billa'):
            raise ValueError(f"Invalid store: {self.store}")
        if self.price is None or self.price <= 0:
            raise ValueError("price must be positive")
        
        # Calculate normalized name
        if not self.normalized_name:
            self.normalized_name = self._normalize_name(self.name)
        
        # Calculate price per unit
        if self.quantity and self.unit and not self.price_per_unit:
            self.price_per_unit = self._calc_price_per_unit()
        
        # Calculate data quality score
        self.data_quality_score = self._calc_quality_score()
    
    def _normalize_name(self, name: str) -> str:
        """Normalize product name for matching."""
        # Lowercase
        result = name.lower()
        # Remove HTML
        result = re.sub(r'<[^>]+>', ' ', result)
        # Remove punctuation except hyphens
        result = re.sub(r'[^\w\sа-яА-Яa-zA-Z0-9\-]', ' ', result)
        # Collapse whitespace
        result = re.sub(r'\s+', ' ', result).strip()
        return result
    
    def _calc_price_per_unit(self) -> Optional[float]:
        """Calculate price per 100ml or 100g."""
        if not self.quantity or not self.unit:
            return None
        
        unit_lower = self.unit.lower()
        base_quantity = self.quantity
        
        # Convert to base units (ml or g)
        if unit_lower in ('l', 'л', 'liter', 'литра', 'литър'):
            base_quantity = self.quantity * 1000  # to ml
        elif unit_lower in ('kg', 'кг', 'kilogram', 'килограм'):
            base_quantity = self.quantity * 1000  # to g
        elif unit_lower in ('ml', 'мл', 'g', 'г', 'gram', 'грам'):
            base_quantity = self.quantity
        else:
            # Can't normalize (бр, pack, etc.)
            return None
        
        if base_quantity <= 0:
            return None
        
        # Price per 100 units
        return round(self.price / (base_quantity / 100), 4)
    
    def _calc_quality_score(self) -> int:
        """Calculate data quality score 0-100."""
        score = 0
        
        if self.brand:
            score += 30
        if self.quantity and self.unit:
            score += 30
        if self.barcode_ean:
            score += 20
        if self.image_url:
            score += 10
        if self.description:
            score += 10
        
        return score
    
    def is_matchable(self) -> bool:
        """Check if product has minimum fields for matching."""
        return bool(self.brand or self.normalized_name) and self.data_quality_score >= 30
    
    def to_dict(self) -> dict:
        """Convert to dictionary for database insertion."""
        return {
            'name': self.name,
            'store': self.store,
            'price': self.price,
            'source_url': self.source_url,
            'brand': self.brand,
            'quantity': self.quantity,
            'unit': self.unit,
            'normalized_name': self.normalized_name,
            'price_per_unit': self.price_per_unit,
            'category_id': self.category_id,
            'barcode_ean': self.barcode_ean,
            'image_url': self.image_url,
            'description': self.description,
            'promo_text': self.promo_text,
            'scraped_at': self.scraped_at.isoformat() if self.scraped_at else None,
            'data_quality_score': self.data_quality_score,
        }


# Valid stores
VALID_STORES = {'kaufland', 'lidl', 'billa'}

# Base units for normalization
VOLUME_UNITS = {'ml', 'мл', 'l', 'л', 'liter', 'литра', 'литър'}
WEIGHT_UNITS = {'g', 'г', 'gram', 'грам', 'kg', 'кг', 'kilogram', 'килограм'}
COUNT_UNITS = {'бр', 'броя', 'pk', 'pack', 'пакет', 'опаковка'}
