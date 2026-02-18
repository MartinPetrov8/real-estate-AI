#!/usr/bin/env python3

import sqlite3
import json
from datetime import datetime

def check_positions():
    conn = sqlite3.connect('/workspace/polymarket-bot/db/polymarket.db')
    cursor = conn.cursor()
    
    print("=== POSITION CHECK (Weekend Scan) ===")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}")
    print()
    
    # 1. Howard Lutnick market
    cursor.execute("""
    SELECT title, yes_price, no_price, timestamp, market_id, volume_24h 
    FROM market_snapshots 
    WHERE title LIKE '%Lutnick%' OR title LIKE '%Howard%'
    ORDER BY timestamp DESC 
    LIMIT 3
    """)
    lutnick = cursor.fetchall()
    
    if lutnick:
        print("🔍 HOWARD LUTNICK POSITION:")
        print("Position: NO @ 57.5¢ entry (~$40)")
        print("Target: 70¢ NO | Stop: 65% YES")
        for row in lutnick:
            yes_pct = row[1] * 100
            no_pct = row[2] * 100
            print(f"Current: YES {yes_pct:.1f}% | NO {no_pct:.1f}%")
            
            # Check alerts
            if yes_pct >= 65:
                print(f"🚨 STOP LOSS TRIGGERED! YES at {yes_pct:.1f}% (>65%)")
            elif no_pct >= 70:
                print(f"🎯 TARGET HIT! NO at {no_pct:.1f}% (≥70%)")
            elif abs(yes_pct - 46) >= 10:  # 10% move from ~46% entry
                print(f"📊 POSITION MOVED >10%: YES now {yes_pct:.1f}% vs ~46% entry")
        print()
    
    # 2. Trump out before GTA VI
    cursor.execute("""
    SELECT title, yes_price, no_price, timestamp, market_id, volume_24h 
    FROM market_snapshots 
    WHERE title LIKE '%Trump%' AND (title LIKE '%GTA%' OR title LIKE '%President%')
    ORDER BY timestamp DESC 
    LIMIT 3
    """)
    trump = cursor.fetchall()
    
    if trump:
        print("🔍 TRUMP OUT BEFORE GTA VI:")
        print("Position: NO @ 48¢ entry")
        for row in trump:
            yes_pct = row[1] * 100
            no_pct = row[2] * 100
            print(f"Current: YES {yes_pct:.1f}% | NO {no_pct:.1f}%")
            if abs(yes_pct - 48) >= 10:
                print(f"📊 POSITION MOVED >10%: YES now {yes_pct:.1f}% vs 48% entry")
        print()
    
    # 3. Bitcoin $1M before GTA VI
    cursor.execute("""
    SELECT title, yes_price, no_price, timestamp, market_id, volume_24h 
    FROM market_snapshots 
    WHERE title LIKE '%bitcoin%' AND title LIKE '%GTA%'
    ORDER BY timestamp DESC 
    LIMIT 3
    """)
    bitcoin = cursor.fetchall()
    
    if bitcoin:
        print("🔍 BITCOIN $1M BEFORE GTA VI:")
        print("Position: NO @ 52¢ entry")
        for row in bitcoin:
            yes_pct = row[1] * 100
            no_pct = row[2] * 100
            print(f"Current: YES {yes_pct:.1f}% | NO {no_pct:.1f}%")
            if abs(yes_pct - 52) >= 10:
                print(f"📊 POSITION MOVED >10%: YES now {yes_pct:.1f}% vs 52% entry")
        print()
    
    # 4. Colorado Avalanche
    cursor.execute("""
    SELECT title, yes_price, no_price, timestamp, market_id, volume_24h 
    FROM market_snapshots 
    WHERE title LIKE '%Avalanche%' OR title LIKE '%Colorado%'
    ORDER BY timestamp DESC 
    LIMIT 3
    """)
    avalanche = cursor.fetchall()
    
    if avalanche:
        print("🔍 COLORADO AVALANCHE STANLEY CUP:")
        print("Position: YES @ 23¢ entry")
        for row in avalanche:
            yes_pct = row[1] * 100
            no_pct = row[2] * 100
            print(f"Current: YES {yes_pct:.1f}% | NO {no_pct:.1f}%")
            if abs(yes_pct - 23) >= 10:
                print(f"📊 POSITION MOVED >10%: YES now {yes_pct:.1f}% vs 23% entry")
        print()
    
    print("=== SCAN FOR NEW OPPORTUNITIES ===")
    
    # Look for high-volume markets with potential narrative lag
    cursor.execute("""
    SELECT title, yes_price, no_price, volume_24h, market_id, timestamp
    FROM market_snapshots 
    WHERE timestamp > datetime('now', '-6 hours')
    AND volume_24h > 10000 
    AND volume_24h < 100000
    AND yes_price BETWEEN 0.15 AND 0.85
    ORDER BY volume_24h DESC
    LIMIT 10
    """)
    opportunities = cursor.fetchall()
    
    if opportunities:
        print("📈 MARKETS MATCHING CRITERIA (24h vol $10K-$100K):")
        for row in opportunities:
            title, yes, no, volume, market_id, ts = row
            print(f"• {title[:60]}...")
            print(f"  YES: {yes:.1%} | Volume: ${volume:,.0f}")
        print()
    
    conn.close()

if __name__ == "__main__":
    check_positions()