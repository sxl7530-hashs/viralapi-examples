#!/usr/bin/env python3
"""Offline demo: queue deadline, bounded 429 retry, and safe logs.

No API key or network is required. This is a boundary demonstration, not a
production distributed rate limiter.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import time
import uuid
from dataclasses import dataclass


@dataclass
class Response:
    status: int
    headers: dict[str, str]
    text: str = ""


class FakeTransport:
    def __init__(self, scenario: str):
        self.scenario = scenario
        self.calls = 0

    async def call(self, timeout_s: float) -> Response:
        self.calls += 1
        if self.scenario == "429-then-success" and self.calls == 1:
            return Response(429, {"retry-after": "0.01"})
        if self.scenario == "long-retry-after":
            return Response(429, {"retry-after": "30"})
        await asyncio.sleep(min(0.005, timeout_s))
        return Response(200, {}, "validated-result")


def parse_retry_after(value: str | None) -> float | None:
    if value is None:
        return None
    try:
        delay = float(value)
    except ValueError:
        return None
    return delay if delay >= 0 else None


def remaining(deadline: float) -> float:
    return max(0.0, deadline - time.monotonic())


def safe_event(**updates: object) -> dict[str, object]:
    event: dict[str, object] = {
        "event": "llm_attempt_finished",
        "request_id": f"req_{uuid.uuid4().hex[:12]}",
        "tenant_id_hash": "sha256:demo",
        "scenario": "ai_support",
        "model": "configured-model",
        "cost_group": "stable_official",
        "policy_version": "2026-12-25",
    }
    event.update(updates)
    return event


async def run(scenario: str, total_s: float = 0.20) -> tuple[str, int, list[dict[str, object]]]:
    deadline = time.monotonic() + total_s
    transport = FakeTransport(scenario)
    semaphore = asyncio.Semaphore(1)
    events: list[dict[str, object]] = []

    if scenario == "queue-timeout":
        await semaphore.acquire()
        release_later = asyncio.create_task(_release_after(semaphore, total_s * 2))
    else:
        release_later = None

    queue_started = time.monotonic()
    try:
        async with asyncio.timeout(remaining(deadline)):
            await semaphore.acquire()
    except TimeoutError:
        events.append(safe_event(outcome="queue_deadline_exceeded", queue_ms=round((time.monotonic()-queue_started)*1000)))
        if release_later:
            release_later.cancel()
        return "queue_deadline_exceeded", transport.calls, events

    queue_ms = round((time.monotonic() - queue_started) * 1000)
    try:
        for attempt in (1, 2):
            reserve_s = 0.02
            timeout_s = min(0.08, remaining(deadline) - reserve_s)
            if timeout_s <= 0:
                return "deadline_exhausted", transport.calls, events
            started = time.monotonic()
            response = await transport.call(timeout_s)
            event = safe_event(
                attempt=attempt,
                queue_ms=queue_ms,
                upstream_ms=round((time.monotonic() - started) * 1000),
                deadline_remaining_ms=round(remaining(deadline) * 1000),
                status_code=response.status,
                retryable=response.status in {408, 429, 502, 503, 504},
                fallback_index=0,
                billing_state="known" if response.status == 200 else "unknown",
            )
            events.append(event)
            if response.status == 200:
                return response.text, transport.calls, events
            if attempt == 2 or response.status != 429:
                return f"http_{response.status}", transport.calls, events
            delay = parse_retry_after(response.headers.get("retry-after"))
            delay = 0.05 if delay is None else delay
            if delay + reserve_s >= remaining(deadline):
                return "retry_would_exceed_deadline", transport.calls, events
            await asyncio.sleep(delay)
    finally:
        semaphore.release()
    return "unexpected", transport.calls, events


async def _release_after(semaphore: asyncio.Semaphore, delay: float) -> None:
    await asyncio.sleep(delay)
    semaphore.release()


async def self_test() -> None:
    result, calls, events = await run("429-then-success")
    assert result == "validated-result" and calls == 2 and len(events) == 2
    result, calls, _ = await run("long-retry-after")
    assert result == "retry_would_exceed_deadline" and calls == 1
    result, calls, events = await run("queue-timeout", total_s=0.03)
    assert result == "queue_deadline_exceeded" and calls == 0 and events[0]["queue_ms"] >= 20
    forbidden = {"api_key", "authorization", "prompt", "response_body"}
    assert not forbidden.intersection(events[0])
    print("SELF_TEST_OK")


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", choices=["success", "429-then-success", "long-retry-after", "queue-timeout"], default="success")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        await self_test()
        return
    result, calls, events = await run(args.scenario)
    for event in events:
        print(json.dumps(event, ensure_ascii=False, sort_keys=True))
    print(json.dumps({"result": result, "calls": calls}, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(main())
