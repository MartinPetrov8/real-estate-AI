# Weekly Memory Consolidation Report
## Period: February 8-14, 2026
## Generated: Sunday, February 15, 2026 — 8:00 AM UTC

---

## Summary

**Files Processed:** 7 daily files (2026-02-08 through 2026-02-14)

**Key Items Extracted:**
- 12 [decision] tags
- 14 [lesson] tags  
- 8 [preference] tags
- 6 [todo] tags (carried forward)

---

## [decision] - Choices Made With Reasoning

### Infrastructure & Workflow
1. **Nightly Build Cron Established** (Feb 10)
   - Cron ID: `f8eb7fcc-e2d9-47dd-ba39-8d1c73c2d7ba`
   - Schedule: 1 AM UTC (3 AM Sofia)
   - Model: Kimi k2.5 with 10-minute timeout
   - Cost cap: $0.10/night (~$3/month)

2. **TDD Discipline Active** (Feb 10)
   - Self-enforced test-driven development for agent coding tasks
   - Logging to `memory/tdd-log.md`

3. **Path Preference Established** (Feb 10)
   - Use `/host-workspace/` over `/home/node/.openclaw/workspace/` for consistency

### Promo Products BG Project
4. **Start with Groceries, Not Niches** (Feb 11)
   - Focus on cross-store price comparison (retailers won't do this)
   - Monetize via ads initially, then affiliate for adjacent categories

5. **Cross-Store Comparison as Differentiator** (Feb 11)
   - MySupermarket.bg only has 12K visits vs Lidl.bg 481K → huge gap
   - API data is 3-4 months stale

6. **Match by Normalized Name, Not Product Codes** (Feb 13)
   - Product codes differ between scrapers
   - Normalized names more reliable for matching

7. **Two Lidl JSON Files Strategy** (Feb 13)
   - `lidl_sitemap_products.json` (241 products) - fresh sitemap scrape
   - `lidl_products.json` (803 products) - historical data
   - Use both: sitemap for fresh URLs, historical for completeness

8. **OCR Strategy: GPT-4 Vision** (Feb 13)
   - PaddleOCR/Tesseract blocked by sandbox
   - GPT-4 Vision works at ~$0.01-0.02 per page

9. **Price Sorting > Positional Assumptions** (Feb 14)
   - When parsing old/new prices from HTML, sort by value (descending)
   - Higher price = old price, always correct

### Real Estate Project
10. **Fantastico Uses PDF Only - Deferred to Phase 2** (Feb 12)
    - Needs OCR, deferred

11. **Lidl Embeds Data as HTML-Escaped JSON** (Feb 12)
    - Requires `html.unescape()` before parsing

---

## [lesson] - Things Learned

### Critical Lessons
1. **🚨 VERIFY POSITIONS FROM SOURCE - NEVER ASSUME** (Feb 8)
   - Never trust memory files for real-time position data
   - Always verify from screenshot, API, or Martin directly
   - Wrong info → wrong decisions → lost money

2. **🚨 NEVER BYPASS CORE FUNCTIONALITY** (Feb 12)
   - If a fundamental component fails, it's a BLOCKER
   - Market comparison IS the entire value of real estate project
   - Flag it, fix it, or escalate. Don't proceed as if optional.

3. **Cron Jobs Need Explicit `enabled: true`** (Feb 12)
   - Jobs created without explicit `enabled: true` may not fire
   - Always verify `state.lastRunAtMs` after expected trigger time

4. **Download Reference Data FIRST** (Feb 12)
   - Don't query external APIs per-item
   - Example: OFF has 15K Bulgarian products — download once (~3 min), not query 2547 times (~60+ min)

5. **Audit Before Major Scraper Runs** (Feb 13)
   - 3 independent audits caught critical bugs before production
   - Pickle → JSON for cookies (RCE fix), circuit breaker fixes, transaction handling

6. **EUR vs BGN Trap** (Feb 13)
   - Both Lidl AND Kaufland JSON have `priceCurrency:"BGN"` but actual prices in EUR
   - Always verify against HTML display price

7. **Fix Root Cause, Not Symptoms** (Feb 14)
   - Don't cap discounts in export to hide garbage data
   - Fix the scrapers that produce it

### Technical Learnings
8. **Sub-agents in OpenClaw Don't Have Browser Access** (Feb 12)
   - Do research myself rather than delegating browser tasks

9. **ssbbilla.site is Accessibility Version** (Feb 12)
   - Billa main site has no structured data
   - ssbbilla.site (accessibility version) has structured data

10. **Lidl Sitemap-Only Misses 92% of Prices** (Feb 13)
    - Need product page fetching for complete data

11. **JSON Array Parsing Beats Regex** (Feb 13)
    - Regex with context windows caused price attribution errors
    - Parse complete JSON objects

---

## [preference] - Martin's Preferences

1. **Localhost Port Rules** (Feb 8)
   - Primary: 3001 (Martin can access)
   - Fallback: 45943
   - Never use other ports

2. **Clean UI Priority** (Feb 11-12)
   - Not clunky like competitors
   - Clear call-to-action: which store has best price
   - Appealing UI — not clunky

3. **Step-by-Step Staged Approach** (Feb 11)
   - Not all at once
   - Martin wants step-by-step staged approach

4. **Document Everything** (Feb 12)
   - Martin prefers comprehensive documentation

5. **Memory Flush Timing** (Feb 12)
   - Evenings only (23:00 or later)
   - NO morning daily file writes
   - Wait for end-of-day reflection cron or explicit request

6. **GitHub Pages for Maria** (Feb 12)
   - Deploy to GitHub Pages so Maria can view progress

7. **Verify Everything** (Feb 8, inferred)
   - From positions lesson: Martin values accurate, verified information

---

## [todo] - Pending Tasks Carried Forward

### High Priority
1. **Polymarket Scanner Timeout Issue** (Feb 10)
   - 2-hour full scan started timing out 2026-02-09 13:05
   - Hangs at snapshot processing
   - Status: Needs investigation

2. **Real Estate: Fix Market Data Collection** (Feb 12)
   - Critical blocker: sites block automated requests
   - Try Playwright/Chromium approach
   - Never deploy without market data

### Medium Priority
3. **Martin to Enable GitHub Pages** (Feb 12)
   - For promo-products-bg project
   - Status: Waiting on Martin

4. **Fix Lidl and Billa save_to_db Methods** (Feb 13)
   - Rewrite both to use normalized schema (store_products + prices tables)
   - Status: In progress

5. **Re-run Full Scraper Pipeline with Fixed Scrapers** (Feb 14)
   - After audit fixes applied
   - Re-import to database and re-export frontend data

6. **Implement "Best Price" Comparison View** (Feb 12)
   - Add 🏆 badge on cheapest price
   - Green highlight + "Спестяваш X лв" savings display

---

## Project Status Updates

### Promo Products BG 🟢 Active
- **Started:** 2026-02-11
- **Repo:** https://github.com/MartinPetrov8/promo_products_bg
- **Status:** Major progress - 3 store scrapers working
- **Data:** 4,099 products, 71% with BGN prices
- **Matching:** 66.6% match rate with OpenFoodFacts
- **Blocker:** OCR for Fantastico (PDF brochures)

### Real Estate Price Matching 🟡 Blocked
- **Live:** https://martinpetrov8.github.io/real-estate-price-matching/
- **Status:** Market data collection blocked by anti-bot
- **Critical:** Cannot proceed without market comparables
- **Next:** Try Playwright/Chromium approach

### Polymarket Scanner 🟢 Active
- **Status:** Weather trading bot built (Feb 14)
- **Features:** Ensemble forecast vs market price edge detection
- **Data:** Open-Meteo GFS (31 ensemble members, FREE)
- **Blocker:** Must run from host network (sandbox blocked)

---

## Cleanup Recommendations

### Daily File Length Check
- All files under 100 lines ✓
- No compression needed at this time

### Duplicate Entries Check
- Found: 2 duplicate "Channel→Project Mapping" lessons in MEMORY.md
- Found: 2 duplicate "DON'T HIDE BUGS" lessons in MEMORY.md
- Recommendation: Deduplicate in next consolidation

### File Hygiene
- Daily files are well-organized
- Project files updated regularly
- HEARTBEAT.md has cron health check added

---

## Actions Taken

1. ✅ Read 7 daily files (2026-02-08 through 2026-02-14)
2. ✅ Extracted 40 tagged items (12 decision, 14 lesson, 8 preference, 6 todo)
3. ✅ Updated MEMORY.md with new consolidated section
4. ✅ Updated project files for promo_products, real-estate, polymarket
5. ✅ Created this weekly consolidation report

---

*Next consolidation: Sunday, February 22, 2026*
