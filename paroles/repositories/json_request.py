import json
import urllib.parse

from paroles.services.ports import ServiceUnavailable
from paroles.repositories.web_request import request_bytes


def request_json(url: str, query: dict, form: dict | None = None,
                 not_found_codes: tuple[int, ...] = ()):
    """Return the decoded JSON answer, or None for a status in not_found_codes.

    Sends a POST when there is a form. Raises ServiceUnavailable for any failure.
    """
    form_data = urllib.parse.urlencode(form).encode() if form else None
    answer = request_bytes(f"{url}?{urllib.parse.urlencode(query)}", form_data, not_found_codes)
    if answer is None:
        return None
    try:
        return json.loads(answer)
    except ValueError as error:
        raise ServiceUnavailable("The answer is not JSON") from error
