# Notes - System Design Part 1 - API Gateway and Rate Limiting (Concert Ticket App)

By Aventure Cloud

- Gateway = single entry: routing, auth, rate limiting, aggregation.
- Fixed window allows a 2x burst across the boundary; token bucket smooths it.
- 429 should carry Retry-After so clients back off politely.
- Limiter state must be shared across gateway instances or attackers rotate instances.
