# DummyVisaTicket.com

**Status:** 🟡 In Development (delayed by Amadeus integration)
**Owner:** Martin
**Domain:** dummyvisaticket.com

---

## Business Model

Flight reservation service for visa applicants:
- Provide proof of onward travel for visa interviews
- Reservations held 3-7 days before auto-cancel
- NOT actual tickets — just confirmed reservations
- Martin has Bulgarian tour agent license (regulatory covered)

---

## Target Markets

**Routes in demand:**
- Asia/India → Europe, UK, US, Australia
- Middle East/Africa → Europe, UK, US
- Latin America → US, Europe

**Customer:** Visa applicants needing flight itinerary proof

---

## Current Blocker

**Amadeus** — Bulgarian tech support/integration is pathetic
- Need alternative reservation API providers
- Critical requirement: 3-7 day hold times

---

## Research (2026-02-07)

### Completed ✅
1. **Market validation** — TAM: $200-400M/year, 1-2M users
2. **API providers** — Duffel recommended, 7-14 day holds, $3+1%/order
3. **SEO audit** — Score 5.2/10, critical issues found
4. **Duffel pricing** — Margin analysis complete

### Files
- `dummyvisaticket/seo-audit.md` — Full SEO action items
- `dummyvisaticket/duffel-pricing.md` — Cost breakdown

### Key Findings
- **SEO Critical:** Missing meta descriptions, no schema markup
- **Duffel:** $0 to create holds, only pay when confirmed
- **Margin:** $8-10 profit at $15 price point (short-haul)

---

## 🎯 Competitive Differentiation (Morning Brief)

**What competitors (OnwardTicket, BestOnwardTicket) DON'T do:**

### 1. "Visa Protection Pass" — Free Re-Issue Guarantee
**The pain:** Customer fears: "What if my visa is rejected and I need to apply again? Do I pay $15 again?"

**Your solution:** 
- First re-issue FREE if visa rejected (within 90 days)
- Covers same passenger, new dates
- Builds trust = higher conversion

**Why it works:** Removes purchase anxiety. Competitors treat it as one-time digital goods.

### 2. "Embassy Intelligence" — Route Safety Scoring
**The pain:** Some embassies reject certain airlines or suspicious routes (e.g., ultra-cheap LCCs, obscure connections)

**Your solution:**
- Tag each offer with embassy-specific risk score
- "Safe for German embassy" / "Avoid for UKVI" labels
- Database of which airlines each embassy historically accepts

**Why it works:** Customers don't know which flights look "legit" to visa officers. You're the expert.

---

## SEO Audit #2 — 2026-02-10

**Auditor:** Opus 4.5 (Claude)
**Tool:** Web fetch + content analysis
**Previous Score:** 5.2/10 (2026-02-07)
**Current Score:** 4.8/10 ⬇️ (-0.4)

### Critical Issues (Fix ASAP)

| Issue | Impact | Fix |
|-------|--------|-----|
| **Missing Meta Description** | 🔴 High | Add `<meta name="description" content="...">` |
| **No H1 Tag** | 🔴 High | Wrap main headline in `<h1>` not plain text |
| **No Canonical URL** | 🟡 Medium | Add `<link rel="canonical" href="...">` |
| **No Open Graph Tags** | 🟡 Medium | Add OG:title, OG:description, OG:image |
| **No Schema Markup** | 🔴 High | Add LocalBusiness or Service schema |
| **No alt text on images** | 🟡 Medium | Describe images for accessibility |

### Content Analysis

**Title Tag:** "Get a verified ticket in less than 60 seconds"
- ✅ Good urgency
- ❌ Missing keywords: "visa", "flight reservation", "proof of travel"
- **Suggestion:** "Flight Reservation for Visa | Dummy Ticket | Proof of Onward Travel"

**Content Quality:** 3,826 characters
- ✅ Testimonials present
- ✅ FAQs included
- ❌ No clear value proposition above fold
- ❌ Missing target keywords in headers

**Keyword Gaps:**
- "onward ticket" — mentioned 0 times
- "visa application" — mentioned 0 times  
- "flight itinerary" — mentioned 1 time (buried)
- "schengen visa" — mentioned 1 time (testimonial only)
- "proof of onward travel" — mentioned 1 time (testimonial)

### Technical Issues

1. **No robots.txt signal** — Can't verify without browser access
2. **No sitemap.xml reference** — Can't verify without browser access
3. **Page load** — Unable to test (no browser access)

### Competitor Comparison

| Factor | DummyVisaTicket | Best Practice |
|--------|-----------------|---------------|
| Title Length | 44 chars | 50-60 chars |
| Meta Description | ❌ Missing | 150-160 chars |
| H1 Tag | ❌ Missing | 1 per page |
| Schema | ❌ None | LocalBusiness + Service |
| Keyword density | Low | 1-2% primary keyword |

### Action Items (Priority Order)

1. **Add meta description:**
   ```
   Get a verifiable flight reservation for your visa application. Real PNR code, valid 3-7 days. Accepted by embassies worldwide. From $14.99.
   ```

2. **Fix H1 structure:**
   ```html
   <h1>Flight Reservations for Visa Applications — Real PNR, Instant Delivery</h1>
   ```

3. **Add Schema.org markup:**
   ```json
   {
     "@context": "https://schema.org",
     "@type": "Service",
     "name": "Flight Reservation for Visa",
     "provider": {
       "@type": "Organization",
       "name": "DummyVisaTicket"
     },
     "areaServed": "Worldwide",
     "serviceType": "Travel Documentation"
   }
   ```

4. **Optimize for target keywords:**
   - Primary: "flight reservation for visa"
   - Secondary: "dummy ticket", "proof of onward travel", "visa flight itinerary"

---

## Next Steps

- [ ] Fix critical SEO issues (meta, H1, schema)
- [ ] Evaluate alternative providers (Duffel vs others)
- [ ] Unblock website development
- [ ] Run SEO audit #3 after fixes

---

*Created: 2026-02-07*
*SEO Audit #2: 2026-02-10*
