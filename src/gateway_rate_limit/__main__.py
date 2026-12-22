from .core import FixedWindowLimiter, Gateway, TokenBucketLimiter


def main():
    gw=Gateway(TokenBucketLimiter(capacity=3,refill_per_s=1.0))
    print("aggregated /event-page:",gw.handle("fan-1","/event-page",token="fan-token",now=0))
    print("no token:",gw.handle("fan-1","/events",now=0))
    gw2=Gateway(TokenBucketLimiter(capacity=3,refill_per_s=1.0))
    print("token bucket burst:",[gw2.handle("bot","/events",token="fan-token",now=0)["status"] for _ in range(5)])
    fw=FixedWindowLimiter(limit=3,window_s=60)
    print("fixed window across boundary (3 end + 3 start = 6 in ~3s):",
          [fw.allow("bot",t) for t in (58,59,59.5,60,60.5,61)])
    tb=TokenBucketLimiter(capacity=3,refill_per_s=0.05)
    print("token bucket same times:",[tb.allow("bot",t) for t in (58,59,59.5,60,60.5,61)])
if __name__=="__main__": main()
