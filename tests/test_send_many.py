import asyncio
import json
import time

import httpx

from dispatchroom.plan import PlanEntry
from dispatchroom.send import Settings
from dispatchroom.send_many import send_one_by_one, send_at_once


SETTINGS = Settings(url="http://localhost:4000", key="re_practice")


def make_entries(count: int) -> list[PlanEntry]:
    entries: list[PlanEntry] = []
    for number in range(count):
        entries = entries + [PlanEntry(to="vendor" + str(number) + "@example.com", subject="Hello", text="Hi")]
    return entries


def addresses(entries: list[PlanEntry]) -> list[str]:
    return [entry.to for entry in entries]


class InFlight:
    def __init__(self) -> None:
        self.now = 0
        self.peak = 0


def test_one_by_one_sends_in_the_plan_order() -> None:
    entries = make_entries(24)
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(json.loads(request.content)["to"])
        return httpx.Response(200, json={"id": "email_" + str(len(seen))})

    send_one_by_one(httpx.Client(transport=httpx.MockTransport(handler)), SETTINGS, entries, 0)
    assert seen == addresses(entries)


def test_at_once_keeps_the_plan_order_when_later_answers_come_first() -> None:
    entries = make_entries(24)

    async def handler(request: httpx.Request) -> httpx.Response:
        to = json.loads(request.content)["to"]
        number = int(to.split("@")[0].replace("vendor", ""))
        await asyncio.sleep((24 - number) * 0.002)
        return httpx.Response(200, json={"id": to})

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    results = asyncio.run(send_at_once(client, SETTINGS, entries, 0, 5))
    assert [result.id for result in results] == addresses(entries)


def test_at_once_5_never_has_more_than_5_in_flight() -> None:
    entries = make_entries(24)
    flight = InFlight()

    async def handler(request: httpx.Request) -> httpx.Response:
        flight.now = flight.now + 1
        flight.peak = max(flight.peak, flight.now)
        await asyncio.sleep(0.01)
        flight.now = flight.now - 1
        return httpx.Response(200, json={"id": "email_1"})

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    asyncio.run(send_at_once(client, SETTINGS, entries, 0, 5))
    assert flight.peak == 5


def test_one_by_one_waits_the_latency_before_each_request() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"id": "email_1"})

    start = time.perf_counter()
    send_one_by_one(httpx.Client(transport=httpx.MockTransport(handler)), SETTINGS, make_entries(4), 0.05)
    assert time.perf_counter() - start >= 0.2


def test_one_422_is_reported_on_its_line_and_the_rest_are_sent() -> None:
    entries = make_entries(24)
    seen: list[str] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        to = json.loads(request.content)["to"]
        seen.append(to)
        if to == "vendor3@example.com":
            return httpx.Response(422, json={"statusCode": 422, "name": "validation_error", "message": "Missing required field: subject"})
        return httpx.Response(200, json={"id": "email_1"})

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    results = asyncio.run(send_at_once(client, SETTINGS, entries, 0, 5))
    assert len(seen) == 24
    assert results[3].problem == "The server refused the email: Missing required field: subject"
    assert [result.problem for result in results].count("") == 23
