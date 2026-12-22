"""API gateway (routing/aggregation/auth) + rate limiters with shared store."""
import math
from dataclasses import dataclass, field


@dataclass
class FixedWindowLimiter:
    limit: int; window_s: float = 60.0
    counts: dict = field(default_factory=dict)
    def allow(self,client,now):
        key=(client,int(now//self.window_s))
        self.counts[key]=self.counts.get(key,0)+1
        return self.counts[key]<=self.limit
@dataclass
class TokenBucketLimiter:
    capacity: int; refill_per_s: float
    buckets: dict = field(default_factory=dict)
    def _tokens(self,client,now):
        tokens,last=self.buckets.get(client,[float(self.capacity),now])
        return min(self.capacity,tokens+(now-last)*self.refill_per_s)
    def allow(self,client,now):
        tokens=self._tokens(client,now)
        if tokens>=1:
            self.buckets[client]=[tokens-1,now]; return True
        self.buckets[client]=[tokens,now]; return False
    def retry_after_s(self,client,now):
        tokens=self._tokens(client,now)
        return 0.0 if tokens>=1 else math.ceil((1-tokens)/self.refill_per_s)
SERVICES={
    "events": lambda: {"id":"evt-1","name":"River Lights"},
    "seats": lambda: {"B12":"available","B13":"available"},
    "pricing": lambda: {"B12":75,"currency":"USD"},
}
@dataclass
class Gateway:
    limiter: object
    valid_tokens: set = field(default_factory=lambda: {"fan-token"})
    def handle(self,client,path,token=None,now=0.0):
        if token not in self.valid_tokens:
            return {"status":401,"error":"unauthorized at gateway"}
        if not self.limiter.allow(client,now):
            retry=self.limiter.retry_after_s(client,now) if hasattr(self.limiter,"retry_after_s") else 60
            return {"status":429,"error":"rate limited","retry_after_s":retry}
        if path=="/event-page":
            return {"status":200,"event":SERVICES["events"](),
                    "seats":SERVICES["seats"](),"pricing":SERVICES["pricing"]()}
        parts=[p for p in path.split("/") if p]
        if len(parts)==1 and parts[0] in SERVICES:
            return {"status":200,"data":SERVICES[parts[0]]()}
        return {"status":404,"error":"no route"}
