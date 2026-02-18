---
name: web-scraping
description: "Web scraping best practices for JS-heavy websites. Use when building scrapers for dynamic/SPA websites that need reliable data extraction."
user-invocable: false
---

# Web Scraping Skill

Patterns for production scrapers targeting JS-heavy sites. Learned from Bulgarian retail (Kaufland, Lidl, Billa) and real estate (imot.bg, КЧСИ) scrapers.

## Triggers
- Building a scraper for any JS-heavy website
- A scraper is returning empty or inconsistent results
- Designing a new scraping pipeline
- User mentions "scraper", "Playwright", "crawling"

---

## 1. BROWSER COMPATIBILITY

Every Playwright scraper MUST configure realistic browser settings before any page load:

**Browser launch args:**
```python
args=['--disable-blink-features=AutomationControlled', '--no-sandbox', '--disable-dev-shm-usage']
```

**Context settings:**
```python
context = await browser.new_context(
    viewport={'width': random.choice([1366, 1440, 1920]), 'height': random.choice([768, 900, 1080])},
    user_agent=get_random_user_agent(),  # Rotate from list of 5+ current Chrome/Firefox UAs
    locale='bg-BG',                       # Match target site
    timezone_id='Europe/Sofia',
)
```

**Init script (standard browser properties):**
```javascript
Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
window.chrome = { runtime: {}, loadTimes: function(){}, csi: function(){} };
Object.defineProperty(navigator, 'plugins', { get: () => [1,2,3,4,5] });
Object.defineProperty(navigator, 'languages', { get: () => ['bg-BG','bg','en-US','en'] });
```

**Node.js alternative:** Use `playwright-extra` + `puppeteer-extra-plugin-stealth`.

**User-Agent:** Maintain a list of 5+ current browser UAs. Update every 2-3 months.

---

## 2. NATURAL BROWSING PATTERNS

### Gaussian Delays (NOT uniform random)
Real users don't act at fixed intervals. Use normal distribution:
```python
def gaussian_delay(mean=2.0, std=0.8, min_val=0.5):
    return max(random.gauss(mean, std), min_val)
```

Context-specific defaults:
- Between pages: mean=3.0, std=1.2
- Between clicks: mean=1.5, std=0.5
- Reading content: mean=5.0, std=2.0
- After scroll: mean=1.0, std=0.4

### Periodic Pauses
After every 15-40 requests (randomized), pause for 30-90 seconds. 20% chance of a longer break (2-5 minutes). This mimics natural browsing sessions with pauses.

### Natural Scrolling
Scroll in variable chunks (50-90% of viewport), not instant `scrollTo(0, bottom)`. Occasionally scroll back up slightly (10% chance). Add post-scroll delay.

### Session Establishment
Before data collection, visit homepage → accept cookies (check Bulgarian "Приемам"/"Съгласен" + English variants) → optionally browse one category. This builds proper cookie/session state for reliable page rendering.

---

## 3. ADAPTIVE MULTI-STRATEGY

Don't hardcode one approach. Try strategies in order:

1. **API interception** (priority 0): Many SPAs have internal APIs. Route intercept to capture JSON responses. Fastest, most reliable.
2. **Playwright render** (priority 1): Full browser render + DOM extraction. Handles JS-heavy sites.
3. **Static HTTP** (priority 2): Plain `httpx.get()` + BeautifulSoup. Works for server-rendered pages.

Remember which strategy works per domain. Try the known-working one first on subsequent runs.

---

## 4. SELF-HEALING

### Selector Chains
Never hardcode one CSS selector. Define fallback chains:
```python
product_selectors = [
    ".product-card",                      # Current structure
    "[data-testid='product']",            # React test IDs
    ".product-grid > div",               # Generic fallback
    "[class*='product'][class*='card']",  # Partial class match
]
# Try each until one returns elements. Log which one works.
```

### Retry with Backoff
Every external call gets: max 3 retries, exponential backoff (2s → 4s → 8s), random jitter (±30%), specific handling for 429 (rate limit → wait 60s).

### Graceful Degradation
A single page failure must NOT crash the entire run. Catch errors per-page, log them, continue. Return partial results with success/failed/error counts.

---

## 5. PAGINATION

Handle all three patterns:
- **URL-based** (`?page=1,2,3`): Increment until empty response
- **Load More button**: Find and click, wait for networkidle, repeat
- **Infinite scroll**: Scroll, compare `scrollHeight`, stop after 3 stale scrolls

---

## 6. RATE LIMITING & POLITENESS

- **1 concurrent request per domain** (use semaphore)
- Default: 1 request per 2-3 seconds (with Gaussian variance)
- Strict sites: 1 per 5 seconds
- Always check robots.txt
- Run during business hours, not off-peak

---

## 7. SCRAPER ARCHITECTURE

```
scrapers/
├── base.py          ← Shared: browser setup, delays, retry, validation
├── strategies.py    ← API / Playwright / Static strategies
├── selectors.py     ← SelectorChain definitions per site
├── config.py        ← Rate limits, timeouts per site
├── kaufland.py      ← Site-specific scraper (inherits base)
├── lidl.py
└── billa.py
```

Every scraper inherits from BaseScraper which enforces: browser creation → session establishment → data collection with adaptive strategy → validate data → structured logging.

---

## 8. COMMON MISTAKES

| Mistake | Fix |
|---------|-----|
| Uniform random delays | Gaussian delays + periodic pauses |
| No browser configuration | Full navigator property setup |
| Hardcoded selectors | SelectorChain with fallbacks |
| No retry logic | Exponential backoff + jitter |
| Crash on error | Graceful degradation, save partial results |
| No session establishment | Visit homepage, accept cookies first |
| Same UA every time | Rotate 5+ current UAs per session |
| No periodic pauses | Pause every 15-40 requests |
| Headless without configuration | Set all navigator properties |
| No rate limit per domain | Semaphore, 1 concurrent per domain |

---

## 9. CHECKLIST

- [ ] Browser configured (navigator properties, plugins, languages)
- [ ] UA rotation with current browser versions
- [ ] Gaussian delays, not uniform/fixed
- [ ] Periodic pauses every 15-40 requests
- [ ] Session establishment (homepage + cookies)
- [ ] Multi-strategy with adaptive fallback
- [ ] Self-healing selector chains
- [ ] Retry with exponential backoff
- [ ] Graceful degradation on errors
- [ ] 1 concurrent per domain
- [ ] Data validation before saving
- [ ] Structured logging per run
