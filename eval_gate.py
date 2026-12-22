import pathlib
import sys

sys.path.insert(0,str(pathlib.Path(__file__).parent/"src"))
from gateway_rate_limit.core import Gateway, TokenBucketLimiter

shared=TokenBucketLimiter(capacity=2,refill_per_s=0.01)
g1,g2=Gateway(shared),Gateway(shared)
assert g1.handle("bot","/events",token="fan-token",now=0)["status"]==200
assert g2.handle("bot","/events",token="fan-token",now=0)["status"]==200
assert g2.handle("bot","/events",token="fan-token",now=0)["status"]==429
print("PASS rate-limit bypass via second gateway instance blocked (shared store), 429 returned")
assert g1.handle("bot","/events",now=0)["status"]==401
print("PASS unauthenticated request rejected at gateway 401")
print("EVAL GATE: PASS")
