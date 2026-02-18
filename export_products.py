#!/usr/bin/env python3
"""
Export frontend data from SQLite databases to JSON.

This script connects to promobg.db and off_bulgaria.db, joins products with
prices and OFF (Open Food Facts) data, builds cross-store groups, and outputs
a structured JSON file for the frontend.
"""

import sqlite3
import json
import hashlib
import os
from datetime import datetime, timezone
from typing import Optional

# Database paths
PROMOBG_DB = "promobg.db"
OFF_DB = "off_bulgaria.db"
OUTPUT_PATH = "apps/web/data/products.json"


def parse_quantity(unit: Optional[str], quantity: Optional[float]) -> tuple:
    """
    Parse quantity and unit to extract grams and milliliters.
    
    Returns:
        tuple: (quantity_g, quantity_ml) where one is the value and other is None
    """
    if not unit or not quantity:
        return None, None
    
    unit_lower = unit.lower().strip()
    
    # Grams
    if unit_lower in ('g', 'gr', 'gram', 'grams', 'г', 'гр'):
        return quantity, None
    
    # Kilograms
    if unit_lower in ('kg', 'kilogram', 'kilograms', 'кг'):
        return quantity * 1000, None
    
    # Milliliters
    if unit_lower in ('ml', 'milliliter', 'milliliters', 'мл'):
        return None, quantity
    
    # Liters
    if unit_lower in ('l', 'liter', 'liters', 'л', 'лт'):
        return None, quantity * 1000
    
    # Default: try to guess from common patterns
    if 'kg' in unit_lower or 'кг' in unit_lower:
        return quantity * 1000, None
    if 'g' in unit_lower or 'г' in unit_lower:
        return quantity, None
    if 'ml' in unit_lower or 'мл' in unit_lower:
        return None, quantity
    if 'l' in unit_lower or 'л' in unit_lower:
        return None, quantity * 1000
    
    return None, None


def calculate_price_per_kg(price: float, quantity_g: Optional[float]) -> Optional[float]:
    """Calculate price per kilogram."""
    if quantity_g and quantity_g > 0:
        return round((price / quantity_g) * 1000, 2)
    return None


def calculate_price_per_l(price: float, quantity_ml: Optional[float]) -> Optional[float]:
    """Calculate price per liter."""
    if quantity_ml and quantity_ml > 0:
        return round((price / quantity_ml) * 1000, 2)
    return None


def generate_group_id(barcode: str) -> str:
    """Generate a unique group ID from barcode."""
    return f"g_{hashlib.md5(barcode.encode()).hexdigest()[:8]}"


def connect_databases():
    """Connect to both databases and return connection objects."""
    conn_promobg = sqlite3.connect(PROMOBG_DB)
    conn_promobg.row_factory = sqlite3.Row
    
    conn_off = sqlite3.connect(OFF_DB)
    conn_off.row_factory = sqlite3.Row
    
    return conn_promobg, conn_off


def fetch_off_products(conn_off: sqlite3.Connection) -> dict:
    """Fetch all OFF products and return as dict keyed by barcode."""
    cursor = conn_off.cursor()
    cursor.execute("""
        SELECT id, barcode, name, brands, categories, nutriscore_grade, ingredients_text
        FROM off_products
    """)
    
    off_products = {}
    for row in cursor.fetchall():
        barcode = row['barcode']
        off_products[barcode] = {
            "name": row['name'],
            "brand": row['brands'],
            "nutriscore": row['nutriscore_grade'],
            "ingredients": row['ingredients_text'],
            "categories": row['categories']
        }
    
    return off_products


def fetch_products_with_data(conn_promobg: sqlite3.Connection) -> list:
    """Fetch all products joined with prices, stores, and OFF matches."""
    cursor = conn_promobg.cursor()
    cursor.execute("""
        SELECT 
            p.id, p.name, p.brand, p.category_id, p.unit, p.quantity, 
            p.barcode_ean, p.image_url,
            s.id as store_id, s.name as store_name, s.slug as store_slug,
            sp.store_product_code, sp.store_image_url,
            pr.current_price, pr.old_price, pr.discount_percent, pr.currency,
            pom.off_product_id, pom.match_type, pom.match_confidence,
            op.barcode as off_barcode
        FROM products p
        JOIN store_products sp ON p.id = sp.product_id
        JOIN stores s ON sp.store_id = s.id
        JOIN prices pr ON sp.id = pr.store_product_id
        LEFT JOIN product_off_matches pom ON p.id = pom.product_id
        LEFT JOIN off_bulgaria.off_products op ON pom.off_product_id = op.id
    """)
    
    return cursor.fetchall()


