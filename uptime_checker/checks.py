"""Check functions for URLs and TCP ports."""

import socket
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass


@dataclass
class Result:
    target: str
    ok: bool
    detail: str
    seconds: float

    def to_dict(self) -> dict:
        return asdict(self)


def check_tcp(host: str, port: int, timeout: float = 3.0) -> Result:
    """Try a TCP connection, like portcheck.sh does with /dev/tcp."""
    target = f"tcp://{host}:{port}"
    start = time.monotonic()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            pass
    except OSError as exc:
        return Result(
            target, False, f"{type(exc).__name__}: {exc}", time.monotonic() - start
        )
    return Result(target, True, "open", time.monotonic() - start)


def check_http(url: str, timeout: float = 10.0) -> Result:
    """Request a URL, like httpcheck.sh does with curl."""
    start = time.monotonic()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            code = response.status
    except urllib.error.HTTPError as exc:  # 4xx and 5xx still mean the server answered
        code = exc.code
    except (urllib.error.URLError, OSError) as exc:
        return Result(
            url, False, f"{type(exc).__name__}: {exc}", time.monotonic() - start
        )
    elapsed = time.monotonic() - start
    return Result(url, 200 <= code < 400, f"HTTP {code}", elapsed)


def run_target(text: str, timeout: float) -> Result:
    """Turn a target string into a check. Raises ValueError for bad input.

    Accepted forms: http://..., https://..., tcp:HOST:PORT
    """
    if text.startswith(("http://", "https://")):
        return check_http(text, timeout)
    if text.startswith("tcp:"):
        host, sep, port_text = text[4:].rpartition(":")
        if (
            not sep
            or not host
            or not port_text.isdigit()
            or not 1 <= int(port_text) <= 65535
        ):
            raise ValueError(f"invalid tcp target: {text} (use tcp:HOST:PORT)")
        return check_tcp(host, int(port_text), timeout)
    raise ValueError(
        f"unknown target: {text} (use http://..., https://... or tcp:HOST:PORT)"
    )
