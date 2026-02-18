---
name: etsy-research
description: Research Etsy trends, seasonal opportunities, and competitor analysis for MyCozyDesk
---

# Etsy Research Skill - MyCozyDesk

Comprehensive research for Etsy digital printables: trends, seasonal, viral, and niche-specific.

## Product Categories We Sell
- Digital planners & organizers
- Printable wall art
- Kids coloring pages & drawing templates
- Activity sheets for children
- Templates (meal planners, budgets, trackers)
- Seasonal & holiday printables

## Research Types

### 1. Seasonal/Holiday Research (HIGH PRIORITY)
Always check what's coming in the next 30-60 days:

| Month | Key Dates to Research |
|-------|----------------------|
| January | New Year, organization, goal setting |
| February | Valentine's Day, Presidents Day |
| March | St Patrick's, Spring, Easter prep |
| April | Easter, Earth Day, Spring cleaning |
| May | Mother's Day, Teacher Appreciation, graduation |
| June | Father's Day, Summer, end of school |
| July | 4th of July, Summer activities |
| August | Back to school |
| September | Fall, Labor Day, back to school |
| October | Halloween, Fall decor |
| November | Thanksgiving, Black Friday, Christmas prep |
| December | Christmas, Hanukkah, New Year prep |

**Seasonal Query Examples:**
- "valentine printables for kids 2026"
- "easter coloring pages trending etsy"
- "back to school planner digital download"

### 2. Viral/Trending Research
Check what's blowing up RIGHT NOW:

**Sources to check:**
- Pinterest Predicts (annual trends)
- TikTok trending hashtags (via Brave search)
- Reddit r/Etsy, r/sidehustle, r/printables
- Instagram reels trends
- X/Twitter trends page (via browser)

**Viral Query Examples:**
- "tiktok viral planner 2026"
- "pinterest predicts 2026 printables"
- "reddit what's selling on etsy this week"

### 3. Kids Content Research (NICHE FOCUS)
- Coloring pages by theme (animals, dinosaurs, unicorns, vehicles)
- Educational worksheets (alphabet, numbers, tracing)
- Activity bundles (mazes, dot-to-dot, puzzles)
- Seasonal kids activities

**Kids Query Examples:**
- "best selling kids coloring pages etsy"
- "educational printables preschool trending"
- "kids activity sheets digital download popular"

### 4. Competitor Research
- Top shops in our niches
- Pricing strategies
- Listing optimization tactics
- Visual style trends

## Research Standards

### Pricing
- **Always use USD ($)** — no euros, no pounds, dollars only
- Include price ranges for singles AND bundles

### Visual Specifics (CRITICAL)
Don't just describe *what* is selling — describe *how it looks*. Every research report must include:

**Colors:**
- Exact color palettes trending (e.g., "dusty pink #E8B4B8, sage green #9CAF88, cream #FFF8E7")
- Color combinations that work (e.g., "pastel rainbow", "earth tones", "bold primary")
- What to avoid (e.g., "neon colors underperforming in wall art")

**Shapes & Forms:**
- Line thickness (thick/bold for toddlers, fine/detailed for adults)
- Style (minimalist, detailed, cartoon, realistic, kawaii, boho)
- Layout patterns (centered, scattered, border frames, full-bleed)

**Typography (if applicable):**
- Font styles selling (script, sans-serif, hand-lettered)
- Text placement trends

**Overall Aesthetic:**
- Mood (cozy, playful, elegant, whimsical, modern)
- Target demographic visual preferences
- What makes bestsellers stand out visually

**Example Visual Analysis:**
> "Valentine wall art bestsellers use: dusty rose + burgundy + cream palette, minimalist heart outlines (not filled), thin elegant lines, script fonts for quotes, lots of white space. Avoid: busy patterns, neon pinks, clip-art style hearts."

## Tool Usage

### Brave Search API (Fast) - USE FIRST
```bash
curl -s "https://api.search.brave.com/res/v1/web/search?q=QUERY" \
  -H "X-Subscription-Token: $BRAVE_API_KEY"
```

### Browser (Deep Dives)
- Etsy bestseller pages
- X trends: x.com/explore/tabs/trending
- Pinterest: pinterest.com/today/
- Full Reddit threads

## Research Workflow

### Daily Quick Check (5 min)
1. Brave search: "etsy trending today [current month] 2026"
2. Note any viral opportunities

### Weekly Deep Dive (30 min)
1. Seasonal check: What's 30-60 days out?
2. Competitor scan: Top 5 shops in target niche
3. Viral scan: TikTok/Pinterest/Reddit mentions
4. Kids content trends

### Monthly Planning
1. Map out next 2 months of seasonal content
2. Identify 3-5 new product opportunities
3. Review what's working/not working

## Output Format

Save all research to: ~/clawd/etsy/research/YYYY-MM-DD-[type]-[topic].md

Example filenames:
- 2026-01-30-seasonal-valentines.md
- 2026-01-30-viral-tiktok-trends.md
- 2026-01-30-kids-coloring-analysis.md
- 2026-01-30-competitor-planners.md

## Research Report Template
```markdown
# [Research Type]: [Topic]
**Date:** YYYY-MM-DD
**Relevance Window:** [e.g., "Next 30 days" or "Valentine's Day Feb 14"]

## Key Findings
1. [Finding 1]
2. [Finding 2]
3. [Finding 3]

## Visual Analysis (REQUIRED)

### Color Palette
- Primary colors: [hex codes or descriptive names]
- Accent colors: [hex codes or descriptive names]
- What to avoid: [colors that underperform]

### Style & Forms
- Line style: [thick/thin, bold/delicate]
- Overall aesthetic: [minimalist/detailed/kawaii/boho/etc.]
- Layout patterns: [centered/scattered/framed/etc.]

### Typography (if applicable)
- Font styles: [script/sans/hand-lettered]
- Text placement: [where text works best]

### Mood & Feel
- Target vibe: [cozy/playful/elegant/whimsical]
- What makes bestsellers stand out visually

## Product Opportunities
| Product Idea | Priority | Price (USD) | Why Now |
|--------------|----------|-------------|---------|
| [idea] | High/Med/Low | $X.XX | [reason] |

## Price Ranges (USD)
- Singles: $X.XX - $X.XX
- Bundles: $X.XX - $X.XX

## Keywords Discovered
- keyword1
- keyword2

## Competitor Insights
- [Shop name]: [what they're doing well]

## Action Items
- [ ] Create [product]
- [ ] Research more on [topic]

## Sources
- [URL 1]
- [URL 2]
```
