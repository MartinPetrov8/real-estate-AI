#!/usr/bin/env python3
"""КЧСИ Property Scraper - using regex on structured HTML"""
import urllib.request
import json
import csv
import re

BASE_URL = "https://sales.bcpea.org"

def extract_between(html, start_marker, end_marker, after_pos=0):
    """Extract text between markers"""
    start = html.find(start_marker, after_pos)
    if start == -1:
        return None, after_pos
    start += len(start_marker)
    end = html.find(end_marker, start)
    if end == -1:
        return None, after_pos
    return html[start:end].strip(), end

def clean_price(price_str):
    """Convert price string to float"""
    # Remove &nbsp; and other whitespace
    clean = re.sub(r'[&nbsp;\s]+', '', price_str)
    clean = clean.replace('EUR', '').replace(',', '.')
    try:
        return float(clean)
    except:
        return price_str

def parse_properties(html):
    """Parse properties using regex patterns"""
    properties = []
    
    # Split by property links
    pattern = r'href="/properties/(\d+)"'
    matches = list(re.finditer(pattern, html))
    
    # Process in pairs (image link, then same ID appears in pagination sometimes)
    seen_ids = set()
    
    for match in matches:
        prop_id = match.group(1)
        if prop_id in seen_ids:
            continue
        seen_ids.add(prop_id)
        
        # Get surrounding context (next 2000 chars)
        start = match.start()
        context = html[start:start+3000]
        
        prop = {
            'id': prop_id,
            'url': f"{BASE_URL}/properties/{prop_id}"
        }
        
        # Extract property type
        title_match = re.search(r'class="title">([^<]+)', context)
        if title_match:
            prop['type'] = title_match.group(1).strip()
            
        # Extract area
        cat_match = re.search(r'class="category">([^<]+)', context)
        if cat_match:
            prop['area'] = cat_match.group(1).strip()
        
        # Extract price
        price_match = re.search(r'class="price">([^<]+)', context)
        if price_match:
            prop['price_eur'] = clean_price(price_match.group(1))
        
        # Extract labeled fields
        label_pattern = r'class="label">([^<]+)</div>\s*<div class="info">([^<]+)'
        for label_match in re.finditer(label_pattern, context):
            label = label_match.group(1).strip()
            value = label_match.group(2).strip()
            
            if label == 'НАСЕЛЕНО МЯСТО':
                prop['location'] = value
            elif label == 'Адрес':
                prop['address'] = value
            elif label == 'ОКРЪЖЕН СЪД':
                prop['court'] = value
            elif label == 'ЧАСТЕН СЪДЕБЕН ИЗПЪЛНИТЕЛ':
                prop['bailiff'] = value
            elif label == 'СРОК':
                prop['period'] = value
            elif label == 'ОБЯВЯВАНЕ НА':
                prop['announcement_date'] = value
        
        # Extract published date
        date_match = re.search(r'class="date">([^<]+)', context)
        if date_match:
            prop['published'] = date_match.group(1).replace('Публикувано на ', '').strip()
        
        if prop.get('price_eur'):  # Only save if we got price
            properties.append(prop)
    
    return properties

def main():
    print("=== КЧСИ Property Scraper v2 ===")
    url = f"{BASE_URL}/properties?perpage=1500"
    print(f"Fetching: {url}")
    
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=60) as resp:
        html = resp.read().decode('utf-8')
    print(f"Downloaded {len(html):,} bytes")
    
    properties = parse_properties(html)
    print(f"Parsed {len(properties)} properties")
    
    # Save JSON
    with open('/workspace/kcsi-scraper/kcsi_properties.json', 'w', encoding='utf-8') as f:
        json.dump(properties, f, ensure_ascii=False, indent=2)
    
    # Save CSV
    fields = ['id', 'url', 'type', 'area', 'price_eur', 'location', 'address', 'court', 'bailiff', 'period', 'announcement_date', 'published']
    with open('/workspace/kcsi-scraper/kcsi_properties.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(properties)
    
    print("Saved to kcsi_properties.json and .csv")
    
    # Stats
    prices = [p['price_eur'] for p in properties if isinstance(p.get('price_eur'), (int, float))]
    if prices:
        print(f"\n=== STATS ===")
        print(f"Total: {len(properties)}")
        print(f"Min: €{min(prices):,.2f}")
        print(f"Max: €{max(prices):,.2f}")
        print(f"Avg: €{sum(prices)/len(prices):,.2f}")
        print(f"Median: €{sorted(prices)[len(prices)//2]:,.2f}")
        
        brackets = [(0, 5000), (5000, 10000), (10000, 25000), (25000, 50000), (50000, 100000), (100000, float('inf'))]
        print("\nPrice Distribution:")
        for low, high in brackets:
            count = len([p for p in prices if low <= p < high])
            label = f"€{low:,}-€{high:,}" if high != float('inf') else f"€{low:,}+"
            print(f"  {label}: {count}")
    
    # Sample
    if properties:
        print(f"\n=== SAMPLE ===")
        print(json.dumps(properties[0], ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
