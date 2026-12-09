import json
from typing import Any, Dict, List, Mapping, Optional, Tuple, Union

import pytest
import resend
from resend.http_client import HTTPClient

from dispatchroom.dispatch import Dispatch
from dispatchroom.errors import StopError
from dispatchroom.send import Settings, NOT_RUNNING
from dispatchroom.send_resend import send_one_with_resend


DISPATCH = Dispatch("Subject: Hello vendors\nPreview: A short preview.\n\nHi {{first_name}},\n\nBody line.\n")
SETTINGS = Settings(url="http://localhost:4000", key="re_practice")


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
