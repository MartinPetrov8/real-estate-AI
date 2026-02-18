# FxTwitter API Reference (Tier 1 - FREE)

## Overview
Free single tweet lookups. **NO SEARCH** - only fetches by tweet ID.

## Authentication
None required.

## Endpoints

### Tweet Lookup
```
GET https://api.fxtwitter.com/:screen_name/status/:tweet_id
```

Example:
```bash
curl -s "https://api.fxtwitter.com/elonmusk/status/1234567890"
```

### User Lookup
```
GET https://api.fxtwitter.com/:screen_name
```

## Use Cases
- Fetch tweet details when you have the ID
- Get quoted tweet content
- Free thread expansion (if you have tweet IDs)
