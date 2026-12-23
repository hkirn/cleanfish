"""Data that providers deliver and QML shows."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class Command(str, Enum):
    """Commands of the app; the values are used in QML."""

    START = "start"         # start or continue a paused cleaning
    PAUSE = "pause"
    STOP = "stop"           # end the cleaning, the robot stays where it is
    DOCK = "dock"           # end the cleaning and return to the station
    LOCATE = "locate"       # make a sound


@dataclass(frozen=True)
class Robot:
    """A robot of the account.

    Attributes:
        id: Id of the provider (personal data, do not log it).
        name: Name given by the user.
        model: Model id.
        firmware: Firmware version, "" = unknown.
        online: Whether the server reaches the robot, None = unknown.
    """

    id: str
    name: str
    model: str
    firmware: str = ""
    online: bool | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return all fields for QML."""
        return asdict(self)


@dataclass(frozen=True)
class RobotStatus:
    """Status of a robot. None = not reported.

    Attributes:
        state: What the robot is doing, e.g. "sweeping".
        actions: Commands that are useful and safe now.
        battery: Battery level in %.
        charging: E.g. "charging" or "not_charging".
        error: Name of the current error, None = no error.
        error_code: Its number.
        cleaning_mode: E.g. "sweeping_and_mopping".
        suction: E.g. "standard".
        cleaned_area: Area of the current cleaning in m².
        cleaning_time: Duration of the current cleaning in min.
        station: What the station does with the mops, e.g. "drying".
        consumables: Wearing part -> {"percent": rest in %, "hours": rest in h}.
    """

    state: str | None
    actions: frozenset[Command] = frozenset()
    battery: int | None = None
    charging: str | None = None
    error: str | None = None
    error_code: int | None = None
    cleaning_mode: str | None = None
    suction: str | None = None
    cleaned_area: int | None = None
    cleaning_time: int | None = None
    station: str | None = None
    consumables: dict[str, dict[str, int | None]] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Return all fields for QML; actions become a list of strings."""
        data = asdict(self)
        data["actions"] = [c.value for c in Command if c in self.actions]
        return data
