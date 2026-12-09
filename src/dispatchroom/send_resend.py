import time

import resend
from resend.exceptions import ResendError
from pydantic import ValidationError

from dispatchroom.dispatch import Dispatch
from dispatchroom.errors import StopError
from dispatchroom.send import (
    DEFAULT_WAITS,
    NOT_RUNNING,
    TIMED_OUT,
    SentEmail,
    Settings,
    can_succeed_later,
    check_address,
    check_recipient,
    key_for,
)


def stop_message(error: ResendError) -> str:
    # Each status is handled on purpose.
    if error.error_type == "HttpClientError":
        # The SDK reports a timeout and no connection the same way.
        # Only the text tells them apart.
        if "timed out" in error.message:
            return TIMED_OUT
        return NOT_RUNNING
    if str(error.code) == "422":
        return "The server refused the email: " + error.message
    return "The server answered " + str(error.code) + ": " + error.message


def can_retry(error: ResendError) -> bool:
    # Retry only what can succeed later: no connection, a 429 or a 5xx. Never a 4xx.
    if error.error_type == "HttpClientError":
        return True
    return can_succeed_later(int(error.code))


def send_one_with_resend(settings: Settings, dispatch: Dispatch, to: str, waits: list[float] = DEFAULT_WAITS) -> SentEmail:
    check_address(settings.url)
    check_recipient(to)
    # resend reads RESEND_API_URL once, when it is imported, and falls back
    # to the real https://api.resend.com. Set it from our checked settings.
    resend.api_url = settings.url
    resend.api_key = settings.key
    params: resend.Emails.SendParams = {
        "from": "onboarding@resend.dev",
        "to": to,
        "subject": dispatch.subject,
        "text": dispatch.body.strip(),
    }
    # Every send has an idempotency key: the same key as the httpx path.
    options: resend.Emails.SendOptions = {"idempotency_key": key_for(dispatch.subject, dispatch.body.strip(), to)}
    problem = ""
    for number in range(len(waits) + 1):
        if number > 0:
            time.sleep(waits[number - 1])
        try:
            answer = resend.Emails.send(params, options)
        except ResendError as error:
            problem = stop_message(error)
            if can_retry(error) and number < len(waits):
                continue
            raise StopError(problem)
        try:
            return SentEmail.model_validate(answer)
        except ValidationError:
            raise StopError("The server answered without an id: " + str(answer))
    raise StopError(problem)
