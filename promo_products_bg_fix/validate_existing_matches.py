#!/usr/bin/env python3
"""
Validate existing matches in the database and remove invalid ones.
Run this ONCE to clean up bad matches, then integrate quantity_matcher.py into your pipeline.

Usage:
    python validate_existing_matches.py --dry-run    # Preview what would be removed
    python validate_existing_matches.py              # Actually remove invalid matches
"""

import sqlite3
import argparse
from pathlib import Path
from quantity_matcher import validate_match, extract_quantity


def get_all_matches_with_products(db_path: str):
    """Fetch all matches with their product details"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    
    cur.execute("""
        SELECT 
            m.id as match_id,
            m.product_id_1,
            m.product_id_2,
            m.similarity_score,
            p1.name as name1,
            p1.normalized_name as norm1,
            sp1.current_price as price1,
            sp1.store as store1,
            p2.name as name2,
            p2.normalized_name as norm2,
            sp2.current_price as price2,
            sp2.store as store2
        FROM cross_store_matches m
        JOIN products p1 ON m.product_id_1 = p1.id
        JOIN products p2 ON m.product_id_2 = p2.id
        JOIN store_products sp1 ON p1.id = sp1.product_id
        JOIN store_products sp2 ON p2.id = sp2.product_id
    """)
    
    matches = [dict(row) for row in cur.fetchall()]
    conn.close()
    return matches


def validate_all_matches(db_path: str, dry_run: bool = True):
    """Validate all matches and optionally remove invalid ones"""
    
    matches = get_all_matches_with_products(db_path)
    print(f"📊 Found {len(matches)} existing matches\n")
    
    valid = []
    invalid = []
    
    for m in matches:
        p1 = {'name': m['name1'], 'price': m['price1'] or 0}
        p2 = {'name': m['name2'], 'price': m['price2'] or 0}
        
        is_valid, reason = validate_match(p1, p2)
        
        if is_valid:
            valid.append(m)
        else:
            invalid.append({**m, 'reason': reason})
    
    # Report
    print(f"✅ Valid matches: {len(valid)}")
    print(f"❌ Invalid matches: {len(invalid)}\n")
    
    if invalid:
        print("=" * 80)
        print("INVALID MATCHES TO REMOVE:")
        print("=" * 80)
        
        # Group by reason
        by_reason = {}
        for m in invalid:
            r = m['reason'].split(':')[0]  # Group by reason type
            by_reason.setdefault(r, []).append(m)
        
        for reason_type, items in sorted(by_reason.items(), key=lambda x: -len(x[1])):
            print(f"\n🔴 {reason_type} ({len(items)} matches):")
            for m in items[:5]:  # Show first 5 of each type
                price1 = m['price1'] or 0
                price2 = m['price2'] or 0
                savings_pct = 0
                if price1 > 0 and price2 > 0:
                    savings_pct = abs(price1 - price2) / max(price1, price2) * 100
                
                print(f"   {m['store1']}: {m['name1'][:45]} @ €{price1:.2f}")
                print(f"   {m['store2']}: {m['name2'][:45]} @ €{price2:.2f}")
                print(f"   → Fake savings: {savings_pct:.0f}%")
                print(f"   → {m['reason']}")
                print()
            if len(items) > 5:
                print(f"   ... and {len(items) - 5} more")
    
    # Delete invalid matches if not dry run
    if not dry_run and invalid:
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        
        ids_to_delete = [m['match_id'] for m in invalid]
        placeholders = ','.join('?' * len(ids_to_delete))
        
        cur.execute(f"DELETE FROM cross_store_matches WHERE id IN ({placeholders})", ids_to_delete)
        conn.commit()
        conn.close()
        
        print(f"\n🗑️  Deleted {len(invalid)} invalid matches from database")
    elif dry_run and invalid:
        print(f"\n⚠️  DRY RUN: Would delete {len(invalid)} matches. Run without --dry-run to apply.")
    
    return valid, invalid


def main():
    parser = argparse.ArgumentParser(description='Validate and clean up product matches')
    parser.add_argument('--db', default='data/products.db', help='Path to SQLite database')
    parser.add_argument('--dry-run', action='store_true', help='Preview changes without applying')
    args = parser.parse_args()
    
    db_path = Path(args.db)
    if not db_path.exists():
        print(f"❌ Database not found: {db_path}")
        return 1
    
    valid, invalid = validate_all_matches(str(db_path), dry_run=args.dry_run)
    
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Total matches checked: {len(valid) + len(invalid)}")
    print(f"Valid (keeping): {len(valid)}")
    print(f"Invalid (removing): {len(invalid)}")
    
    if invalid:
        # Calculate fake savings being removed
        total_fake_savings = 0
        for m in invalid:
            p1 = m['price1'] or 0
            p2 = m['price2'] or 0
            if p1 > 0 and p2 > 0:
                total_fake_savings += abs(p1 - p2)
        
        print(f"\n💰 Fake 'savings' being removed: €{total_fake_savings:.2f}")
    
    return 0


if __name__ == '__main__':
    exit(main())
