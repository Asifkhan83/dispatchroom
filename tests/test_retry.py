import asyncio
import json
import time

import httpx
import pytest

from dispatchroom.dispatch import Dispatch
from dispatchroom.errors import StopError
from dispatchroom.plan import PlanEntry
from dispatchroom.send import NOT_RUNNING, Settings, key_for, send_one
from dispatchroom.send_many import send_at_once


DISPATCH = Dispatch("Subject: Hello vendors\nPreview: A short preview.\n\nHi there,\n")
SETTINGS = Settings(url="http://localhost:4000", key="re_practice")
TINY = [0.0, 0.0]


def answers_client(answers: list[str], seen: list[httpx.Request]) -> httpx.Client:
    # Each answer is "connect", "timeout", or a status code like "503".
    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        answer = answers[len(seen) - 1]
        if answer == "connect":
            raise httpx.ConnectError("No connection could be made", request=request)
        if answer == "timeout":
            raise httpx.ReadTimeout("Too slow", request=request)
        status = int(answer)
        if status == 200:
            return httpx.Response(200, json={"id": "email_1"})
        return httpx.Response(status, json={"statusCode": status, "name": "error", "message": "Try " + str(len(seen))})
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_no_connection_then_200_is_sent_on_the_second_try() -> None:
    seen: list[httpx.Request] = []
    result = send_one(answers_client(["connect", "200"], seen), SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert result.email.id == "email_1"
    assert len(seen) == 2


def test_timeout_then_200_is_sent_on_the_second_try() -> None:
    seen: list[httpx.Request] = []
    result = send_one(answers_client(["timeout", "200"], seen), SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert result.email.id == "email_1"
    assert len(seen) == 2


def test_429_then_200_is_sent_on_the_second_try() -> None:
    seen: list[httpx.Request] = []
    result = send_one(answers_client(["429", "200"], seen), SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert result.email.id == "email_1"
    assert len(seen) == 2


def test_503_three_times_stops_after_3_tries() -> None:
    seen: list[httpx.Request] = []
    with pytest.raises(StopError, match="The server answered 503: Try 3"):
        send_one(answers_client(["503", "503", "503"], seen), SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(seen) == 3


def test_no_connection_three_times_says_the_server_is_not_running() -> None:
    seen: list[httpx.Request] = []
    with pytest.raises(StopError) as stopped:
        send_one(answers_client(["connect", "connect", "connect"], seen), SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert str(stopped.value) == NOT_RUNNING
    assert len(seen) == 3


def test_422_is_tried_once() -> None:
    seen: list[httpx.Request] = []
    with pytest.raises(StopError, match="The server refused the email: Try 1"):
        send_one(answers_client(["422", "200"], seen), SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(seen) == 1


def test_409_is_tried_once() -> None:
    seen: list[httpx.Request] = []
    with pytest.raises(StopError, match="The server answered 409: Try 1"):
        send_one(answers_client(["409", "200"], seen), SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(seen) == 1


def test_600_is_tried_once() -> None:
    seen: list[httpx.Request] = []
    with pytest.raises(StopError, match="The server answered 600: Try 1"):
        send_one(answers_client(["600", "200"], seen), SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(seen) == 1


def test_700_is_tried_once() -> None:
    seen: list[httpx.Request] = []
    with pytest.raises(StopError, match="The server answered 700: Try 1"):
        send_one(answers_client(["700", "200"], seen), SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(seen) == 1


def test_800_is_tried_once() -> None:
    seen: list[httpx.Request] = []
    with pytest.raises(StopError, match="The server answered 800: Try 1"):
        send_one(answers_client(["800", "200"], seen), SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(seen) == 1


def test_900_is_tried_once() -> None:
    seen: list[httpx.Request] = []
    with pytest.raises(StopError, match="The server answered 900: Try 1"):
        send_one(answers_client(["900", "200"], seen), SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(seen) == 1


def test_1000_is_tried_once() -> None:
    seen: list[httpx.Request] = []
    with pytest.raises(StopError, match="The server answered 1000: Try 1"):
        send_one(answers_client(["1000", "200"], seen), SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(seen) == 1


def test_2000_is_tried_once() -> None:
    seen: list[httpx.Request] = []
    with pytest.raises(StopError, match="The server answered 2000: Try 1"):
        send_one(answers_client(["2000", "200"], seen), SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(seen) == 1


def test_3000_is_tried_once() -> None:
    seen: list[httpx.Request] = []
    with pytest.raises(StopError, match="The server answered 3000: Try 1"):
        send_one(answers_client(["3000", "200"], seen), SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(seen) == 1


def test_4000_is_tried_once() -> None:
    seen: list[httpx.Request] = []
    with pytest.raises(StopError, match="The server answered 4000: Try 1"):
        send_one(answers_client(["4000", "200"], seen), SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(seen) == 1


def test_5000_is_tried_once() -> None:
    seen: list[httpx.Request] = []
    with pytest.raises(StopError, match="The server answered 5000: Try 1"):
        send_one(answers_client(["5000", "200"], seen), SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(seen) == 1


def test_waits_grow_between_tries() -> None:
    seen: list[httpx.Request] = []
    start = time.perf_counter()
    send_one(answers_client(["503", "503", "200"], seen), SETTINGS, DISPATCH, "delivered@resend.dev", [0.01, 0.02])
    assert time.perf_counter() - start >= 0.03


def test_every_try_of_one_email_has_the_same_key() -> None:
    seen: list[httpx.Request] = []
    send_one(answers_client(["503", "connect", "200"], seen), SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    keys = [request.headers["Idempotency-Key"] for request in seen]
    assert keys[0] != ""
    assert keys == [keys[0], keys[0], keys[0]]


def test_key_differs_by_recipient_and_repeats_for_the_same_one() -> None:
    first = key_for("Hello", "Hi", "a@example.com")
    assert first == key_for("Hello", "Hi", "a@example.com")
    assert first != key_for("Hello", "Hi", "b@example.com")


def test_at_once_retries_a_503_and_keeps_the_order() -> None:
    entries: list[PlanEntry] = []
    for number in range(6):
        entries = entries + [PlanEntry(to="vendor" + str(number) + "@example.com", subject="Hello", text="Hi")]
    tries: list[str] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        to = json.loads(request.content)["to"]
        tries.append(to)
        if to == "vendor2@example.com" and tries.count(to) == 1:
            return httpx.Response(503, json={"statusCode": 503, "name": "error", "message": "Busy"})
        return httpx.Response(200, json={"id": to})

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    results = asyncio.run(send_at_once(client, SETTINGS, entries, 0, 5, TINY))
    assert [result.id for result in results] == [entry.to for entry in entries]
    assert tries.count("vendor2@example.com") == 2
