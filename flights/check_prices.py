#!/usr/bin/env python3
"""
Flight Price Checker using HTTP Request + Regex
Searches Google Flights for SOF->BUD and extracts lowest price
"""

import json
import sys
import os
import re
from datetime import datetime

# Config - Use relative path from script location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_FILE = os.path.join(SCRIPT_DIR, "sof-bud-jun2026.json")
DEPARTURE = "2026-06-11"
RETURN = "2026-06-16"
FROM = "SOF"
TO = "BUD"

def load_json():
    with open(JSON_FILE, 'r') as f:
        return json.load(f)

def save_json(data):
    with open(JSON_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def extract_price(text):
    """Extract numeric price from text like '$198' or '€198' or '198 €'"""
    if not text:
        return None
    cleaned = re.sub(r'[€$£,\s]', '', str(text))
    numbers = re.findall(r'\d+', cleaned)
    if numbers:
        try:
            return int(numbers[0])
        except:
            return None
    return None

def run_price_check():
    """Use HTTP request to fetch Google Flights and extract prices"""
    
    url = f"https://www.google.com/travel/flights?q=Flights%20to%20{TO}%20from%20{FROM}%20on%20{DEPARTURE}%20through%20{RETURN}"
    
    print(f"Checking Google Flights for {FROM}->{TO}...")
    print(f"Departure: {DEPARTURE}, Return: {RETURN}")
    
    try:
        import urllib.request
        import urllib.error
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
        }
        
        req = urllib.request.Request(url, headers=headers)
        
        print("Fetching page...")
        with urllib.request.urlopen(req, timeout=30) as response:
            html = response.read().decode('utf-8')
            
        print(f"Page fetched: {len(html)} bytes")
        
        # Extract prices from HTML - Google Flights uses various formats
        prices = []
        
        # Pattern 1: Price in JSON-like structures
        json_prices = re.findall(r'["\'](\d{2,4})["\']\s*[,}]\s*[,}\]]*\s*["\']*currency["\']*\s*:\s*["\']EUR["\']', html)
        for p in json_prices:
            try:
                price = int(p)
                if 50 < price < 2000:
                    prices.append(price)
            except:
                pass
        
        # Pattern 2: General price patterns
        price_patterns = [
            r'(\d{2,4})\s*[€$£]',
            r'[€$£]\s*(\d{2,4})',
            r'price["\']?\s*[:=]\s*["\']?(\d{2,4})',
            r'["\']price["\']?\s*:\s*["\']?(\d{2,4})',
        ]
        
        for pattern in price_patterns:
            matches = re.findall(pattern, html, re.IGNORECASE)
            for match in matches:
                try:
                    price = int(match)
                    if 50 < price < 2000:
                        prices.append(price)
                except:
                    pass
        
        # Try to identify airline from HTML
        airline_names = ['LOT', 'Air Serbia', 'Austrian', 'Lufthansa', 'Turkish Airlines', 
                        'Ryanair', 'Wizz Air', 'Bulgaria Air', 'KLM', 'Air France', 'SWISS']
        html_lower = html.lower()
        airlines = []
        for airline in airline_names:
            if airline.lower() in html_lower:
                airlines.append(airline)
        
        airline = airlines[0] if airlines else "Unknown"
        
        # Remove duplicates and sort
        unique_prices = sorted(list(set(prices)))
        
        if unique_prices:
            lowest_price = unique_prices[0]
            print(f"✓ Lowest price found: €{lowest_price} ({airline})")
            print(f"  All prices found: {unique_prices[:10]}")
            return {
                'success': True,
                'lowestPrice': lowest_price,
                'airline': airline,
                'allPrices': unique_prices[:10]
            }
        else:
            print("✗ No prices found in page")
            # Save HTML for debugging
            debug_file = os.path.join(SCRIPT_DIR, "debug_last_fetch.html")
            with open(debug_file, 'w') as f:
                f.write(html)
            print(f"  Debug HTML saved to: {debug_file}")
            return {'success': False, 'error': 'No prices extracted from HTML'}
            
    except urllib.error.HTTPError as e:
        print(f"✗ HTTP Error: {e.code} - {e.reason}")
        return {'success': False, 'error': f'HTTP {e.code}: {e.reason}'}
    except Exception as e:
        print(f"✗ Error: {e}")
        return {'success': False, 'error': str(e)}

def update_tracking(result):
    """Update the JSON tracking file with new price data"""
    data = load_json()
    baseline = data['tracking']['baseline']
    threshold = data['tracking']['alertThreshold']
    
    now = datetime.utcnow()
    
    entry = {
        'date': now.strftime('%Y-%m-%d'),
        'time': now.strftime('%H:%M:%SZ'),
        'source': 'Google Flights (HTTP Fetch)'
    }
    
    if result['success']:
        price = result['lowestPrice']
        airline = result['airline']
        
        # Calculate price change
        price_diff = ((price - baseline) / baseline) * 100
        
        entry['lowestPrice'] = price
        entry['airline'] = airline
        entry['priceChangePercent'] = round(price_diff, 2)
        
        if result.get('allPrices'):
            entry['priceDetails'] = {
                'cheapest': price,
                'topOptions': result['allPrices'][:5]
            }
        
        # Determine if alert needed
        if price_diff <= -threshold * 100:
            entry['note'] = f"🚨 ALERT: Price dropped to €{price} ({price_diff:+.1f}% from €{baseline} baseline). Significant decrease!"
            entry['alert'] = True
        elif price_diff >= threshold * 100:
            entry['note'] = f"⚠️ Price increased to €{price} ({price_diff:+.1f}% from €{baseline} baseline)"
            entry['alert'] = True
        else:
            entry['note'] = f"Price at €{price} ({price_diff:+.1f}% from baseline), no alert needed"
            entry['alert'] = False
            
        print(f"\n{entry['note']}")
        
    else:
        entry['status'] = 'failed'
        entry['note'] = f"Check failed: {result.get('error', 'Unknown error')}"
        entry['lastKnownPrice'] = data['history'][-1].get('lowestPrice') if data['history'] else None
        print(f"\n✗ {entry['note']}")
    
    data['history'].append(entry)
    save_json(data)
    print(f"✓ Tracking file updated: {JSON_FILE}")
    
    return entry

def main():
    print("=" * 60)
    print("Flight Price Checker - HTTP Fetch Method")
    print("=" * 60)
    
    # Check if JSON exists
    if not os.path.exists(JSON_FILE):
        print(f"Error: JSON file not found: {JSON_FILE}")
        sys.exit(1)
    
    # Run price check
    result = run_price_check()
    
    # Update tracking
    entry = update_tracking(result)
    
    # Exit code
    sys.exit(0 if result['success'] else 1)

if __name__ == "__main__":
    main()
