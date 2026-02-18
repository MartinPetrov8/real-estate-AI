# Project: Etsy Digital Products (MyCozyDesk)

*Topic/Channel: Income generation*
*Started: 2026-01-31*
*Status: Active - needs regeneration*

## Overview
Generate and sell digital products on Etsy for passive income.

## Product Ideas
- Kawaii coloring pages (Valentine's Day, seasonal)
- Wall art / printables
- Planners and organizers
- Digital invitations

## Current State
- **Shop:** MyCozyDesk (planned/existing)
- **First product:** Valentine's kawaii coloring pages
- **Status:** 🔴 First batch LOST due to sandbox persistence issue

## Key Lessons

### 🚨🚨🚨 ABSOLUTE RULE: FILE PERSISTENCE (Updated 2026-02-06) 🚨🚨🚨
**NEVER use sandbox paths. NEVER use temporary directories.**

**MANDATORY WORKFLOW FOR ALL FILE GENERATION:**
1. Write files directly to `/workspace/clawd/etsy/products/...` using `exec` with proper redirection
2. **IMMEDIATELY verify** each file exists with `ls -la <path>`
3. If file doesn't exist → STOP and fix before continuing
4. For images from API: download directly to target path, or base64 → decode to target path

**Example (correct):**
```bash
curl -o /workspace/clawd/etsy/products/seasonal/valentines-kawaii/image01.png "<url>"
ls -la /workspace/clawd/etsy/products/seasonal/valentines-kawaii/image01.png
```

**FAILED TWICE. DO NOT FAIL AGAIN. API credits are real money.**

## Next Steps
- [ ] Regenerate Valentine's coloring pages with proper persistence
- [ ] Create product listings using etsy-listings skill
- [ ] Research pricing and competition using etsy-research skill

## Log

### 2026-01-31
- Attempted first product generation: 25 Valentine's kawaii coloring pages
- Lost all images due to sandbox persistence issue
- Documented lesson for future reference

---
*Last updated: 2026-02-01*
