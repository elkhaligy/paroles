import urllib.error
import urllib.request

from paroles import __version__
from paroles.application.ports import ServiceUnavailable

TIMEOUT_SECONDS = 20
MAX_ANSWER_BYTES = 10_000_000


def request_bytes(url: str, form_data: bytes | None = None,
                  not_found_codes: tuple[int, ...] = ()) -> bytes | None:
    """Return the answer, or None for a status in not_found_codes.

    Sends a POST when there is form data. Raises ServiceUnavailable for any failure.
    """
    request = urllib.request.Request(url, data=form_data,
                                     headers={"User-Agent": f"Paroles/{__version__}"})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            answer = response.read(MAX_ANSWER_BYTES + 1)
    except urllib.error.HTTPError as error:
        if error.code in not_found_codes:
            return None
        raise ServiceUnavailable(str(error)) from error
    except (OSError, ValueError) as error:
        raise ServiceUnavailable(str(error)) from error
    if len(answer) > MAX_ANSWER_BYTES:
        raise ServiceUnavailable("The answer is too large")
    return answer
