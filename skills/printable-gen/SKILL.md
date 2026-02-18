---
name: printable-gen
description: Create print-ready digital downloads for MyCozyDesk
---

# Printable Generator Skill - MyCozyDesk

Create print-ready digital downloads for planners, wall art, and kids content.

## Product Categories

### Adult Printables
- Planners (daily, weekly, monthly, yearly)
- Trackers (habit, mood, fitness, budget)
- Wall art (quotes, minimalist, modern)
- Templates (meal planning, grocery, to-do)

### Kids Printables
- Coloring pages (animals, fantasy, vehicles, seasonal)
- Drawing templates (learn to draw, trace & color)
- Activity sheets (mazes, dot-to-dot, puzzles, word search)
- Educational (alphabet, numbers, shapes, tracing)
- Seasonal activities (holiday coloring, themed bundles)

## File Specifications

| Size | Pixels (300 DPI) | Use Case |
|------|------------------|----------|
| US Letter | 2550 x 3300 | Planners, worksheets, coloring |
| A4 | 2480 x 3508 | International versions |
| 4x6 | 1200 x 1800 | Small prints, cards |
| 5x7 | 1500 x 2100 | Invitations |
| 8x10 | 2400 x 3000 | Wall art |
| 11x14 | 3300 x 4200 | Large wall art |
| 8.5x11 | 2550 x 3300 | Standard US printable |

## Brand Guidelines - MyCozyDesk

### Adult Products
- Style: Warm, minimal, clean
- Colors: Soft neutrals, sage green (#9CAF88), warm beige (#D4C4B0), soft pink (#F2D7D9), cream (#FFF8F0)
- Fonts: Clean sans-serif headers, readable body text
- Vibe: Cozy, organized, calming

### Kids Products
- Style: Fun, friendly, engaging
- Colors: Bright but not harsh - soft primary colors
- Lines: Bold outlines for easy coloring (2-3pt stroke)
- Age-appropriate: Simple for toddlers, detailed for older kids

## Creation Tools & Methods

### Method 1: HTML/CSS to PDF (Planners, Templates)
Best for: Structured layouts, forms, planners
```html
<!DOCTYPE html>
<html>
<head>
  <style>
    @page { size: letter; margin: 0.5in; }
    body { font-family: 'Helvetica', sans-serif; }
    /* Add styles */
  </style>
</head>
<body>
  <!-- Content -->
</body>
</html>
```
Convert using browser print-to-PDF at 300 DPI.

### Method 2: SVG (Coloring Pages, Line Art)
Best for: Kids coloring pages, scalable graphics
```svg
<svg width="2550" height="3300" xmlns="http://www.w3.org/2000/svg">
  <!-- Line art with stroke-width="3" for kid-friendly coloring -->
</svg>
```

### Method 3: Canvas/Code Generation
Best for: Programmatic patterns, repeated elements

### Method 4: nano-banana (Task Automation)
Location: /home/node/clawd/skills/ (if available)
Use for: Batch processing, file organization, repetitive tasks

Check availability:
```bash
ls /home/node/clawd/skills/ | grep -i nano
```

### Method 5: External Image Generation
For complex illustrations, describe the image needed and note for manual creation or AI image tool.

## Kids Coloring Page Guidelines

### Line Art Specifications
- Stroke width: 2-4pt (thicker for younger kids)
- No fills - outlines only
- Closed shapes (easy to color inside)
- Simple backgrounds or none
- Age indicators in filename

### Age Categories
| Age | Complexity | Stroke | Details |
|-----|------------|--------|---------|
| 2-4 (Toddler) | Very simple | 4pt | Large shapes, few elements |
| 4-6 (Preschool) | Simple | 3pt | More elements, basic scenes |
| 6-8 (Early Elementary) | Medium | 2-3pt | Detailed scenes, patterns |
| 8+ (Older Kids) | Complex | 2pt | Intricate details, mandalas |

### Popular Coloring Themes
- Animals (farm, zoo, ocean, dinosaurs)
- Fantasy (unicorns, dragons, fairies, mermaids)
- Vehicles (cars, trucks, planes, trains)
- Nature (flowers, trees, seasons)
- Holidays (Christmas, Easter, Halloween, Valentine's)
- Characters (princesses, superheroes, robots)

## Seasonal Production Calendar

| Create By | For Holiday/Season |
|-----------|-------------------|
| Jan 1 | Valentine's Day (Feb 14) |
| Feb 1 | St. Patrick's, Easter |
| Mar 15 | Mother's Day, Spring |
| Apr 15 | Father's Day, Summer |
| Jun 1 | Back to School |
| Aug 1 | Halloween, Fall |
| Sep 15 | Thanksgiving |
| Oct 15 | Christmas, Hanukkah, New Year |

## File Organization

### Naming Convention
```
[category]-[product]-[theme]-[age if kids]-[size]-v[version].pdf

Examples:
planner-weekly-meal-letter-v1.pdf
coloring-dinosaurs-trex-preschool-letter-v1.pdf
wallart-quote-motivation-8x10-v1.pdf
activity-maze-halloween-elementary-letter-v1.pdf
```

### Output Locations
```
~/clawd/etsy/products/
├── planners/
├── wall-art/
├── templates/
├── trackers/
├── kids-coloring/
│   ├── animals/
│   ├── fantasy/
│   ├── vehicles/
│   ├── seasonal/
│   └── educational/
├── kids-activities/
│   ├── mazes/
│   ├── puzzles/
│   └── worksheets/
└── seasonal/
    ├── valentines/
    ├── easter/
    ├── halloween/
    └── christmas/
```

## Quality Checklist

### All Products
- [ ] 300 DPI minimum
- [ ] Correct dimensions for listed size
- [ ] Clean, professional appearance
- [ ] File size reasonable (<25MB)
- [ ] PDF/PNG as appropriate

### Kids Coloring Specific
- [ ] Lines are bold enough to see clearly
- [ ] No tiny details toddlers can't color
- [ ] Age-appropriate complexity
- [ ] Printable in black & white (no gray fills)

### Planners/Templates
- [ ] Text is readable when printed
- [ ] Checkboxes/lines properly aligned
- [ ] Enough writing space
- [ ] Works in both color and B&W printing

## Bundle Creation

Popular bundle formats:
- 10-pack coloring pages (same theme)
- Monthly planner set (12 months)
- Activity bundle (coloring + mazes + puzzles)
- Seasonal mega-pack

Bundles command higher prices: $5-15 vs $1-3 singles
