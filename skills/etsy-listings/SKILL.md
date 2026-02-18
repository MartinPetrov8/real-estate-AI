---
name: etsy-listings
description: Generate SEO-optimized Etsy listings for MyCozyDesk
---

# Etsy Listing Writer Skill - MyCozyDesk

Generate SEO-optimized, trend-adaptive Etsy listings.

## Core Principle
Listings must adapt to:
- Current trends (from research)
- Seasonal relevance
- Target audience (adults vs kids/parents)
- Product category

## Title Formula (140 chars max)

### Adult Products
```
[Primary Keyword] | [Secondary Keyword] | [Format] | [Benefit/Audience]
```
Examples:
- "Weekly Meal Planner Printable | Digital Download | Grocery List PDF | Meal Prep"
- "Minimalist Daily Planner 2026 | Printable PDF | Productivity Organizer | Instant Download"

### Kids Products
```
[Product Type] for Kids | [Theme] | [Age Range] | [Format]
```
Examples:
- "Dinosaur Coloring Pages for Kids | Printable PDF | Preschool Activities | Instant Download"
- "Unicorn Coloring Book Bundle | 20 Pages | Girls Ages 4-8 | Digital Download"

### Seasonal Products
```
[Holiday] [Product] | [Keyword] | [Format] | [Audience]
```
Examples:
- "Valentine's Day Coloring Pages | Kids Printable | Heart Crafts | Instant Download"
- "Christmas Planner Printable | Holiday Organizer | Gift List PDF | December Planner"

## Tags Strategy (13 tags, max 20 chars each)

### Always Include (3-4 tags)
- printable
- digital download
- instant download
- PDF (if applicable)

### Category Tags (3-4 tags)
**Planners:** planner, organizer, tracker, journal
**Wall Art:** wall art, home decor, printable art
**Kids Coloring:** coloring pages, kids activity, coloring book
**Kids Activities:** activity sheets, worksheets, kids printable

### Niche/Theme Tags (3-4 tags)
Based on specific product - pull from research findings

### Seasonal Tags (2-3 tags when relevant)
- valentines day
- easter printable
- christmas coloring
- back to school

### Trend Tags (1-2 tags)
Adapt based on current viral/trending keywords from research

## Dynamic Tag Selection

Before writing tags, check:
1. ~/clawd/etsy/research/ for latest keyword findings
2. Current season/upcoming holidays
3. What competitors are using
```
RESEARCH CHECK:
- Read latest research file for trending keywords
- Incorporate high-opportunity keywords
- Balance between popular (traffic) and niche (conversion)
```

## Description Templates

### Adult Products (Planners/Templates)
```markdown
✨ [HOOK - What problem does this solve?]

Introducing the [Product Name] - your new favorite way to [benefit].

📋 WHAT'S INCLUDED:
- [Number] page printable PDF
- US Letter size (8.5" x 11")
- A4 size included
- Instant digital download

🖨️ HOW TO USE:
1. Purchase and download instantly
2. Print at home or at a print shop
3. Start organizing your [area of life]!

📐 SPECIFICATIONS:
- Format: PDF
- Size: US Letter & A4
- Resolution: 300 DPI (print quality)
- Color: [Color scheme]

💝 PERFECT FOR:
- [Use case 1]
- [Use case 2]
- [Use case 3]

⬇️ INSTANT DOWNLOAD
No physical item will be shipped. After purchase, download your files immediately from your Etsy purchases page.

Thank you for visiting MyCozyDesk! Questions? Message me anytime 💌
```

### Kids Products (Coloring/Activities)
```markdown
🎨 [FUN HOOK about the product]

Keep your little ones entertained with these adorable [theme] [product type]!

🦕 WHAT'S INCLUDED:
- [Number] unique [coloring pages/activities]
- Age-appropriate designs for [age range]
- Thick lines perfect for little hands
- Instant digital download

👶 PERFECT FOR AGES: [Age range]

🖍️ GREAT FOR:
- Quiet time activities
- Rainy day entertainment  
- Birthday party activities
- Road trip entertainment
- Classroom use
- Homeschool activities

🖨️ EASY TO PRINT:
- US Letter size (8.5" x 11")
- Print at home on regular paper
- Black and white for easy printing
- Print as many copies as you need!

📋 FILE DETAILS:
- Format: PDF
- Pages: [Number]
- Resolution: 300 DPI
- Instant download after purchase

⭐ PARENTS LOVE IT:
No screens needed! These printables keep kids engaged while developing fine motor skills and creativity.

⬇️ INSTANT DOWNLOAD - No waiting, no shipping!

Thank you for shopping at MyCozyDesk! 🏠
```

