import json
import urllib.error
import urllib.parse
import urllib.request

from paroles import __version__
from paroles.core.models import ServiceError


def fetch_json(url, params, form=None, missing=()):
    """Return parsed JSON, or None for a status code listed in `missing`."""
    data = urllib.parse.urlencode(form).encode() if form else None
    request = urllib.request.Request(f"{url}?{urllib.parse.urlencode(params)}", data=data,
                                     headers={"User-Agent": f"Paroles/{__version__}"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.load(response)
    except urllib.error.HTTPError as err:
        if err.code in missing:
            return None
        raise ServiceError(str(err)) from err
    except (OSError, ValueError) as err:
        raise ServiceError(str(err)) from err
