import httpx
import pytest

from dispatchroom.dispatch import Dispatch
from dispatchroom.errors import StopError
from dispatchroom.send import Settings, send_one, get_status


DISPATCH = Dispatch("Subject: Hello vendors\nPreview: A short preview.\n\nHi there,\n")
SETTINGS = Settings(url="http://localhost:4000", key="re_practice")
NOT_RUNNING = "The practice server is not running. Start it with: npx emulate@0.12.3 start --service resend"


def answering_client(seen: list[httpx.Request], status: int, message: str) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(status, json={"statusCode": status, "name": "error", "message": message})
    return httpx.Client(transport=httpx.MockTransport(handler))


def no_server_client() -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("No connection could be made", request=request)
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_422_shows_the_server_message() -> None:
    seen: list[httpx.Request] = []
    with pytest.raises(StopError, match="The server refused the email: Missing required field: subject"):
        send_one(answering_client(seen, 422, "Missing required field: subject"), SETTINGS, DISPATCH, "delivered@resend.dev")


def test_422_is_never_retried() -> None:
    seen: list[httpx.Request] = []
    with pytest.raises(StopError):
        send_one(answering_client(seen, 422, "Missing required field: subject"), SETTINGS, DISPATCH, "delivered@resend.dev")
    assert len(seen) == 1


def test_404_says_the_id_is_unknown() -> None:
    seen: list[httpx.Request] = []
    with pytest.raises(StopError, match="No email with id does-not-exist."):
        get_status(answering_client(seen, 404, "Email not found"), SETTINGS, "does-not-exist")


def test_no_server_on_send_says_how_to_start_it() -> None:
    with pytest.raises(StopError) as stopped:
        send_one(no_server_client(), SETTINGS, DISPATCH, "delivered@resend.dev", [0.0, 0.0])
    assert str(stopped.value) == NOT_RUNNING


def test_no_server_on_status_says_how_to_start_it() -> None:
    with pytest.raises(StopError) as stopped:
        get_status(no_server_client(), SETTINGS, "email_123")
    assert str(stopped.value) == NOT_RUNNING


def test_other_status_shows_code_and_message_after_3_tries() -> None:
    seen: list[httpx.Request] = []
    with pytest.raises(StopError, match="The server answered 500: Internal error"):
        send_one(answering_client(seen, 500, "Internal error"), SETTINGS, DISPATCH, "delivered@resend.dev", [0.0, 0.0])
    assert len(seen) == 3
