from gateway_rate_limit.core import FixedWindowLimiter, Gateway, TokenBucketLimiter


def test_aggregation():
    r=Gateway(TokenBucketLimiter(10,1)).handle("c","/event-page",token="fan-token",now=0)
    assert r["status"]==200 and r["seats"]["B12"]=="available" and r["pricing"]["B12"]==75
def test_auth_reject():
    assert Gateway(TokenBucketLimiter(10,1)).handle("c","/events",now=0)["status"]==401
def test_route_404():
    assert Gateway(TokenBucketLimiter(10,1)).handle("c","/admin",token="fan-token",now=0)["status"]==404
def test_single_service_route():
    r=Gateway(TokenBucketLimiter(10,1)).handle("c","/pricing",token="fan-token",now=0)
    assert r["data"]["currency"]=="USD"
def test_fixed_window_limit():
    fw=FixedWindowLimiter(limit=3,window_s=60)
    assert [fw.allow("c",1) for _ in range(4)]==[True,True,True,False]
def test_fixed_window_boundary_burst():
    fw=FixedWindowLimiter(limit=3,window_s=60)
    assert sum(fw.allow("c",t) for t in (58,59,59.5,60,60.5,61))==6
def test_token_bucket_blocks_burst():
    tb=TokenBucketLimiter(capacity=3,refill_per_s=0.05)
    assert sum(tb.allow("c",t) for t in (58,59,59.5,60,60.5,61))==3
def test_token_bucket_refills():
    tb=TokenBucketLimiter(capacity=2,refill_per_s=1.0)
    assert tb.allow("c",0) and tb.allow("c",0) and not tb.allow("c",0)
    assert tb.allow("c",1.0)
def test_429_retry_after():
    gw=Gateway(TokenBucketLimiter(capacity=1,refill_per_s=0.5))
    gw.handle("c","/events",token="fan-token",now=0)
    r=gw.handle("c","/events",token="fan-token",now=0)
    assert r["status"]==429 and r["retry_after_s"]>=1
def test_shared_store_across_gateways():
    shared=TokenBucketLimiter(capacity=2,refill_per_s=0.01)
    g1,g2=Gateway(shared),Gateway(shared)
    assert g1.handle("bot","/events",token="fan-token",now=0)["status"]==200
    assert g2.handle("bot","/events",token="fan-token",now=0)["status"]==200
    assert g1.handle("bot","/events",token="fan-token",now=0)["status"]==429
def test_per_client_isolation():
    tb=TokenBucketLimiter(capacity=1,refill_per_s=0.01)
    assert tb.allow("a",0) and tb.allow("b",0) and not tb.allow("a",0)