def build_products_list(rows: list, off_products: dict) -> tuple:
    """
    Build the products list and groups dictionary.
    
    Returns:
        tuple: (products_list, groups_dict, matched_count)
    """
    products = []
    groups = {}  # group_id -> group data
    matched_count = 0
    
    for row in rows:
        # Parse quantity to grams/ml
        quantity_g, quantity_ml = parse_quantity(row['unit'], row['quantity'])
        
        # Calculate unit prices
        price_per_kg = None
        price_per_l = None
        
        if row['current_price']:
            if quantity_g:
                price_per_kg = calculate_price_per_kg(row['current_price'], quantity_g)
            if quantity_ml:
                price_per_l = calculate_price_per_l(row['current_price'], quantity_ml)
        
        # Get OFF barcode
        off_barcode = row['off_barcode']
        
        # Generate group ID if we have an OFF match
        group_id = None
        if off_barcode:
            group_id = generate_group_id(off_barcode)
            matched_count += 1
        
        # Build product entry
        product = {
            "id": row['id'],
            "name": row['name'],
            "store": row['store_name'],
            "price": row['current_price'],
            "old_price": row['old_price'],
            "discount_pct": row['discount_percent'],
            "image_url": row['store_image_url'] or row['image_url'],
            "off_barcode": off_barcode,
            "group_id": group_id,
            "quantity_g": quantity_g,
            "quantity_ml": quantity_ml,
            "price_per_kg": price_per_kg,
            "price_per_l": price_per_l
        }
        
        products.append(product)
        
        # Build groups
        if group_id and off_barcode:
            if group_id not in groups:
                groups[group_id] = {
                    "off_barcode": off_barcode,
                    "product_ids": [],
                    "stores": set(),
                    "prices": []
                }
            
            groups[group_id]["product_ids"].append(row['id'])
            groups[group_id]["stores"].add(row['store_name'])
            if row['current_price']:
                groups[group_id]["prices"].append(row['current_price'])
    
    # Finalize groups with min/max prices
    final_groups = {}
    for group_id, group_data in groups.items():
        prices = group_data["prices"]
        final_groups[group_id] = {
            "off_barcode": group_data["off_barcode"],
            "product_ids": group_data["product_ids"],
            "stores": sorted(list(group_data["stores"])),
            "min_price": min(prices) if prices else None,
            "max_price": max(prices) if prices else None
        }
    
    return products, final_groups, matched_count


def build_off_lookup(products: list, off_products: dict) -> dict:
    """Build OFF lookup dictionary for barcodes present in products."""
    off_lookup = {}
    
    for product in products:
        barcode = product.get('off_barcode')
        if barcode and barcode in off_products:
            off_lookup[barcode] = off_products[barcode]
    
    return off_lookup


def get_stores_list(conn_promobg: sqlite3.Connection) -> list:
    """Get list of store names from database."""
    cursor = conn_promobg.cursor()
    cursor.execute("SELECT name FROM stores ORDER BY name")
    return [row['name'] for row in cursor.fetchall()]


def ensure_output_directory():
    """Create output directory if it doesn't exist."""
    output_dir = os.path.dirname(OUTPUT_PATH)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)


def export_data():
    """Main function to export data from databases to JSON."""
    print("Starting data export...")
    
    # Check if database files exist
    if not os.path.exists(PROMOBG_DB):
        print(f"Error: {PROMOBG_DB} not found!")
        return False
    
    if not os.path.exists(OFF_DB):
        print(f"Error: {OFF_DB} not found!")
        return False
    
    # Connect to databases
    print(f"Connecting to {PROMOBG_DB} and {OFF_DB}...")
    conn_promobg, conn_off = connect_databases()
    
    # Attach OFF database for cross-database queries
    conn_promobg.execute(f"ATTACH DATABASE '{OFF_DB}' AS off_bulgaria")
    
    try:
        # Fetch data
        print("Fetching OFF products...")
        off_products = fetch_off_products(conn_off)
        print(f"  Loaded {len(off_products)} OFF products")
        
        print("Fetching products with prices...")
        rows = fetch_products_with_data(conn_promobg)
        print(f"  Loaded {len(rows)} product entries")
        
        # Build products and groups
        print("Building products list and groups...")
        products, groups, matched_count = build_products_list(rows, off_products)
        
        # Build OFF lookup
        off_lookup = build_off_lookup(products, off_products)
        
        # Get stores list
        stores_list = get_stores_list(conn_promobg)
        
        # Build final output
        output = {
            "meta": {
                "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "total_products": len(products),
                "matched_products": matched_count,
                "stores": stores_list
            },
            "products": products,
            "off": off_lookup,
            "groups": groups
        }
        
        # Ensure output directory exists
        ensure_output_directory()
        
        # Write to file
        print(f"Writing to {OUTPUT_PATH}...")
        with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        
        # Print summary
        print("\n" + "=" * 50)
        print("Export Summary")
        print("=" * 50)
        print(f"Total products: {len(products)}")
        print(f"Matched products: {matched_count}")
        print(f"Match rate: {matched_count/len(products)*100:.1f}%" if products else "N/A")
        print(f"Unique groups: {len(groups)}")
        print(f"OFF entries in output: {len(off_lookup)}")
        print(f"Stores: {', '.join(stores_list)}")
        print(f"Output file: {OUTPUT_PATH}")
        print(f"File size: {os.path.getsize(OUTPUT_PATH) / 1024:.1f} KB")
        print("=" * 50)
        
        return True
        
    finally:
        conn_promobg.close()
        conn_off.close()


if __name__ == "__main__":
    success = export_data()
    exit(0 if success else 1)
