---
name: etsy-sales
description: Track Etsy revenue and sales data for MyCozyDesk
---

# Etsy Sales Tracking Skill - MyCozyDesk

Track revenue, analyze sales data, and generate reports.

## Capabilities
- Parse Etsy CSV exports
- Calculate revenue, fees, net profit
- Identify best-selling products
- Track trends over time
- Generate monthly/quarterly reports

## Data Input
User uploads Etsy sales CSV from: Shop Manager → Settings → Options → Download Data

## Metrics to Track
- Gross revenue
- Etsy fees (listing, transaction, payment processing)
- Net profit
- Units sold by product
- Average order value
- Best performing listings
- Sales by day/week/month

## Report Template
```markdown
# MyCozyDesk Sales Report
**Period:** [Date range]

## Summary
- Total Revenue: $X.XX
- Total Fees: $X.XX
- Net Profit: $X.XX
- Orders: X
- Units Sold: X

## Top 5 Products
| Product | Units | Revenue |
|---------|-------|---------|
| [name]  | X     | $X.XX   |

## Insights
- [Observation 1]
- [Observation 2]

## Recommendations
- [Action item 1]
- [Action item 2]
```

## Output Location
Save reports to: ~/clawd/etsy/sales/YYYY-MM-report.md

## When to Use
- Monthly sales review
- Tax preparation
- Identifying winners/losers
- Pricing strategy adjustments
