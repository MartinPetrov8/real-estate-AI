# Promo Products BG

**Status:** 🟢 Active  
**Started:** 2026-02-11  
**Repo:** https://github.com/MartinPetrov8/promo_products_bg  
**Team:** Martin, Maria, Cookie  

## Current State (2026-02-14)

### Data Coverage
| Store | Products | BGN Prices | Brand | Size |
|-------|----------|------------|-------|------|
| Kaufland | ~2,700 | 1,830 (67%) | 242 brands | 62% |
| Lidl | ~1,000 | 815 (97%) | 32% | 36% |
| Billa | ~550 | 258 (47%) | 76 brands | 80% |
| **Total** | **~4,300** | **2,903 (71%)** | | |

### Matching Pipeline
- **OpenFoodFacts Match Rate:** 66.6% (3,403/5,113 products matched)
- **Cross-Store Groups:** 186 groups with price comparison
- **Export:** 2,780 products after deduplication

### Technical Stack
- **Backend:** Python scrapers, SQLite database, FastAPI
- **Frontend:** Static HTML/CSS/JS (Tailwind), GitHub Pages
- **Matching:** Transliteration + embeddings v2 (thresholds 0.80/0.70/0.65)

## Key Milestones

### Week 1 (Feb 11-14) - Foundation
- ✅ Kaufland scraper (1,207 products, HTML JSON extraction)
- ✅ Lidl scraper (53 products, embedded JSON parsing)
- ✅ Billa scraper (277 products, ssbbilla.site accessibility version)
- ✅ Database schema with prices table (normalized)
- ✅ OpenFoodFacts matching pipeline (66.6% match rate)
- ✅ Code audit system (3 independent audits per scraper)

### Blockers
- **Fantastico:** PDF brochures only - needs OCR (deferred to Phase 2)
- **GitHub Pages:** Needs Martin to enable in repo settings

## Key Decisions

| Date | Decision |
|------|----------|
| Feb 11 | Start with groceries (not niches), cross-store comparison as differentiator |
| Feb 12 | Static MVP first, API later; FastAPI backend for filtering/search |
| Feb 13 | Match by normalized name, not product codes (codes differ between scrapers) |
| Feb 13 | Two Lidl JSON files strategy (sitemap fresh + historical complete) |
| Feb 13 | GPT-4 Vision for OCR when system packages blocked |
| Feb 14 | Price sorting (descending) for old/new price; don't assume DOM order |

## Critical Learnings

1. **EUR vs BGN Trap** — JSON says `priceCurrency:"BGN"` but prices in EUR. Always verify against HTML.
2. **Audit Before Major Runs** — 3 independent audits caught RCE (pickle→JSON), circuit breaker bugs, transaction issues.
3. **Fix Root Cause, Not Symptoms** — Don't cap discounts to hide bad data; fix scrapers.
4. **Download Reference Data FIRST** — OFF has 15K Bulgarian products; download once (~3 min) not query per-item (~60+ min).

## Commits (Key)
- `a370190` - Research: Deep website analysis for all 3 stores
- `d9cb725` - Billa cleaner implementation  
- `fe6f594` - Lidl cleaner implementation
- `b89824f` - Lidl sitemap scraper with bulletproof anti-detection
- `020d9d8` - Critical fixes from audits (pickle→JSON, circuit breaker, etc.)
- `c196e09` - Import Lidl and Billa BGN prices

## Next Steps

### Immediate
1. [ ] Enable GitHub Pages (Martin)
2. [ ] Run Lidl scraper on all 876 products
3. [ ] Research Publitas API or browser automation for Billa
4. [ ] Fix Lidl/Billa save_to_db methods to use normalized schema

### Phase 2
- [ ] OCR scraper for Fantastico PDF brochures
- [ ] Add T-Market, CBA, ProMarket
- [ ] Implement "best price" comparison view (🏆 badge, green highlight)
- [ ] Price alerts system

### Technical Debt
- [ ] Re-run full pipeline with fixed scrapers
- [ ] Re-import and re-export frontend data

---

*Last updated: 2026-02-14*
