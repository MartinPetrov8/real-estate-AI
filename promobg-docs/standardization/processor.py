"""
Product Standardization Processor
=================================
Main entry point for standardizing products from all stores.
"""

import sqlite3
from typing import Optional, Dict, List, Tuple
from dataclasses import dataclass
import re

# Import our modules (in production these would be proper imports)
# from .schema import StandardProduct
# from .brand_extractor import extract_brand, clean_product_name
# from .quantity_parser import parse_quantity, strip_html


@dataclass 
class StandardizationResult:
    """Result of standardizing a product."""
    original_name: str
    cleaned_name: str
    brand: Optional[str]
    quantity: Optional[float]
    unit: Optional[str]
    price_per_unit: Optional[float]
    changes_made: List[str]
    data_quality_score: int


class ProductStandardizer:
    """Standardize products from different stores."""
    
    # Promotional prefixes by store
    PROMO_PREFIXES = {
        'billa': [
            r'^King оферта\s*[-–—]\s*',
            r'^Само с Billa (?:Card|App)\s*[-–—]\s*',
            r'^Супер цена\s*[-–—]\s*',
            r'^Сега в Billa\s*[-–—]\s*',
            r'^Онлайн оферта\s*[-–—]\s*',
        ],
        'lidl': [],
        'kaufland': [],
    }
    
    # Known brands (subset - full list in brand_extractor.py)
    KNOWN_BRANDS = {
        # International
        'Coca-Cola', 'Pepsi', 'Fanta', 'Sprite', 'Nestlé', 'Nescafé', 'Danone',
        'Milka', 'Oreo', 'Ferrero', 'Nutella', 'Kinder', 'Lindt', 'Lavazza', 
        'Jacobs', 'Heinz', 'Barilla', 'Knorr', 'Pringles', 'Haribo',
        'Palmolive', 'Colgate', 'Nivea', 'Dove', 'Ariel', 'Persil', 'Finish',
        'Heineken', 'Carlsberg', 'Paulaner',
        
        # Bulgarian
        'Верея', 'Елена', 'Olympus', 'Калиакра', 'Престиж', 'Тандем', 'Перелик',
        'Деликатес Житница', 'Българска Ферма', 'Родопско', 'Мираж', 'Роден край',
        
        # House brands
        'K-Classic', 'K-Bio', 'Exquisit', 'BRIO', "LIV&BO",
        'Pilos', 'Milbona', 'Solevita', 'Cien', 'Silvercrest', 'Parkside', 'Esmara',
        'Clever', 'S-Budget', 'BILLA', 'La Provincia', "Cammino D'oro",
        
        # Other common
        'Hochland', 'Philadelphia', 'Jogobella', 'Born Winner', 'Nucrema',
        'William Peel', 'ЕКО МЕС', 'КФМ', 'OYANDA', 'Livarno', 'CRIVIT',
    }
    
    def __init__(self):
        # Sort brands by length for greedy matching
        self.brands_sorted = sorted(self.KNOWN_BRANDS, key=len, reverse=True)
    
    def clean_name(self, name: str, store: str) -> str:
        """Remove promotional prefixes and clean product name."""
        cleaned = name.strip()
        
        # Strip HTML first
        cleaned = re.sub(r'<[^>]+>', ' ', cleaned)
        cleaned = re.sub(r'&[a-z]+;', ' ', cleaned)
        
        # Strip store-specific prefixes
        if store in self.PROMO_PREFIXES:
            for pattern in self.PROMO_PREFIXES[store]:
                cleaned = re.sub(pattern, '', cleaned, flags=re.IGNORECASE)
        
        # Collapse whitespace
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        
        return cleaned
    
    def extract_brand(self, name: str) -> Optional[str]:
        """Extract brand from product name."""
        name_lower = name.lower()
        
        for brand in self.brands_sorted:
            brand_lower = brand.lower()
            pattern = r'\b' + re.escape(brand_lower) + r'\b'
            if re.search(pattern, name_lower):
                return brand
        
        return None
    
    def parse_quantity(self, name: str, unit_field: str = None) -> Tuple[Optional[float], Optional[str]]:
        """Parse quantity and unit from name or unit field."""
        
        # Clean unit field if it has HTML
        if unit_field:
            unit_field = re.sub(r'<[^>]+>', ' ', unit_field)
            unit_field = re.sub(r'&[a-z]+;', ' ', unit_field)
            unit_field = re.sub(r'\s+', ' ', unit_field).strip()
        
        # Try to parse from name first
        text = name
        if unit_field and len(unit_field) < 50:  # Short unit field likely has quantity
            text = name + ' ' + unit_field
        
        # Patterns
        patterns = [
            # "2 x 1,5 л" multipack
            (r'(\d+)\s*[xх×]\s*(\d+(?:[.,]\d+)?)\s*(ml|мл|l|л|g|г|kg|кг)', 'multipack'),
            # "1,5 л" or "500 мл"
            (r'(\d+(?:[.,]\d+)?)\s*(ml|мл|l|л|g|г|кг|kg|бр)', 'simple'),
            # "XXX г" pattern
            (r'(\d{2,4})\s*г\b', 'grams'),
        ]
        
        for pattern, ptype in patterns:
            match = re.search(pattern, text.lower())
            if match:
                if ptype == 'multipack':
                    count = int(match.group(1))
                    value = float(match.group(2).replace(',', '.'))
                    unit = match.group(3)
                    total = count * value
                else:
                    total = float(match.group(1).replace(',', '.'))
                    unit = match.group(2) if len(match.groups()) > 1 else 'g'
                
                # Normalize unit
                unit_lower = unit.lower()
                if unit_lower in ('l', 'л'):
                    total *= 1000
                    unit = 'ml'
                elif unit_lower in ('kg', 'кг'):
                    total *= 1000
                    unit = 'g'
                elif unit_lower in ('ml', 'мл'):
                    unit = 'ml'
                elif unit_lower in ('g', 'г'):
                    unit = 'g'
                
                return (total, unit)
        
        return (None, None)
    
    def standardize(self, product: Dict, store: str) -> StandardizationResult:
        """
        Standardize a product.
        
        Args:
            product: Dict with at least 'name', optionally 'brand', 'quantity', 'unit', 'price'
            store: Store code ('kaufland', 'lidl', 'billa')
            
        Returns:
            StandardizationResult with cleaned data
        """
        changes = []
        
        # Clean name
        original_name = product.get('name', '')
        cleaned_name = self.clean_name(original_name, store)
        if cleaned_name != original_name:
            changes.append(f"cleaned name: removed prefix")
        
        # Extract brand
        brand = product.get('brand')
        if not brand or brand.strip() == '':
            brand = self.extract_brand(cleaned_name)
            if brand:
                changes.append(f"extracted brand: {brand}")
        
        # Parse quantity
        existing_qty = product.get('quantity')
        existing_unit = product.get('unit', '')
        
        if not existing_qty or existing_unit.startswith('<'):  # Has HTML
            qty, unit = self.parse_quantity(cleaned_name, existing_unit)
            if qty:
                changes.append(f"parsed quantity: {qty} {unit}")
        else:
            qty = existing_qty
            unit = existing_unit
        
        # Calculate price per unit
        price = product.get('price')
        price_per_unit = None
        if price and qty and unit in ('ml', 'g'):
            price_per_unit = round(price / (qty / 100), 4)
            changes.append(f"calc price_per_unit: {price_per_unit}")
        
        # Calculate quality score
        score = 0
        if brand: score += 30
        if qty and unit: score += 30
        if product.get('barcode_ean'): score += 20
        if product.get('image_url'): score += 10
        if product.get('description'): score += 10
        
        return StandardizationResult(
            original_name=original_name,
            cleaned_name=cleaned_name,
            brand=brand,
            quantity=qty,
            unit=unit,
            price_per_unit=price_per_unit,
            changes_made=changes,
            data_quality_score=score,
        )