### Seasonal Products
```markdown
[SEASONAL EMOJI] [HOLIDAY] [PRODUCT TYPE] [SEASONAL EMOJI]

Get ready for [Holiday] with this [adjective] [product]!

[Continue with appropriate template above, adding seasonal context]

🗓️ [HOLIDAY] IS COMING:
Order now for instant download - no shipping delays!
Perfect for [seasonal activity 1], [seasonal activity 2], and [seasonal activity 3].

[Rest of listing...]
```

## Pricing Guidelines

| Product Type | Single | Bundle (5-10) | Mega Bundle (15+) |
|--------------|--------|---------------|-------------------|
| Coloring Page | $1.50-2.50 | $4.99-7.99 | $9.99-14.99 |
| Planner (basic) | $2.99-4.99 | $7.99-12.99 | $14.99-19.99 |
| Planner (detailed) | $4.99-7.99 | $12.99-19.99 | $24.99-34.99 |
| Wall Art | $2.99-4.99 | $9.99-14.99 | N/A |
| Activity Bundle | N/A | $5.99-9.99 | $12.99-19.99 |

**Pricing Strategy:**
- New shops: Price slightly lower to build reviews
- Seasonal items: Can price 10-20% higher during peak
- Bundles: Always better value than singles combined

## Trend Adaptation Process

### Before Writing Any Listing:

1. **Check Research Folder**
```
Read: ~/clawd/etsy/research/[latest files]
Extract: Trending keywords, competitor insights, seasonal relevance
```

2. **Identify Current Opportunities**
- What holiday is within 60 days?
- What's trending on social media?
- What keywords have low competition?

3. **Adapt Template**
- Insert trending keywords naturally
- Adjust description hooks for current relevance
- Update tags with fresh opportunities

### Seasonal Listing Calendar

| Listing Prep | For Event | Keywords to Add |
|--------------|-----------|-----------------|
| Jan 1-10 | Valentine's Day | valentine, love, hearts, February |
| Feb 1-15 | Easter/Spring | easter, spring, bunny, pastel |
| Apr 1-15 | Mother's Day | mom, mother, gift for her |
| May 1-15 | Father's Day | dad, father, gift for him |
| Jun 1-15 | Summer/July 4th | summer, patriotic, freedom |
| Jul 15-Aug 1 | Back to School | school, teacher, classroom |
| Sep 1-15 | Halloween/Fall | halloween, fall, autumn, spooky |
| Oct 15-Nov 1 | Thanksgiving | thanksgiving, grateful, fall |
| Nov 1-15 | Christmas/Holidays | christmas, holiday, winter, santa |

## Output Format

Save all listing drafts to: ~/clawd/etsy/listings/drafts/[product-name].md
```markdown
# Listing: [Product Name]
**Created:** YYYY-MM-DD
**Category:** [planners/kids-coloring/wall-art/etc]
**Seasonal Relevance:** [None/Holiday name]

## Title (X/140 characters)
[Title here]

## Tags (13 total)
1. [tag]
2. [tag]
...
13. [tag]

## Price
$X.XX

## Description
[Full description]

## Files to Upload
- [filename1.pdf] - [description]
- [filename2.pdf] - [description]

## Mockup Notes
[Any notes for product photos/mockups]

## Keywords from Research
[Note which trending keywords were incorporated]
```

## Listing Optimization Tips

1. **Front-load keywords** - Most important words at start of title
2. **Use all 13 tags** - Never leave tags empty
3. **Natural keyword integration** - Don't stuff, write for humans
4. **Update seasonally** - Refresh listings before peak seasons
5. **Test variations** - A/B test titles on underperforming listings
