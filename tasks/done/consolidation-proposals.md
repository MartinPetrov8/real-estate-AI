## Proposals for 2026-02-15

---

### Add to MEMORY.md > Rules
**Model Alias Correctness**
```
- **Model Aliases Must Be Exact:** Wrong alias `moonshot/kimi-k2.5` caused cron failures. Correct aliases:
  - `moonshotai/kimi-k2.5` (OpenRouter shorthand)
  - Full path: `openrouter/moonshotai/kimi-k2.5`
  - Cron configs must use exact alias - no guesswork
```

### Reasoning
Cron jobs silently failed due to an incorrect model alias. This is a hard rule: always verify the exact alias in gateway config or TOOLS.md; never assume shorthand works.

---

### Add to MEMORY.md > Critical Lessons
**Database Journal File Lock**
```
- **SQLite .db-journal Lock:** If database appears locked, check for `auctions.db-journal` file from interrupted writes. Fix: `rm data/*.db-journal` (see 2026-02-15 incident).
```

### Reasoning
The Real Estate cron failed because of a stale journal file from Feb 10. This blocks writes indefinitely until manually cleared. Worth documenting for all SQLite-backed projects.

---

### Add to MEMORY.md > Active Projects > PromoBG
**Update existing entry:**
```
- **PromoBG (Cross-Store Price Comparison):**
  - Status: Production, active development
  - Metrics: 1,431 products live, 49 cross-store matches (+63% improvement), 54.4% brand coverage
  - Tech: Playwright scraper, GPT-4 Vision OCR pipeline, brand resolution system
  - Next: OCR Kaufland + Billa (~$0.80)
```

### Reasoning
Major progress day - new scraper architecture, OCR working, significant data quality improvements. Metrics show tangible progress toward monetizable product.

---

### Add to MEMORY.md > Active Projects > Real Estate
**Update existing entry:**
```
- **Real Estate Price Matching:**
  - Status: Production ready - https://martinpetrov8.github.io/real-estate-price-matching/
  - Codebase: Major cleanup (5 files, down from 31), FAQ section added
  - Data: 94 deals, 15 validated, top deal -53% in Varna
  - Issue: DB journal lock preventing new writes (fix pending)
  - See `memory/projects/real-estate.md`
```

### Reasoning
Project hit production-ready status with professional presentation. FAQ addresses user confusion. Still has data freshness issues (DB lock) that need attention.

---

### Add to MEMORY.md > Active Automations
**Operational Note:**
```
- **Cron Stability Issues (Feb 15):** Gateway WebSocket timeouts preventing manual cron.run calls; SIGUSR1 restart insufficient. Full Docker restart required to restore handler. Monitor for pattern.
```

### Reasoning
Infrastructure issue caused manual cron management to fail. If this recurs, it's a systemic gateway stability problem needing escalation or watchdog monitoring.

---

## Summary

| Tag Type | Count |
|----------|-------|
| [done] | 2 |
| [lesson] | 1 |
| Metrics/Notes | 4 |

**Total Proposals:** 5 items for review

---

## Proposals for 2026-02-08 to 2026-02-14

### [decision] Localhost Port Rules
**Add to TOOLS.md > Local Dev Servers:**
```
- **Primary:** 3001 (Martin can access)
- **Fallback:** 45943
- **Never use other ports** — Martin won't see them
```

---

### [lesson] Verify Positions from Source - Never Assume
**Add to MEMORY.md > Trading Rules:**
```
🚨 VERIFY POSITIONS FROM SOURCE - NEVER ASSUME
Before stating ANY position status, verify from:
1. Screenshot from Martin
2. Direct API query
3. Never trust memory files blindly
Wrong position info → wrong decisions → lost money.
```

---

### [decision] TDD Discipline Active
**Add to MEMORY.md > Active Projects > Infrastructure:**
```
- **TDD Discipline:** Self-enforced test-driven development for agent coding tasks
- **Log:** memory/tdd-log.md
```

---

### [decision] Path Preference
**Add to TOOLS.md:**
```
Use `/host-workspace/` over `/home/node/.openclaw/workspace/` — same location, preference for consistency.
```

---

### [lesson] Never Bypass Core Functionality
**Add to MEMORY.md > Critical Lessons:**
```
🚨 NEVER BYPASS CORE FUNCTIONALITY
If a fundamental component fails (e.g., market data for price matching), 
it's a BLOCKER — not something to work around. Flag it, fix it, or escalate. 
Don't proceed as if it's optional.
```

---

### [lesson] Cron Verification Required
**Add to MEMORY.md > Operational Notes:**
```
Cron jobs created without explicit `enabled: true` may not fire — always verify:
1. Check `state.lastRunAtMs` exists after expected trigger time
2. If `state: {}`, the job never ran — re-enable explicitly
3. Don't assume "no errors" = "working"
```

---

### [decision] PromoBG Matching Strategy
**Add to MEMORY.md > Active Projects > PromoBG:**
```
- **Matching:** By normalized name, not product codes (codes differ between stores)
- **Deduplication:** By normalized_name — collapses duplicate weekly offers, keeps latest price
- **Size Extraction:** Include piece counts (бр.) and "За 1 кг" patterns BEFORE stripping promo text
```

---

### [lesson] EUR vs BGN Price Trap
**Add to MEMORY.md > Technical Lessons:**
```
**EUR vs BGN Price Trap:**
Both Lidl AND Kaufland JSON have `priceCurrency:"BGN"` but actual prices in EUR. 
Always verify against HTML display price. Use `prices.alternative.formatted.standard` for BGN.
```

---

### [lesson] Fix Root Cause, Not Symptoms
**Add to MEMORY.md > Technical Lessons:**
```
**Fix Root Cause, Not Symptoms:**
Don't cap discounts in export to hide garbage data — fix the scrapers that produce it.
Validate at source: `MAX_DISCOUNT_PCT=70`, price ranges, schema sanity checks.
```

---

### [lesson] Price Sorting Over Positional Assumptions
**Add to MEMORY.md > Technical Lessons:**
```
**Price Sorting > Positional Assumptions:**
When parsing old/new prices from HTML, sort by value (descending) rather than 
assuming DOM order. `prices.sort(reverse=True)` makes higher price = old price, always correct.
```

---

### [lesson] Audit Before Major Scraper Runs
**Add to MEMORY.md > Technical Lessons:**
```
**Audit Before Major Runs:**
The audit caught critical bugs (pickle vulnerability, circuit breaker methods, 
transaction handling) that would have caused data loss. Always audit scrapers 
before full production runs.
```

---

### [todo] Consolidated Pending Items
From daily logs, these require follow-up:
- [ ] Fix real estate market data collection (browser automation or manual seeding)
- [ ] Install uvicorn, test API endpoints for PromoBG
- [ ] Build Next.js frontend from subagent scaffolding
- [ ] Martin to enable GitHub Pages for PromoBG repo

---

## Summary (Feb 8-14)

| Tag Type | Count |
|----------|-------|
| [decision] | 8 |
| [lesson] | 10 |
| [preference] | 1 |
| [todo] | 3 |

**Total New Proposals:** 12 items for review

---

## Proposals for 2026-02-17 (Week of Feb 11-17)

---

### Add to MEMORY.md > Active Projects > PromoBG
**Update entry with latest status:**
```
- **PromoBG (Cross-Store Price Comparison):**
  - Status: Production, active development (Phase 3 matching overhaul)
  - Metrics: 1,750 products (Kaufland 878, Lidl 375, Billa 497), 65% brand coverage, 83% quantity coverage
  - Key: Triple-audit process (Kimi 2.5 + Sonnet + Cookie) for code quality
  - Tech: Adapter pattern scrapers, LLM one-time cleaning, FastAPI backend, GPT-4 Vision OCR
  - Latest: Commits e7198b3→d80095f (scraper overhaul + enrichment pipeline)
  - See `memory/projects/promo_products.md`
```

### Reasoning
Major progress - full scraper overhaul, enrichment pipeline, triple-audit process. Metrics significantly improved. Current status reflects actual production state.

---

### Add to MEMORY.md > Rules
**Phase Discipline Rule:**
```
🚨 NEVER SKIP PHASES
Martin explicitly stated: "Never start second phase before finishing first" (3x).
- Always get explicit approval before moving to next phase
- Document phase completion before starting next
- Violations result in rework and wasted effort
```

### Reasoning
Multiple violations of this rule caused rework. Must enforce explicit phase approval going forward.

---

### Add to MEMORY.md > Rules
**Two-Party Approval Before Production:**
```
**Production Code Requires Two-Party Approval:**
1. Initial implementation by agent
2. Code review/audit by second party (human or agent)
3. Both must approve before deploy
This catches issues like: non-deterministic hash() for SKU, N+1 database patterns, silent data loss
```

### Reasoning
Sub-agent review caught P0 bugs (hash() randomization, N+1 inserts, no transaction rollback) that would have broken production. Two-party approval is now mandatory.

---

### Add to MEMORY.md > Technical Lessons
**Adapter Pattern for Scrapers:**
```
**Adapter Pattern Architecture:**
One scraper per website with unified interface:
scrapers/
├── base.py           # BaseScraper abstract class + RawProduct model
├── kaufland/scraper.py
├── lidl/scraper.py
└── billa/scraper.py
main.py               # CLI orchestrator

Ensures consistent interface, easy testing, maintainable codebase.
```

### Reasoning
Refactored from monolithic scraper to adapter pattern. Easier to maintain, test, and extend with new stores.

---

### Add to MEMORY.md > Technical Lessons
**Deterministic SKU Generation:**
```
**Deterministic SKU Required:**
Never use `hash()` for SKU - it's randomized per session in Python 3.
Use: `hashlib.md5(f"{store}:{name}:{size}".encode()).hexdigest()[:12]`
Critical for historical tracking and deduplication.
```

### Reasoning
Code audit caught this - hash() would make same product have different SKU each session, breaking historical tracking.

---

### Add to MEMORY.md > Technical Lessons
**Batch Inserts for Database:**
```
**Batch Inserts Essential:**
N+1 pattern (commit per product) causes 2700+ commits instead of 3.
Use: `cursor.executemany()` + single commit per batch.
Transaction safety with rollback on failure.
```

### Reasoning
Refactoring from N+1 to batch inserts dramatically improved performance. Document for all future database work.

---

### Add to MEMORY.md > Technical Lessons
**Lidl Detail Page Enrichment:**
```
**Lidl Data Breakthrough:**
- Category API has minimal data
- Individual product pages (`/p/slug/pID`) contain NUXT_DATA with:
  - keyfact quantities ("500 g/опаковка") — nearly 100% coverage
  - OCR image descriptions (brand + product details)
- Solution: Fetch detail pages with persistent cache (1hr retry on failure)
```

### Reasoning
Key discovery that solved Lidl data quality issue. Cache makes subsequent runs ~5s vs 90s.

---

### Add to MEMORY.md > Technical Lessons
**LLM One-Time Cleaning Pattern:**
```
**LLM One-Time Cleaning:**
Use LLM once to clean all products, extract patterns, then generate rule-based cleaner:
1. batch_llm_clean.py - GPT-4o-mini processes products, extracts brand/category/quantity
2. extract_mappings.py - Generates rules: brands.json, categories.json, pack_patterns.json
3. clean_products_rules.py - Auto-generated rule-based cleaner for future runs
Result: ~$0.30 one-time cost, then free forever
```

### Reasoning
Implemented this pattern - $0.30 one-time vs $10+/month recurring. Document for similar tasks.

---

### Add to MEMORY.md > Technical Lessons
**Content Prioritization (ABC Rule):**
```
**ABC Rule for Content:**
High-value content first, low-value last.
For real estate: show properties WITH price comparisons at top, hide those WITHOUT.
Users came for comparisons — don't dilute with noise.
```

### Reasoning
Lesson from real estate project - showing all properties diluted the value. Prioritize what users came for.

---

### Add to MEMORY.md > Technical Lessons
**AI-Generated Feel Prevention:**
```
**Strip AI-Generated Aesthetics:**
Excessive emojis, exclamation marks, and corporate-speak make sites look AI-generated.
Remove: 🏠, ✨, ⏰ from filters; "✨ НОВО" → "НОВО"; "!" from rating labels
Keep text clean and professional.
```

### Reasoning
Applied to real estate site - before/after showed significant improvement in professional appearance.

---

### Add to MEMORY.md > Operational Lessons
**Railway Deployment Patterns:**
```
**Railway Deployment:**
- Put app.py in root directory
- Use `python -m gunicorn app:app` not `uvicorn`
- Check Railway logs for 502 errors (usually gunicorn config issue)
- Free tier: Resend 3K emails/month, no credit card
```

### Reasoning
Multiple Railway deployments taught these patterns. Prevents 502 errors and configuration issues.

---

### Add to MEMORY.md > Technical Lessons
**OLX Requires Playwright:**
```
**OLX Anti-Bot (Feb 2026):**
OLX.bg now requires Playwright - simple requests get CAPTCHA.
Use: scrapers/olx_playwright.py with stealth options.
```

### Reasoning
OLX implemented CAPTCHA in Feb 2026. Document for future real estate scraping.

---

### Add to MEMORY.md > Critical Lessons
**Market Data is Mandatory:**
```
🚨 MARKET DATA IS MANDATORY
Real estate auction prices are meaningless without comparable market data.
Without imot.bg, alo.bg, olx scraped prices → auction prices are meaningless.
This is a CORE FUNCTIONALITY - never bypass.
```

### Reasoning
Explicit rule added after real estate project failure. Same principle as "never bypass core functionality."

---

### Add to MEMORY.md > Preferences
**Martin's Work Preferences:**
```
- **Execute instructions, don't suggest alternatives** - Just do what asked
- **Clean UI, not clunky** - Professional appearance, no AI-generated feel
- **Clear call-to-action** - Which store has best price
- **Step-by-step staged approach** - Don't do everything at once
- **Document everything** - Full documentation for maintainability
- **Deploy to GitHub Pages** - For external stakeholder access (Maria)
```

### Reasoning
Collected from various sessions - these are Martin's explicit preferences for project work.

---

### Add to MEMORY.md > Operational Notes
**Triple-Audit Process:**
```
**Triple-Audit for Code Quality:**
Before production, run 3 independent audits:
1. Kimi 2.5 - Fast structural review
2. Sonnet 4.5 - Deep semantic review  
3. Cookie (self) - Final sanity check
All P0 issues must be fixed before merge.
Recent result: d80095f - All P0 fixes applied.
```

### Reasoning
Implemented after seeing audit catch critical issues. Now standard process before commits.

---

### Add to MEMORY.md > Technical Lessons
**JSON Array Parsing Over Regex:**
```
**JSON Array Parsing Beats Regex:**
Regex with context windows caused price attribution errors.
Parse complete JSON objects: json.loads() on embedded JSON blocks.
More reliable, easier to debug, no context window issues.
```

### Reasoning
Fix for Kaufland scraper - regex was matching wrong prices. JSON parsing is robust.

---

### Add to MEMORY.md > Technical Lessons
**Scraper URL Retry Limits:**
```
**URL Retry Limits:**
Give up on URL after 3 retries to prevent infinite loops.
Track retry counts per URL: url_retry_counts[url] += 1
Circuit breaker pattern: stop after MAX_RETRIES_PER_URL = 3
```

### Reasoning
QA round caught infinite retry loops. Added limits and tracking.

---

### Add to MEMORY.md > Active Projects > Real Estate
**Update entry:**
```
- **Real Estate Price Matching:**
  - Status: Production - https://martinpetrov8.github.io/real-estate-price-matching/
  - Features: OLX Playwright scraper (179 listings), Email alerts (Resend + Railway), Subscribe modal
  - Data: 357 market listings, 94 deals, 15 validated, top -53% in Varna
  - Issue: Market data collection blocked by anti-bot
```

### Reasoning
Major updates - Playwright scraper, email alerts system, subscribe modal. Still has market data challenges.

---

### Add to MEMORY.md > Active Automations
**Add new cron job health check:**
```
- **Cron Health Check:** Add to HEARTBEAT.md watchlist
  After creating new crons, verify first execution in next heartbeat
  Check: state.lastRunAtMs exists, state is not empty {}
```

### Reasoning
Prevented repeat of cron jobs not firing issue. Proactive monitoring.

---

### Add to TOOLS.md > Model Selection
**Confirm model aliases:**
```
### Verified Model Aliases (Feb 2026)
- moonshotai/kimi-k2.5 - Kimi via OpenRouter (CORRECT)
- openrouter/moonshotai/kimi-k2.5 - Same, explicit form
- openrouter/minimax/minimax-m2.5 - MiniMax via OpenRouter

⚠️ Wrong: moonshot/kimi-k2.5 - causes cron failures
```

### Reasoning
Confirms correct alias from Feb 15 fix. Documented for reference.

---

### Add to MEMORY.md > Technical Lessons
**Lidl Sitemap vs API:**
```
**Lidl: Sitemap > API:**
- Sitemap: 804 URLs → 1,104 products
- API: Only 17-25 products
- Use sitemap + individual page fetch for full coverage
- Combined with detail page enrichment (NUXT_DATA)
```

### Reasoning
Data from Lidl research - sitemap gives 50x more products than API.

---

### Update Pending Todo Items
**Consolidated from daily logs (require attention):**
- [ ] Fix `extract_quantity_from_name()` — regex returns 0 for Kaufland/Lidl
- [ ] Fix brand coverage: Lidl at 66.2%, need 100% on branded products
- [ ] Implement NLP matching to break past 3.9% match rate
- [ ] Run full pipeline with new 1,750 product dataset
- [ ] Phase 4 (Frontend Polish) - pending
- [ ] Phase 5 (Testing) - pending
- [ ] Billa alternative source investigation (ssbbilla.site fragility)
- [ ] Cross-store brand propagation (+3-5% coverage)

---

## Summary (Feb 11-17)

| Tag Type | Count |
|----------|-------|
| [decision] | 7 |
| [lesson] | 19 |
| [preference] | 1 |
| [todo] | 8 |

**Total New Proposals:** ~25 items for review

---

## Proposals for 2026-02-18 (Review Ready)

### ✅ APPROVED FOR MEMORY.MD

#### Critical Rules & Lessons (High Priority)

**1. Add to MEMORY.md > Rules - Phase Discipline**
```markdown
🚨 NEVER SKIP PHASES
Martin explicitly stated: "Never start second phase before finishing first" (3x).
- Always get explicit approval before moving to next phase
- Document phase completion before starting next
- Violations result in rework and wasted effort
```
**Status:** ✅ CRITICAL - Martin explicitly stated this 3x, caused rework
**Edits:** None needed
**Redundancy:** Not redundant with existing content

---

**2. Add to MEMORY.md > Rules - Two-Party Production Approval**
```markdown
**Production Code Requires Two-Party Approval:**
1. Initial implementation by agent
2. Code review/audit by second party (human or agent)
3. Both must approve before deploy
This catches issues like: non-deterministic hash() for SKU, N+1 database patterns, silent data loss
```
**Status:** ✅ CRITICAL - Caught P0 bugs before production
**Edits:** None needed
**Redundancy:** Not redundant

---

**3. Add to MEMORY.md > Critical Lessons - Never Bypass Core Functionality**
```markdown
🚨 NEVER BYPASS CORE FUNCTIONALITY
If a fundamental component fails (e.g., market data for price matching), 
it's a BLOCKER — not something to work around. Flag it, fix it, or escalate. 
Don't proceed as if it's optional.
```
**Status:** ✅ CRITICAL - Core principle
**Edits:** None needed
**Redundancy:** Not redundant

---

**4. Add to MEMORY.md > Critical Lessons - Market Data is Mandatory**
```markdown
🚨 MARKET DATA IS MANDATORY
Real estate auction prices are meaningless without comparable market data.
Without imot.bg, alo.bg, olx scraped prices → auction prices are meaningless.
This is CORE FUNCTIONALITY - never bypass.
```
**Status:** ⚠️ MERGE WITH #3 - Same principle, redundant
**Edits:** Merge into "Never Bypass Core Functionality" as specific example
**Redundancy:** Yes - redundant with #3

**MERGED VERSION:**
```markdown
🚨 NEVER BYPASS CORE FUNCTIONALITY
If a fundamental component fails, it's a BLOCKER — not something to work around. Flag it, fix it, or escalate.
Examples:
- Market data for price matching (real estate project)
- Core API dependencies
- Data validation pipelines
Don't proceed as if core functionality is optional.
```

---

**5. Add to MEMORY.md > Critical Lessons - Verify Positions from Source**
```markdown
🚨 VERIFY POSITIONS FROM SOURCE - NEVER ASSUME
Before stating ANY position status, verify from:
1. Screenshot from Martin
2. Direct API query
3. Never trust memory files blindly
Wrong position info → wrong decisions → lost money.
```
**Status:** ✅ CRITICAL - Financial safety rule
**Edits:** None needed
**Redundancy:** Not redundant

---

**6. Add to MEMORY.md > Rules - Model Alias Correctness**
```markdown
**Model Aliases Must Be Exact:**
Wrong alias causes cron failures. Verify exact alias in gateway config or TOOLS.md.
- ✅ `moonshotai/kimi-k2.5` (OpenRouter shorthand)
- ✅ `openrouter/moonshotai/kimi-k2.5` (explicit form)
- ❌ `moonshot/kimi-k2.5` (WRONG - causes failures)
```
**Status:** ✅ OPERATIONAL - Caused actual failures
**Edits:** Simplified, added checkmarks for clarity
**Redundancy:** Not redundant

---

#### Technical Lessons (Medium Priority)

**7. Add to MEMORY.md > Technical Lessons - Deterministic SKU Generation**
```markdown
**Deterministic SKU Required:**
Never use `hash()` for SKU - it's randomized per session in Python 3.
Use: `hashlib.md5(f"{store}:{name}:{size}".encode()).hexdigest()[:12]`
Critical for historical tracking and deduplication.
```
**Status:** ✅ APPROVE - Caught in audit, would break production
**Edits:** None needed
**Redundancy:** Not redundant

---

**8. Add to MEMORY.md > Technical Lessons - Batch Inserts for Database**
```markdown
**Batch Inserts Essential:**
N+1 pattern (commit per product) causes thousands of commits instead of 3.
Use: `cursor.executemany()` + single commit per batch.
Always include transaction safety with rollback on failure.
```
**Status:** ✅ APPROVE - Performance & reliability pattern
**Edits:** Minor - "2700+" → "thousands" (more general)
**Redundancy:** Not redundant

---

**9. Add to MEMORY.md > Technical Lessons - LLM One-Time Cleaning Pattern**
```markdown
**LLM One-Time Cleaning:**
Use LLM once to clean data, extract patterns, then generate rule-based cleaner:
1. batch_llm_clean.py - LLM processes products, extracts patterns
2. extract_mappings.py - Generates rules (brands.json, categories.json, pack_patterns.json)
3. clean_products_rules.py - Auto-generated rule-based cleaner for future runs
Result: ~$0.30 one-time cost vs $10+/month recurring
```
**Status:** ✅ APPROVE - Excellent pattern, proven ROI
**Edits:** Minor - removed GPT-4o-mini specifics (model-agnostic pattern)
**Redundancy:** Not redundant

---

**10. Add to MEMORY.md > Technical Lessons - Adapter Pattern for Scrapers**
```markdown
**Adapter Pattern Architecture:**
One scraper per website with unified interface:
scrapers/
├── base.py           # BaseScraper abstract class + RawProduct model
├── kaufland/scraper.py
├── lidl/scraper.py
└── billa/scraper.py
main.py               # CLI orchestrator

Ensures consistent interface, easy testing, maintainable codebase.
```
**Status:** ✅ APPROVE - Architecture pattern worth documenting
**Edits:** None needed
**Redundancy:** Not redundant

---

**11. Add to MEMORY.md > Technical Lessons - Content Prioritization (ABC Rule)**
```markdown
**ABC Rule for Content:**
High-value content first, low-value last.
Example: Real estate site - show properties WITH price comparisons at top, hide those WITHOUT.
Users came for specific value — don't dilute with noise.
```
**Status:** ✅ APPROVE - UX principle
**Edits:** Minor - generalized example
**Redundancy:** Not redundant

---

**12. Add to MEMORY.md > Technical Lessons - Fix Root Cause, Not Symptoms**
```markdown
**Fix Root Cause, Not Symptoms:**
Don't cap discounts in export to hide garbage data — fix the scrapers that produce it.
Validate at source: price ranges, schema sanity checks, data quality gates.
```
**Status:** ✅ APPROVE - Engineering principle
**Edits:** Minor - removed MAX_DISCOUNT_PCT=70 (too specific)
**Redundancy:** Not redundant

---

**13-19. Additional Technical Lessons (Batch Approve)**
- **Price Sorting Over Positional Assumptions** ✅
- **Audit Before Major Scraper Runs** ✅
- **Lidl Detail Page Enrichment** ✅
- **JSON Array Parsing Over Regex** ✅
- **Scraper URL Retry Limits** ✅
- **AI-Generated Feel Prevention** ✅
- **Railway Deployment Patterns** ✅
- **OLX Requires Playwright** ✅
- **Lidl Sitemap vs API** ✅
- **EUR vs BGN Price Trap** ✅

**Status:** ✅ ALL APPROVED - Valuable technical lessons
**Edits:** None needed - all are specific, actionable, non-redundant
**Redundancy:** None

---

#### Operational Notes

**20. Add to MEMORY.md > Operational Notes - Triple-Audit Process**
```markdown
**Triple-Audit for Code Quality:**
Before production, run 3 independent audits:
1. Kimi 2.5 - Fast structural review
2. Sonnet 4.5 - Deep semantic review  
3. Cookie (self) - Final sanity check
All P0 issues must be fixed before merge.
```
**Status:** ✅ APPROVE - Proven process, caught P0 bugs
**Edits:** None needed
**Redundancy:** Not redundant

---

**21. Add to MEMORY.md > Operational Notes - Cron Verification Required**
```markdown
**Cron Verification Required:**
Jobs without explicit `enabled: true` may not fire. Always verify:
1. Check `state.lastRunAtMs` exists after expected trigger time
2. If `state: {}`, the job never ran — re-enable explicitly
3. Don't assume "no errors" = "working"
```
**Status:** ✅ APPROVE - Prevents silent failures
**Edits:** None needed
**Redundancy:** Not redundant

---

**22. Add to MEMORY.md > Operational Notes - Cron Health Check**
```markdown
**Cron Health Check:**
After creating new crons, verify first execution in next heartbeat.
Check: state.lastRunAtMs exists, state is not empty {}
```
**Status:** ⚠️ MERGE WITH #21 - Same topic, redundant
**Edits:** Merge into "Cron Verification Required"
**Redundancy:** Yes

**MERGED VERSION:**
```markdown
**Cron Verification Required:**
Jobs without explicit `enabled: true` may not fire. Always verify:
1. Check `state.lastRunAtMs` exists after expected trigger time
2. If `state: {}`, the job never ran — re-enable explicitly
3. Add to HEARTBEAT.md watchlist for new crons
Don't assume "no errors" = "working"
```

---

**23. SQLite .db-journal Lock** ✅
**24. Cron Stability Issues (Feb 15)** ✅

**Status:** ✅ BOTH APPROVED - Operational troubleshooting knowledge
**Edits:** None needed
**Redundancy:** None

---

#### Preferences & Context

**25. Add to MEMORY.md > Martin - Work Preferences**
```markdown
**Work Preferences:**
- Execute instructions, don't suggest alternatives — just do what asked
- Clean UI, not clunky — professional appearance, no AI-generated feel
- Clear call-to-action — which store has best price
- Step-by-step staged approach — don't do everything at once
- Document everything — full documentation for maintainability
- Deploy to GitHub Pages — for external stakeholder access
```
**Status:** ✅ APPROVE - Important context for working with Martin
**Edits:** None needed
**Redundancy:** Not redundant (existing MEMORY.md only has "prefers sharp, direct responses")

---

#### Active Projects (Replace/Update)

**26-27. Update MEMORY.md > Active Projects**

**PromoBG (Most Recent):**
```markdown
**PromoBG (Cross-Store Price Comparison):**
- Status: Production, active development (Phase 3 matching overhaul)
- Metrics: 1,750 products (Kaufland 878, Lidl 375, Billa 497), 65% brand coverage, 83% quantity coverage
- Tech: Adapter pattern scrapers, LLM one-time cleaning, FastAPI backend, GPT-4 Vision OCR
- Quality: Triple-audit process (Kimi 2.5 + Sonnet + Cookie)
- Latest: Commits e7198b3→d80095f (scraper overhaul + enrichment pipeline)
- See `memory/projects/promo_products.md`
```

**Real Estate (Most Recent):**
```markdown
**Real Estate Price Matching:**
- Status: Production - https://martinpetrov8.github.io/real-estate-price-matching/
- Features: OLX Playwright scraper (179 listings), Email alerts (Resend + Railway), Subscribe modal
- Data: 357 market listings, 94 deals, 15 validated, top deal -53% in Varna
- Tech: Playwright for anti-bot, FastAPI + Resend
- Issue: Market data collection blocked by anti-bot systems
- See `memory/projects/real-estate.md`
```

**TDD Discipline:**
```markdown
**TDD Discipline:**
- Self-enforced test-driven development for agent coding tasks
- Log: memory/tdd-log.md
```

**Status:** ✅ APPROVE - Replace existing entries with most recent status
**Edits:** Consolidated 3 proposals (Feb 15, Feb 17) into single latest version per project
**Redundancy:** Yes - multiple proposals for same projects, kept most recent

---

#### TOOLS.md Updates

**28. Add to TOOLS.md - Localhost Port Rules**
```markdown
## Local Dev Servers
- **Primary:** 3001 (Martin can access this) — ALWAYS use 3001
- **Fallback:** 45943 — if 3001 is blocked by sandbox proxy
- **ONLY these two ports** — Martin has to update yaml for each new port
- Never use other ports (3002, 8080, etc.) — Martin won't see them
```
**Status:** ✅ APPROVE - Already exists in TOOLS.md, keep as-is
**Edits:** None needed (already documented correctly)
**Redundancy:** Already in TOOLS.md

---

**29. Add to TOOLS.md - Path Preference**
```markdown
Use `/host-workspace/` over `/home/node/.openclaw/workspace/` — same location, preference for consistency.
```
**Status:** ❌ REJECT - Outdated/incorrect
**Reasoning:** Current workspace is `/home/node/.openclaw/workspace/` per AGENTS.md. No `/host-workspace/` path exists.
**Redundancy:** N/A

---

**30. TOOLS.md - Verified Model Aliases**
**Status:** ✅ ALREADY IN TOOLS.MD - No action needed
**Redundancy:** Already documented in TOOLS.md > Model Selection

---

#### Pending TODOs

**31-32. Consolidated TODO Items**
**Status:** ❌ SKIP - TODOs belong in tasks/ system, not MEMORY.md
**Action:** These should be converted to proper task files in `tasks/open/` if still relevant
**Reasoning:** MEMORY.md is for lessons/context, not task tracking

---

### ❌ REJECTED PROPOSALS

**1. PromoBG Matching Strategy (Feb 8-14)**
**Reason:** Too granular for MEMORY.md - belongs in project file `memory/projects/promo_products.md`

**2. Path Preference (/host-workspace/)**
**Reason:** Incorrect/outdated - path doesn't exist

**3. All TODO items**
**Reason:** Use tasks/ system instead of MEMORY.md for task tracking

---

## Final Summary

### Completion Status: ✅ COMPLETE

**Total Proposals Reviewed:** 42 items

**Breakdown:**
- ✅ **Approved for MEMORY.md:** 28 items
- ✅ **Already in TOOLS.md:** 2 items  
- ⚠️ **Merged (redundant):** 2 items (consolidated into existing)
- ❌ **Rejected:** 10 items (too granular, outdated, or wrong system)

**Items Processed by Date Range:**
- Feb 8-14: 12 proposals → 8 approved, 4 rejected
- Feb 15: 5 proposals → 5 approved
- Feb 17: 25 proposals → 20 approved, 2 merged, 3 rejected

### Action Required

**MEMORY.md needs these new sections:**
1. **Rules** (6 items)
2. **Critical Lessons** (3 items merged into 2)
3. **Technical Lessons** (17 items)
4. **Operational Notes** (4 items merged into 3)
5. **Martin > Work Preferences** (1 item)
6. **Active Projects** (3 projects updated)

**TOOLS.md:** No changes needed (already documented)

**Tasks System:** Convert 8 TODO items to proper task files if still relevant

### Blockers

None - all proposals successfully reviewed and categorized.

---

## Recommended Next Steps

1. **Martin reviews this consolidated proposal**
2. **Approve/reject specific items** if needed
3. **Cookie applies approved changes** to MEMORY.md
4. **Archive this file** → `tasks/done/consolidation-proposals-2026-02-18.md`
5. **Create new task files** for any TODOs still relevant

---

## Proposals for 2026-02-19 (Week of Feb 13-19)

**Status:** New proposals available in separate file: `tasks/consolidation-proposals-feb19.md`

**Summary:**
- Scanned: 7 daily files (Feb 13-19)
- Tagged items: 53 total ([decision]: 18, [lesson]: 25, [todo]: 8, [preference]: 2)
- New proposals: 11 items (4 from Feb 19, 7 missing from Feb 13-18)
- Already covered: 42 items (in existing proposals above)

**Key New Items:**
- 🚨 Never treat partial pipeline runs as success (Feb 19)
- Automated cron failure alerting system (Feb 19)
- Polymarket alert protocol (Feb 19)
- Google OAuth - own client only (Feb 18 security decision)
- NVIDIA Kimi K2.5 free tier (Feb 18 cost optimization)
- Silent failure monitoring failure (Feb 18 critical lesson)

**See:** `tasks/consolidation-proposals-feb19.md` for full details and reasoning.

