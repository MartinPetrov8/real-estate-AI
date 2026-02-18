# TwitterAPI.io Reference (Tier 2)

## Authentication
API key in header:
```
X-API-Key: AAAAAAAAAAAAAAAAAAAAALpv7gEAAAAAUGpTcQHWEDm2t6V9lhXj8MecijA%3DeUQ8Q9DuVVzU87KXXaPuUomkR3STvbz7o1NVz3EN0RVZhsJMb5
```

## Base URL
```
https://api.twitterapi.io/twitter
```

## Pricing
- $0.15 per 1,000 tweets
- $0.18 per 1,000 profiles
- 96% cheaper than official X API

## Endpoints

### Advanced Search (PRIMARY)
```
GET /tweet/advanced_search?query=QUERY&queryType=Latest
```

### User Timeline
```
GET /user/last_tweets?userName=USERNAME
```

### User Profile
```
GET /user/info?userName=USERNAME
```

### Tweet Replies
```
GET /tweet/replies?tweetId=TWEET_ID
```

## Search Operators
- `from:username` - Posts by user
- `to:username` - Replies to user
- `keyword1 OR keyword2` - OR
- `-keyword` - Exclude
- `#hashtag` - Hashtag
- `url:domain.com` - Links to domain
- `lang:en` - Language filter