def apply_fixes_to_database(db_path: str, dry_run: bool = True):
    """
    Apply standardization fixes to the database.
    
    Args:
        db_path: Path to promobg.db
        dry_run: If True, only show what would be changed
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    
    standardizer = ProductStandardizer()
    
    stores = ['Kaufland', 'Lidl', 'Billa']
    
    total_changes = 0
    
    for store in stores:
        print(f"\n{'='*60}")
        print(f"Processing {store}")
        print('='*60)
        
        cur.execute("""
            SELECT p.id, p.name, p.brand, p.quantity, p.unit
            FROM products p
            JOIN store_products sp ON p.id = sp.product_id
            JOIN stores s ON sp.store_id = s.id
            WHERE s.name = ? AND sp.deleted_at IS NULL
        """, (store,))
        
        products = cur.fetchall()
        store_changes = 0
        
        for row in products:
            product = dict(row)
            result = standardizer.standardize(product, store.lower())
            
            if result.changes_made:
                store_changes += 1
                total_changes += 1
                
                if dry_run and store_changes <= 10:
                    print(f"\n  Product {row['id']}: {row['name'][:50]}...")
                    for change in result.changes_made:
                        print(f"    → {change}")
                
                if not dry_run:
                    # Apply updates
                    updates = []
                    params = []
                    
                    if result.brand and result.brand != row['brand']:
                        updates.append("brand = ?")
                        params.append(result.brand)
                    
                    if result.quantity and result.quantity != row['quantity']:
                        updates.append("quantity = ?")
                        params.append(result.quantity)
                    
                    if result.unit and result.unit != row['unit']:
                        updates.append("unit = ?")
                        params.append(result.unit)
                    
                    if updates:
                        params.append(row['id'])
                        cur.execute(f"""
                            UPDATE products 
                            SET {', '.join(updates)}
                            WHERE id = ?
                        """, params)
        
        print(f"\n  {store}: {store_changes} products would be updated")
    
    if not dry_run:
        conn.commit()
        print(f"\n✓ Applied {total_changes} updates to database")
    else:
        print(f"\n[DRY RUN] Would update {total_changes} products")
        print("Run with dry_run=False to apply changes")
    
    conn.close()


if __name__ == '__main__':
    import sys
    
    db_path = sys.argv[1] if len(sys.argv) > 1 else 'data/promobg.db'
    dry_run = '--apply' not in sys.argv
    
    apply_fixes_to_database(db_path, dry_run=dry_run)
