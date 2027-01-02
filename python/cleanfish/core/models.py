"""Data that providers deliver and QML shows."""

from __future__ import annotations

import base64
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
    CLEAN_STATION = "clean_station"     # leave the station, so that it can be cleaned by hand
    CLEAR_WARNING = "clear_warning"     # confirm the current warning


#: What the station can be told to do, see RobotProvider.station_tasks
STATION_TASKS = ("empty", "wash", "dry", "stop_drying")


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
        task: What is being cleaned: "complete", "rooms", "zones" or "spots", also during a
            pause or while the mops are washed in between; None = no cleaning or unknown.
        continues: Whether Command.START continues something instead of beginning a cleaning.
        battery: Battery level in %.
        charging: E.g. "charging" or "not_charging".
        error: Name of the current error, None = no error.
        error_code: Its number.
        warning: Whether it is only a warning, e.g. a reminder to clean something.
        cleaning_mode: E.g. "sweeping_and_mopping".
        suction: E.g. "standard" or "maximum".
        humidity: How wet the mops are, e.g. "moist"; None = unknown for this model.
        wetness: Exact value behind it if it is none of those the app sets.
        washing: How often the mops are washed during a cleaning: "area:15" (every 15 m²),
            "time:20" (every 20 min), "room" (after every room) or another name; None = unknown.
        choices: Setting ("mode", "suction", "humidity" or "washing") -> values that can be chosen now, see
            RobotProvider.change. A setting that cannot be changed now is missing.
        overridden: What makes the robot ignore these settings: "cleangenius",
            "rooms" (settings per room) or None.
        cleaned_area: Area of the current cleaning in m².
        cleaning_time: Duration of the current cleaning in min.
        station: What the station does with the mops, e.g. "drying".
        detergent_low: Whether the station needs detergent soon; the robot works nevertheless.
        can_clean_station: Whether the robot knows Command.CLEAN_STATION at all; actions
            tells whether it is possible now.
        can_reset: Whether the counters of the parts can be set back now; not while the robot
            works or is paused.
        can_clean_rooms: Whether a cleaning of single rooms can begin now.
        consumables: Wearing part -> {"percent": rest in %, "hours": rest in h}.
    """

    state: str | None
    actions: frozenset[Command] = frozenset()
    task: str | None = None
    continues: bool = False
    battery: int | None = None
    charging: str | None = None
    error: str | None = None
    error_code: int | None = None
    warning: bool = False
    cleaning_mode: str | None = None
    suction: str | None = None
    humidity: str | None = None
    wetness: int | None = None
    washing: str | None = None
    choices: dict[str, tuple[str, ...]] = field(default_factory=dict)
    overridden: str | None = None
    cleaned_area: int | None = None
    cleaning_time: int | None = None
    station: str | None = None
    detergent_low: bool = False
    can_clean_station: bool = False
    can_reset: bool = False
    can_clean_rooms: bool = False
    consumables: dict[str, dict[str, int | None]] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Return all fields for QML; actions and choices become lists of strings."""
        data = asdict(self)
        data["actions"] = [c.value for c in Command if c in self.actions]
        data["choices"] = {name: list(values) for name, values in self.choices.items()}
        return data


@dataclass(frozen=True)
class Cleaning:
    """A finished cleaning. None = not recorded.

    Attributes:
        id: Identifies it among the cleanings of the robot.
        start: Start, Unix time in s.
        minutes: Duration in min.
        area: Cleaned area in m².
        kind: E.g. "cleaning" (everything), "segment_cleaning" (rooms) or "zone_cleaning".
        result: "completed", "interrupted", "manually_ended" or "failed".
        reason: Why it was interrupted, e.g. "robot_lifted".
        mop: Whether mops were attached.
        cleangenius: Whether the robot chose the settings itself.
        has_map: Whether RobotProvider.cleaning_map can be tried.
        missed: Rooms the robot did not reach: id -> reason, e.g. "blocked_by_door". Their
            names are in the map of the cleaning.
    """

    id: str
    start: int
    minutes: int | None = None
    area: int | None = None
    kind: str | None = None
    result: str | None = None
    reason: str | None = None
    mop: bool | None = None
    cleangenius: bool = False
    has_map: bool = False
    missed: dict[int, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Return all fields for QML; missed becomes a list of "room" and "reason"."""
        return asdict(self) | {"missed": _missed_list(self.missed)}


def _missed_list(missed: dict[int, str]) -> list[dict[str, Any]]:
    """Prepare rooms that were not reached for QML.

    Args:
        missed: Room id -> reason.
    """
    return [{"room": room, "reason": reason} for room, reason in missed.items()]


@dataclass(frozen=True)
class RobotMap:
    """Map of a home, ready to be drawn. Personal data, neither log nor store it.

    All positions are pixels of ``image`` from its top left corner, fractions included.

    Attributes:
        width: Width of ``image``.
        height: Height of ``image``.
        image: Rooms and walls as PNG.
        rooms: For each room "id", "name" ("" = none), "kind" (e.g. "kitchen"), "number"
            (distinguishes rooms of a kind), "x" and "y" for the label.
        robot: (x, y) or None.
        station: (x, y) or None.
        way: Lines the robot has driven as PNG for the same area as ``image``, but with finer
            pixels and a transparent background; empty without lines.
        grid: For each pixel of ``image``, row by row, the room there as character 256 + id, "."
            outside of the rooms. Empty if the rooms of this map cannot be cleaned.
        marks: Room id -> PNG of this room alone to highlight it, same size as ``image``;
            only together with ``grid``.
        active: Ids of the rooms that are cleaned now; only valid if RobotStatus.task is "rooms".
        missed: Rooms the robot did not reach in the cleaning of this map: id -> reason.
        hatching: These rooms hatched as PNG, like ``way``; empty without such rooms.
    """

    width: int
    height: int
    image: bytes = field(repr=False)
    rooms: tuple[dict[str, Any], ...] = ()
    robot: tuple[float, float] | None = None
    station: tuple[float, float] | None = None
    way: bytes = field(default=b"", repr=False)
    grid: str = field(default="", repr=False)
    marks: dict[int, bytes] = field(default_factory=dict, repr=False)
    active: tuple[int, ...] = ()
    missed: dict[int, str] = field(default_factory=dict)
    hatching: bytes = field(default=b"", repr=False)

    def to_dict(self) -> dict[str, Any]:
        """Return all fields for QML; the pictures become data URLs."""

        def place(point: tuple[float, float] | None) -> dict[str, float] | None:
            """Name the coordinates.

            Args:
                point: (x, y) or None.
            """
            return {"x": point[0], "y": point[1]} if point else None

        def url(png: bytes) -> str:
            """Pack a picture for the source of an Image.

            Args:
                png: Content, may be empty.
            """
            return "data:image/png;base64," + base64.b64encode(png).decode() if png else ""

        return {
            "width": self.width, "height": self.height,
            "image": url(self.image), "way": url(self.way),
            "hatching": url(self.hatching),
            "rooms": [{**room, "mark": url(self.marks.get(room["id"], b""))}
                      for room in self.rooms],
            "grid": self.grid, "active": list(self.active),
            "missed": _missed_list(self.missed),
            "robot": place(self.robot), "station": place(self.station),
        }
