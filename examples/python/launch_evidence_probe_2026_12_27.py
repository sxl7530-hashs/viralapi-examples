#!/usr/bin/env python3
"""Offline LLM launch evidence probe: no API key or network required."""
from __future__ import annotations
import argparse, json, time, uuid
from dataclasses import dataclass

RETRYABLE={408,429,500,502,503,504}
@dataclass
class Outcome:
    status:int
    body:str=""
    sent:bool=True

class ScriptedTransport:
    def __init__(self, outcomes): self.outcomes=list(outcomes); self.calls=0
    def call(self, route, operation_id):
        self.calls+=1
        if not self.outcomes: raise RuntimeError("script exhausted")
        return self.outcomes.pop(0)

def classify(status):
    if status in (401,403): return "auth"
    if status in (400,404,422): return "contract"
    if status in (408,429): return "rate_or_timeout"
    if status>=500: return "upstream"
    return "ok" if status<300 else "unknown"

def run(outcomes, total_ms=1000, side_effect=False, fallback=True):
    transport=ScriptedTransport(outcomes); started=time.monotonic(); deadline=started+total_ms/1000
    request_id="req_"+uuid.uuid4().hex[:8]; operation_id="op_demo"
    events=[]; routes=["primary"]+(["fallback"] if fallback else [])
    for fallback_index,route in enumerate(routes):
        if time.monotonic()>=deadline: break
        outcome=transport.call(route,operation_id)
        cls=classify(outcome.status)
        event={"request_id":request_id,"operation_id":operation_id,"route":route,
               "fallback_index":fallback_index,"attempt":transport.calls,
               "status_code":outcome.status,"error_class":cls,
               "billing_status":"unknown" if outcome.sent and outcome.status>=408 else "known"}
        events.append(event)
        if 200<=outcome.status<300 and outcome.body.strip():
            return {"state":"success","calls":transport.calls,"events":events}
        if cls in ("auth","contract"):
            return {"state":"terminal_failure","calls":transport.calls,"events":events}
        if side_effect and outcome.sent and outcome.status in RETRYABLE:
            return {"state":"needs_reconciliation","calls":transport.calls,"events":events}
    return {"state":"needs_review","calls":transport.calls,"events":events}

def self_test():
    assert run([Outcome(200,"ok")])["calls"]==1
    assert run([Outcome(401)])["state"]=="terminal_failure"
    r=run([Outcome(429),Outcome(200,"ok")]); assert r["state"]=="success" and r["calls"]==2
    r=run([Outcome(504)],side_effect=True); assert r["state"]=="needs_reconciliation" and r["calls"]==1
    r=run([Outcome(503),Outcome(503)]); assert r["state"]=="needs_review" and r["calls"]==2
    print(json.dumps({"ok":True,"tests":5,"network":False},ensure_ascii=False))

def main():
    p=argparse.ArgumentParser(); p.add_argument("--self-test",action="store_true")
    p.add_argument("--scenario",choices=["success","auth","rate-limit","unknown-write","outage"],default="success")
    a=p.parse_args()
    if a.self_test: return self_test()
    cases={"success":([Outcome(200,"ok")],False),"auth":([Outcome(401)],False),
           "rate-limit":([Outcome(429),Outcome(200,"ok")],False),
           "unknown-write":([Outcome(504)],True),"outage":([Outcome(503),Outcome(503)],False)}
    outcomes,side_effect=cases[a.scenario]
    print(json.dumps(run(outcomes,side_effect=side_effect),ensure_ascii=False,indent=2))
if __name__=="__main__": main()
