import json

import httpx
import pytest

from dispatchroom.dispatch import Dispatch
from dispatchroom.errors import StopError
from dispatchroom.send import Settings, read_settings, check_address, check_recipient, send_one


DISPATCH = Dispatch("Subject: Hello vendors\nPreview: A short preview.\n\nHi {{first_name}},\n\nBody line.\n")
SETTINGS = Settings(url="http://localhost:4000", key="re_practice")


def fake_client(seen: list[httpx.Request]) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"id": "email_123"})
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_no_environment_uses_localhost_4000_and_re_practice() -> None:
    settings = read_settings({})
    assert settings.url == "http://localhost:4000"
    assert settings.key == "re_practice"


def test_localhost_address_is_allowed() -> None:
    check_address("http://localhost:4000")


def test_real_resend_address_is_refused() -> None:
    with pytest.raises(StopError, match="Sending works only against localhost."):
        check_address("https://api.resend.com")


def test_address_that_only_starts_with_localhost_is_refused() -> None:
    with pytest.raises(StopError):
        check_address("http://localhost.evil.com")


def test_127_0_0_1_is_refused() -> None:
    with pytest.raises(StopError):
        check_address("http://127.0.0.1:4000")


def test_resend_dev_and_example_com_recipients_are_allowed() -> None:
    check_recipient("delivered@resend.dev")
    check_recipient("x@example.com")


def test_gmail_recipient_is_refused() -> None:
    with pytest.raises(StopError, match="Recipient must be at @example.com or @resend.dev."):
        check_recipient("someone@gmail.com")


def test_recipient_that_only_contains_example_com_is_refused() -> None:
    with pytest.raises(StopError):
        check_recipient("x@example.com.evil.com")


def test_uppercase_example_com_recipient_is_allowed() -> None:
    check_recipient("X@EXAMPLE.COM")


def test_send_posts_from_to_subject_text_with_bearer_key() -> None:
    seen: list[httpx.Request] = []
    send_one(fake_client(seen), SETTINGS, DISPATCH, "delivered@resend.dev")
    request = seen[0]
    assert request.method == "POST"
    assert str(request.url) == "http://localhost:4000/emails"
    assert request.headers["Authorization"] == "Bearer re_practice"
    assert json.loads(request.content) == {
        "from": "onboarding@resend.dev",
        "to": "delivered@resend.dev",
        "subject": "Hello vendors",
        "text": "Hi {{first_name}},\n\nBody line.",
    }


def test_refused_send_reaches_no_server() -> None:
    seen: list[httpx.Request] = []
    with pytest.raises(StopError):
        send_one(fake_client(seen), SETTINGS, DISPATCH, "someone@gmail.com")
    with pytest.raises(StopError):
        send_one(fake_client(seen), Settings(url="https://api.resend.com", key="re_practice"), DISPATCH, "delivered@resend.dev")
    assert seen == []
