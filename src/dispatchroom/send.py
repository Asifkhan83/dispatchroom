import asyncio
import hashlib
import time

import httpx
from pydantic import BaseModel, ValidationError

from dispatchroom.dispatch import Dispatch
from dispatchroom.errors import StopError


class Settings(BaseModel):
    url: str
    key: str


class SentEmail(BaseModel):
    id: str


class EmailStatus(BaseModel):
    id: str
    status: str


class ServerError(BaseModel):
    message: str


NOT_RUNNING = "The practice server is not running. Start it with: npx emulate@0.12.3 start --service resend"


class SendResult:
    def __init__(self, status_code: int, email: SentEmail) -> None:
        self.status_code = status_code
        self.email = email


def read_settings(env: dict[str, str]) -> Settings:
    # The key and the address come from the environment.
    url = env.get("RESEND_API_URL", "http://localhost:4000")
    key = env.get("RESEND_API_KEY", "re_practice")
    return Settings(url=url, key=key)


def check_address(url: str) -> None:
    if httpx.URL(url).host != "localhost":
        raise StopError("Sending works only against localhost.")


def check_recipient(to: str) -> None:
    lower = to.lower()
    if not (lower.endswith("@example.com") or lower.endswith("@resend.dev")):
        raise StopError("Recipient must be at @example.com or @resend.dev.")


def headers_for(settings: Settings) -> dict[str, str]:
    return {"Authorization": "Bearer " + settings.key}


def server_message(response: httpx.Response) -> str:
    try:
        return ServerError.model_validate(response.json()).message
    except (ValueError, ValidationError):
        return response.text


def message_for(to: str, subject: str, text: str) -> dict[str, str]:
    return {"from": "onboarding@resend.dev", "to": to, "subject": subject, "text": text}


# Seconds to wait before the second and the third try.
DEFAULT_WAITS = [1.0, 2.0]
TIMED_OUT = "The server did not answer in time."


def key_for(subject: str, text: str, to: str) -> str:
    # Every send has an idempotency key: the same email always gets the same key.
    together = subject + "\n" + text + "\n" + to
    return hashlib.sha256(together.encode("utf-8")).hexdigest()


def can_succeed_later(status_code: int) -> bool:
    # Retry only what can succeed later: a 429 or a 5xx (500 to 599). Never a 4xx.
    return status_code == 429 or 500 <= status_code <= 599


def send_headers(settings: Settings, message: dict[str, str]) -> dict[str, str]:
    headers = headers_for(settings)
    headers["Idempotency-Key"] = key_for(message["subject"], message["text"], message["to"])
    return headers


def post_with_retry(client: httpx.Client, settings: Settings, message: dict[str, str], waits: list[float]) -> httpx.Response:
    headers = send_headers(settings, message)
    problem = ""
    for number in range(len(waits) + 1):
        if number > 0:
            time.sleep(waits[number - 1])
        try:
            response = client.post(settings.url + "/emails", json=message, headers=headers)
        except httpx.ConnectError:
            problem = NOT_RUNNING
            continue
        except httpx.TimeoutException:
            problem = TIMED_OUT
            continue
        if can_succeed_later(response.status_code) and number < len(waits):
            continue
        return response
    raise StopError(problem)


async def post_with_retry_async(client: httpx.AsyncClient, settings: Settings, message: dict[str, str], waits: list[float]) -> httpx.Response:
    headers = send_headers(settings, message)
    problem = ""
    for number in range(len(waits) + 1):
        if number > 0:
            await asyncio.sleep(waits[number - 1])
        try:
            response = await client.post(settings.url + "/emails", json=message, headers=headers)
        except httpx.ConnectError:
            problem = NOT_RUNNING
            continue
        except httpx.TimeoutException:
            problem = TIMED_OUT
            continue
        if can_succeed_later(response.status_code) and number < len(waits):
            continue
        return response
    raise StopError(problem)


def send_one(client: httpx.Client, settings: Settings, dispatch: Dispatch, to: str, waits: list[float] = DEFAULT_WAITS) -> SendResult:
    check_address(settings.url)
    check_recipient(to)
    message = message_for(to, dispatch.subject, dispatch.body.strip())
    response = post_with_retry(client, settings, message, waits)
    return SendResult(response.status_code, read_sent(response))


def read_sent(response: httpx.Response) -> SentEmail:
    # Each status is handled on purpose. A 4xx is never retried.
    if response.status_code == 422:
        raise StopError("The server refused the email: " + server_message(response))
    if response.status_code != 200:
        raise StopError("The server answered " + str(response.status_code) + ": " + server_message(response))
    try:
        return SentEmail.model_validate(response.json())
    except ValidationError:
        raise StopError("The server answered " + str(response.status_code) + " without an id: " + response.text)


def get_status(client: httpx.Client, settings: Settings, email_id: str) -> EmailStatus:
    check_address(settings.url)
    try:
        response = client.get(settings.url + "/emails/" + email_id, headers=headers_for(settings))
    except httpx.ConnectError:
        raise StopError(NOT_RUNNING)
    if response.status_code == 404:
        raise StopError("No email with id " + email_id + ".")
    if response.status_code != 200:
        raise StopError("The server answered " + str(response.status_code) + ": " + server_message(response))
    try:
        return EmailStatus.model_validate(response.json())
    except ValidationError:
        raise StopError("The server answered " + str(response.status_code) + " without a status: " + response.text)
