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


def send_one(client: httpx.Client, settings: Settings, dispatch: Dispatch, to: str) -> SendResult:
    check_address(settings.url)
    check_recipient(to)
    message = {
        "from": "onboarding@resend.dev",
        "to": to,
        "subject": dispatch.subject,
        "text": dispatch.body.strip(),
    }
    response = client.post(settings.url + "/emails", json=message, headers=headers_for(settings))
    try:
        email = SentEmail.model_validate(response.json())
    except ValidationError:
        raise StopError("The server answered " + str(response.status_code) + " without an id: " + response.text)
    return SendResult(response.status_code, email)


def get_status(client: httpx.Client, settings: Settings, email_id: str) -> EmailStatus:
    check_address(settings.url)
    response = client.get(settings.url + "/emails/" + email_id, headers=headers_for(settings))
    try:
        return EmailStatus.model_validate(response.json())
    except ValidationError:
        raise StopError("The server answered " + str(response.status_code) + " without a status: " + response.text)
