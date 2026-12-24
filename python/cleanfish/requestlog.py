"""Optional log of the requests to the cloud, for troubleshooting. Off by default.

One line per attempt with name, duration and result, and the state of the robot, written to
``~/.local/share/org.cleanfish/cleanfish/requests.log``, the private data folder of the
app. Only names, durations, codes and states are written: no account, tokens, robot id or name
and no answers of the server.
"""

from __future__ import annotations

import logging
import logging.handlers
import os
from pathlib import Path
from typing import Any

FILE_NAME = "requests.log"
MAX_BYTES = 250_000     # of each of the two files
SHOWN_LINES = 300

_log = logging.getLogger("cleanfish.requests")
_log.propagate = False  # not into the system log
_log.setLevel(logging.INFO)
_handler: logging.Handler | None = None


def _paths() -> list[Path]:
    """Return the older and the current log file; they need not exist."""
    base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    path = base / "org.cleanfish" / "cleanfish" / FILE_NAME
    return [path.with_name(FILE_NAME + ".1"), path]


def configure(enabled: bool) -> None:
    """Switch the log on or off; does nothing if it is already so.

    Args:
        enabled: True = write the log.

    Raises:
        OSError: The file cannot be written.
    """
    global _handler
    if enabled and _handler is None:
        path = _paths()[1]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.parent.chmod(0o700)
        handler = logging.handlers.RotatingFileHandler(
            path, maxBytes=MAX_BYTES, backupCount=1, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s  %(message)s", "%Y-%m-%d %H:%M:%S"))
        _log.addHandler(handler)
        _handler = handler
        _log.info("log switched on")
    elif not enabled and _handler is not None:
        _log.info("log switched off")
        _log.removeHandler(_handler)
        _handler.close()
        _handler = None


def request(name: str, seconds: float, result: str, attempt: int) -> None:
    """Log one attempt of a request.

    Args:
        name: What was requested, without personal data.
        seconds: Duration.
        result: Codes or the kind of failure, no server text.
        attempt: 1 = first attempt.
    """
    if _handler is not None:
        again = f"  (attempt {attempt})" if attempt > 1 else ""
        _log.info("%5.1f s  %s: %s%s", seconds, name, result, again)


def failure(operation: str, code: str) -> None:
    """Log an error that the app shows.

    Args:
        operation: What has failed, see backend.py.
        code: Error code of the app.
    """
    if _handler is not None:
        _log.info("error     %s: %s", operation, code)


def map_loaded(lines: int, kept: bool) -> None:
    """Write how much of the way a new map contains; nothing else of the map.

    Args:
        lines: Number of lines the robot sent.
        kept: The app shows the lines of the map before instead.
    """
    if _handler is not None:
        _log.info("map       %d lines%s", lines, ", the ones before are shown" if kept else "")


def state(robot: str | None, station: str | None, error: str | None = None,
          error_code: int | None = None) -> None:
    """Log what the robot has reported.

    Args:
        robot: State of the robot, e.g. "paused".
        station: State of the mop station.
        error: Name of the error that the robot reports, None = no error.
        error_code: Its number.
    """
    if _handler is not None:
        problem = f", error {error_code} {error}" if error else ""
        _log.info("state     %s, station %s%s", robot, station, problem)


def clear() -> None:
    """Delete the log; it goes on if it is switched on.

    Raises:
        OSError: A file cannot be deleted or written.
    """
    enabled = _handler is not None
    configure(False)
    for path in _paths():
        path.unlink(missing_ok=True)
    configure(enabled)


def content() -> dict[str, Any]:
    """Return what the pages show.

    Returns:
        "path" and "size" (bytes, both files) and "text", the last SHOWN_LINES lines.
    """
    texts = [p.read_text(encoding="utf-8", errors="replace") for p in _paths() if p.exists()]
    text = "".join(texts)
    return {"path": str(_paths()[1]), "size": len(text.encode()),
            "text": "\n".join(text.splitlines()[-SHOWN_LINES:])}
