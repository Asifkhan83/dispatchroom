import json
from typing import Any, Dict, List, Mapping, Optional, Tuple, Union

import pytest
import resend
from resend.http_client import HTTPClient

from dispatchroom.dispatch import Dispatch
from dispatchroom.errors import StopError
from dispatchroom.send import Settings, NOT_RUNNING, TIMED_OUT, key_for
from dispatchroom.send_resend import send_one_with_resend


DISPATCH = Dispatch("Subject: Hello vendors\nPreview: A short preview.\n\nHi {{first_name}},\n\nBody line.\n")
SETTINGS = Settings(url="http://localhost:4000", key="re_practice")
TINY = [0.0, 0.0]


class FakeServer(HTTPClient):
    def __init__(self, status: int, answer: dict[str, Any]) -> None:
        self.status = status
        self.answer = answer
        self.seen: list[dict[str, Any]] = []

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        json: Optional[Union[Dict[str, object], List[object]]] = None,
        files: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, str]] = None,
    ) -> Tuple[bytes, int, Mapping[str, str]]:
        self.seen.append({"method": method, "url": url, "headers": dict(headers), "json": json})
        body = dumps(self.answer)
        return body, self.status, {"content-type": "application/json"}


class NoServer(HTTPClient):
    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        json: Optional[Union[Dict[str, object], List[object]]] = None,
        files: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, str]] = None,
    ) -> Tuple[bytes, int, Mapping[str, str]]:
        raise RuntimeError("Request failed: connection refused")


class AnswersServer(HTTPClient):
    # Each answer is "connect", "timeout", or a status code like "503".
    def __init__(self, answers: list[str]) -> None:
        self.answers = answers
        self.seen: list[dict[str, Any]] = []

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        json: Optional[Union[Dict[str, object], List[object]]] = None,
        files: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, str]] = None,
    ) -> Tuple[bytes, int, Mapping[str, str]]:
        self.seen.append({"method": method, "url": url, "headers": dict(headers), "json": json})
        answer = self.answers[len(self.seen) - 1]
        if answer == "connect":
            raise RuntimeError("Request failed: connection refused")
        if answer == "timeout":
            raise RuntimeError("Request failed: Read timed out.")
        status = int(answer)
        if status == 200:
            return dumps({"id": "email_1"}), 200, {"content-type": "application/json"}
        body = {"statusCode": status, "name": "error", "message": "Try " + str(len(self.seen))}
        return dumps(body), status, {"content-type": "application/json"}


def dumps(answer: dict[str, Any]) -> bytes:
    return json.dumps(answer).encode("utf-8")


def use(monkeypatch: pytest.MonkeyPatch, client: HTTPClient) -> None:
    monkeypatch.setattr(resend, "default_http_client", client)


def test_resend_posts_the_same_request_as_httpx(monkeypatch: pytest.MonkeyPatch) -> None:
    server = FakeServer(200, {"id": "email_123"})
    use(monkeypatch, server)
    result = send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev")
    request = server.seen[0]
    assert result.id == "email_123"
    assert request["method"] == "post"
    assert request["url"] == "http://localhost:4000/emails"
    assert request["headers"]["Authorization"] == "Bearer re_practice"
    assert request["json"] == {
        "from": "onboarding@resend.dev",
        "to": "delivered@resend.dev",
        "subject": "Hello vendors",
        "text": "Hi {{first_name}},\n\nBody line.",
    }


def test_resend_refused_send_reaches_no_server(monkeypatch: pytest.MonkeyPatch) -> None:
    server = FakeServer(200, {"id": "email_123"})
    use(monkeypatch, server)
    with pytest.raises(StopError, match="Recipient must be at @example.com or @resend.dev."):
        send_one_with_resend(SETTINGS, DISPATCH, "someone@gmail.com")
    with pytest.raises(StopError, match="Sending works only against localhost."):
        send_one_with_resend(Settings(url="https://api.resend.com", key="re_practice"), DISPATCH, "delivered@resend.dev")
    assert server.seen == []


def test_resend_422_shows_the_server_message_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = FakeServer(422, {"statusCode": 422, "name": "validation_error", "message": "Missing required field: subject"})
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server refused the email: Missing required field: subject"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev")
    assert len(server.seen) == 1


def test_resend_no_server_says_how_to_start_it(monkeypatch: pytest.MonkeyPatch) -> None:
    use(monkeypatch, NoServer())
    with pytest.raises(StopError) as stopped:
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev")
    assert str(stopped.value) == NOT_RUNNING


def test_resend_no_connection_then_200_is_sent_on_the_second_try(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["connect", "200"])
    use(monkeypatch, server)
    result = send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert result.id == "email_1"
    assert len(server.seen) == 2


