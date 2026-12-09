import resend
from resend.exceptions import ResendError
from pydantic import ValidationError

from dispatchroom.dispatch import Dispatch
from dispatchroom.errors import StopError
from dispatchroom.send import NOT_RUNNING, SentEmail, Settings, check_address, check_recipient


def send_one_with_resend(settings: Settings, dispatch: Dispatch, to: str) -> SentEmail:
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
    try:
        answer = resend.Emails.send(params)
    except ResendError as error:
        # Each status is handled on purpose. A 4xx is never retried.
        if error.error_type == "HttpClientError":
            raise StopError(NOT_RUNNING)
        if str(error.code) == "422":
            raise StopError("The server refused the email: " + error.message)
        raise StopError("The server answered " + str(error.code) + ": " + error.message)
    try:
        return SentEmail.model_validate(answer)
    except ValidationError:
        raise StopError("The server answered without an id: " + str(answer))
