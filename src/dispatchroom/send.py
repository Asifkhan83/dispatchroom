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


def send_one(client: httpx.Client, settings: Settings, dispatch: Dispatch, to: str) -> SendResult:
    check_address(settings.url)
    check_recipient(to)
    message = message_for(to, dispatch.subject, dispatch.body.strip())
    try:
        response = client.post(settings.url + "/emails", json=message, headers=headers_for(settings))
    except httpx.ConnectError:
        raise StopError(NOT_RUNNING)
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