def test_resend_timeout_then_200_is_sent_on_the_second_try(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["timeout", "200"])
    use(monkeypatch, server)
    result = send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert result.id == "email_1"
    assert len(server.seen) == 2


def test_resend_429_then_200_is_sent_on_the_second_try(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["429", "200"])
    use(monkeypatch, server)
    result = send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert result.id == "email_1"
    assert len(server.seen) == 2


def test_resend_500_then_200_is_sent_on_the_second_try(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["500", "200"])
    use(monkeypatch, server)
    result = send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert result.id == "email_1"
    assert len(server.seen) == 2


def test_resend_501_then_200_is_sent_on_the_second_try(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["501", "200"])
    use(monkeypatch, server)
    result = send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert result.id == "email_1"
    assert len(server.seen) == 2


def test_resend_502_then_200_is_sent_on_the_second_try(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["502", "200"])
    use(monkeypatch, server)
    result = send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert result.id == "email_1"
    assert len(server.seen) == 2


def test_resend_503_then_200_is_sent_on_the_second_try(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["503", "200"])
    use(monkeypatch, server)
    result = send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert result.id == "email_1"
    assert len(server.seen) == 2


def test_resend_504_then_200_is_sent_on_the_second_try(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["504", "200"])
    use(monkeypatch, server)
    result = send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert result.id == "email_1"
    assert len(server.seen) == 2


def test_resend_505_then_200_is_sent_on_the_second_try(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["505", "200"])
    use(monkeypatch, server)
    result = send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert result.id == "email_1"
    assert len(server.seen) == 2


def test_resend_507_then_200_is_sent_on_the_second_try(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["507", "200"])
    use(monkeypatch, server)
    result = send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert result.id == "email_1"
    assert len(server.seen) == 2


def test_resend_508_then_200_is_sent_on_the_second_try(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["508", "200"])
    use(monkeypatch, server)
    result = send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert result.id == "email_1"
    assert len(server.seen) == 2


def test_resend_511_then_200_is_sent_on_the_second_try(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["511", "200"])
    use(monkeypatch, server)
    result = send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert result.id == "email_1"
    assert len(server.seen) == 2


def test_resend_599_then_200_is_sent_on_the_second_try(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["599", "200"])
    use(monkeypatch, server)
    result = send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert result.id == "email_1"
    assert len(server.seen) == 2


def test_resend_429_three_times_stops_after_3_tries(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["429", "429", "429"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 429: Try 3"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 3


def test_resend_503_three_times_stops_after_3_tries(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["503", "503", "503"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 503: Try 3"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 3


def test_resend_no_connection_three_times_says_the_server_is_not_running(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["connect", "connect", "connect"])
    use(monkeypatch, server)
    with pytest.raises(StopError) as stopped:
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert str(stopped.value) == NOT_RUNNING
    assert len(server.seen) == 3


def test_resend_timeout_three_times_says_the_server_did_not_answer_in_time(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["timeout", "timeout", "timeout"])
    use(monkeypatch, server)
    with pytest.raises(StopError) as stopped:
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert str(stopped.value) == TIMED_OUT
    assert len(server.seen) == 3


def test_resend_410_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["410", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 410: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_413_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["413", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 413: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_415_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["415", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 415: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_418_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["418", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 418: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_422_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["422", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server refused the email: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_400_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["400", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 400: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_401_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["401", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 401: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_403_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["403", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 403: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_404_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["404", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 404: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_408_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["408", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 408: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_409_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["409", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 409: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_499_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["499", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 499: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_600_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["600", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 600: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_700_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["700", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 700: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_800_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["800", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 800: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_900_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["900", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 900: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_1000_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["1000", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 1000: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_2000_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["2000", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 2000: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_3000_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["3000", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 3000: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_4000_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["4000", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 4000: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_5000_is_tried_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["5000", "200"])
    use(monkeypatch, server)
    with pytest.raises(StopError, match="The server answered 5000: Try 1"):
        send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    assert len(server.seen) == 1


def test_resend_every_try_of_one_email_has_the_same_key(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["503", "connect", "200"])
    use(monkeypatch, server)
    send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    keys = [request["headers"].get("Idempotency-Key", "") for request in server.seen]
    assert keys[0] != ""
    assert keys == [keys[0], keys[0], keys[0]]


def test_resend_key_matches_the_httpx_key(monkeypatch: pytest.MonkeyPatch) -> None:
    server = AnswersServer(["200"])
    use(monkeypatch, server)
    send_one_with_resend(SETTINGS, DISPATCH, "delivered@resend.dev", TINY)
    expected = key_for("Hello vendors", "Hi {{first_name}},\n\nBody line.", "delivered@resend.dev")
    assert server.seen[0]["headers"].get("Idempotency-Key") == expected
