"""Settings of the app, stored as JSON in the Sailjail config directory.

No login data in here, see secretstore.py.
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

LOG = logging.getLogger(__name__)

#: Name -> default value; the type of the default is the only one accepted
DEFAULTS: dict[str, Any] = {
    "interval": 15,             # seconds between two automatic refreshes
    "confirm_start": False,     # time to cancel before a new cleaning starts
    "request_log": False,       # write requestlog.py
    "robot": "",                # id of the robot shown last
    "saved_login": False,       # there is a login in Sailfish Secrets
}


def default_path() -> Path:
    """Return the path of the settings file."""
    base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return base / "org.cleanfish" / "cleanfish" / "settings.json"


class Config:
    """The settings; every change is written at once."""

    def __init__(self, path: Path | None = None) -> None:
        """Read the settings; missing or unusable ones get their default.

        Args:
            path: File, None = :func:`default_path`.
        """
        self._path = path or default_path()
        try:
            stored = json.loads(self._path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            stored = {}
        except (OSError, ValueError) as error:
            LOG.warning("settings not readable: %s", type(error).__name__)
            stored = {}
        if not isinstance(stored, dict):
            stored = {}
        self._values = {name: stored[name] if type(stored.get(name)) is type(default) else default
                        for name, default in DEFAULTS.items()}

    def __getitem__(self, name: str) -> Any:
        """Return a setting.

        Args:
            name: Key of DEFAULTS.
        """
        return self._values[name]

    def to_dict(self) -> dict[str, Any]:
        """Return a copy of all settings."""
        return dict(self._values)

    def set(self, name: str, value: Any) -> None:
        """Change a setting and write the file, readable for the user only.

        Args:
            name: Key of DEFAULTS.
            value: New value of the same type as the default.

        Raises:
            ValueError: Unknown name or wrong type.
            OSError: The file could not be written; the value counts until the end.
        """
        if name not in DEFAULTS or type(value) is not type(DEFAULTS[name]):
            raise ValueError(f"invalid setting {name!r}")
        if self._values[name] == value:
            return
        self._values[name] = value
        self._path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        new = self._path.with_suffix(".new")
        with open(os.open(new, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w",
                  encoding="utf-8") as file:
            json.dump(self._values, file, indent=2)
            file.flush()
            os.fsync(file.fileno())
        new.replace(self._path)
