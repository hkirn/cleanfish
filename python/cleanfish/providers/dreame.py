"""Dreame robots via the Dreamehome cloud. The only module that knows dreame_client."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import replace
from typing import TYPE_CHECKING, Any

import dreame_client

from cleanfish import requestlog
from cleanfish.core import errors
from cleanfish.core.models import Command, Robot, RobotMap, RobotStatus
from cleanfish.core.provider import RobotProvider

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

LIBRARY_VERSION = dreame_client.__version__

# for the demo robots
MapData, MapPosition = dreame_client.VacuumMap, dreame_client.Position
MapRoom, MapTrack = dreame_client.Room, dreame_client.Track
FLOOR, WALL = dreame_client.FLOOR, dreame_client.WALL

#: Colors of the rooms; half transparent, so they fit light and dark backgrounds
_ROOM_COLORS = ((51, 154, 240), (81, 207, 102), (252, 196, 25), (240, 101, 149),
                (132, 94, 247), (34, 184, 207), (255, 146, 43), (148, 216, 45))

#: Error of the library -> error of the app; the first match counts
_ERRORS = (
    (dreame_client.AuthError, errors.LoginError),
    (dreame_client.NoConnectionError, errors.NoConnectionError),
    (dreame_client.RateLimitedError, errors.RateLimitedError),
    (dreame_client.DeviceUnavailableError, errors.UnavailableError),
    (dreame_client.NotConfirmedError, errors.NotConfirmedError),
    (dreame_client.CommandError, errors.RefusedError),
    (dreame_client.NotSupportedError, errors.NotAllowedError),
    (dreame_client.DreameError, errors.RobotError),
)

# Commands by state. States that are missing here only allow "locate": washing, emptying,
# draining, mapping and similar need special commands that the library does not have yet.
_CLEANING = {"sweeping", "mopping", "sweeping_and_mopping", "second_cleaning", "spot_cleaning"}
_READY = {"idle", "charging", "charging_completed", "smart_charging", "drying", "error"}
#: The station is busy with the mops, also if the state says something else
_STATION_BUSY = {"washing", "clean_add_water", "returning_to_drain"}
#: Washing the mops was interrupted, e.g. by an empty water tank. The state is then usually
#: "washing_paused", at first still that of the cleaning.
_STATION_PAUSED = "paused"
#: Mop humidities that the app sets; other values are shown exactly
_WETNESS_SET = {5, 16, 27}


def convert_map(data: dreame_client.VacuumMap, wall: tuple[int, int, int]) -> RobotMap:
    """Prepare a map for the app.

    Args:
        data: Map of the library.
        wall: Color of the walls.
    """

    def place(x: float, y: float) -> tuple[float, float]:
        """Convert a position to pixels of the drawing.

        Args:
            x: Position in mm.
            y: Position in mm.
        """
        across, down = data.place(x, y)
        return round(across, 1), round(down, 1)

    palette = {FLOOR: (134, 142, 150, 90), WALL: (*wall, 200)}
    for i, room in enumerate(data.rooms):
        palette[room.id] = (*_ROOM_COLORS[i % len(_ROOM_COLORS)], 130)
    rooms = []
    for room in data.rooms:
        x, y = place(room.x, room.y)
        rooms.append({"id": room.id, "name": room.name, "kind": room.kind,
                      "number": room.number, "x": x, "y": y})
    width, height = data.size
    return RobotMap(
        width, height, data.png(palette), tuple(rooms),
        robot=place(data.robot.x, data.robot.y) if data.robot else None,
        station=place(data.station.x, data.station.y) if data.station else None,
        tracks=tuple(tuple(v for point in track.points for v in place(*point))
                     for track in data.tracks))


def allowed_actions(
    state: str | None, station: str | None, charging: str | None
) -> frozenset[Command]:
    """Decide which commands are useful and safe.

    Args:
        state: State of the robot.
        station: State of the mop station or None.
        charging: Charging state or None.

    Returns:
        The commands; "locate" is always possible.
    """
    actions = {Command.LOCATE}
    if station in _STATION_BUSY:
        return frozenset(actions)
    if station == _STATION_PAUSED:
        # it does not go on by itself when the cause is gone; see DreameProvider.run
        actions |= {Command.START, Command.STOP}
    elif state in _CLEANING:
        actions |= {Command.PAUSE, Command.STOP, Command.DOCK}
    elif state == "paused":
        actions |= {Command.START, Command.STOP, Command.DOCK}
    elif state == "returning":
        # no pause: continuing a paused return needs a different command than "start"
        actions.add(Command.STOP)
    elif state in _READY:
        actions.add(Command.START)
        if charging == "not_charging" and state != "drying":
            actions.add(Command.DOCK)
    return frozenset(actions)


def can_leave_for_cleaning(state: str | None, station: str | None, charging: str | None) -> bool:
    """Tell whether the robot can leave its station, so that the user can clean it.

    Drying the mops is no obstacle: tried with a real robot, which went on afterwards.

    Args:
        state: State of the robot.
        station: State of the mop station; None = there is none.
        charging: Charging state or None.
    """
    return (state in _READY - {"error"} and station in ("idle", "drying")
            and charging in ("charging", "charging_completed"))


def possible_choices(
    state: str | None, station: str | None, modes: tuple[str, ...], suction: str | None,
    humidities: tuple[str, ...] = (),
) -> dict[str, tuple[str, ...]]:
    """Decide which settings can be changed: none during a cleaning or a pause.

    Args:
        state: State of the robot.
        station: State of the mop station or None.
        modes: Cleaning modes of the model, empty = they cannot be changed.
        suction: Current suction level or None.
        humidities: Mop humidities of the model, empty = they cannot be changed.

    Returns:
        See RobotStatus.choices.
    """
    if state not in _READY or station in _STATION_BUSY | {_STATION_PAUSED}:
        return {}
    choices = {}
    if modes:
        choices["mode"] = modes
    if suction is not None:
        choices["suction"] = dreame_client.SUCTION_LEVELS
    if humidities:
        choices["humidity"] = humidities
    return choices


@contextmanager
def _translated_errors() -> Iterator[None]:
    """Replace errors of the library by those of the app, without server texts."""
    try:
        yield
    except dreame_client.DreameError as error:
        raise next(new for old, new in _ERRORS if isinstance(error, old)) from None


class DreameProvider(RobotProvider):
    """Robots of a Dreamehome account."""

    id = "dreame"

    def __init__(
        self,
        settings: dict[str, Any],
        on_login: Callable[[dict[str, Any]], None] = lambda saved: None,
        client: Callable[..., Any] = dreame_client.DreameCloud,
    ) -> None:
        """Prepare the client.

        Args:
            settings: "username", "region" and "password" or, after a restart,
                "session".
            on_login: See the base class.
            client: Creates the cloud client, replaced in tests.
        """
        account = {"username": settings["username"].strip(), "region": settings["region"]}
        session = settings.get("session")
        self._cloud = client(
            account["username"],
            settings.get("password"),
            region=account["region"],
            session=dreame_client.Session(**session) if session else None,
            on_session=lambda new: on_login({**account, "session": new.to_dict()}),
            on_request=lambda r: requestlog.request(r.name, r.seconds, r.result, r.attempt),
        )
        self._devices: dict[str, dreame_client.Device] = {}
        self._times: dict[str, int | None] = {}     # robot id -> duration of the cleaning (min)
        #: Robot id -> duration at that time and last way of the robot, see _complete()
        self._ways: dict[str, tuple[int, tuple[dreame_client.Track, ...]]] = {}
        self._washing_paused: set[str] = set()      # ids of robots, see run()
        self._warnings: dict[str, int] = {}     # robot id -> warning that can be confirmed

    async def robots(self) -> list[Robot]:
        """See the base class."""
        with _translated_errors():
            devices = await self._cloud.list_vacuums()
        self._devices = {d.id: d for d in devices}
        return [Robot(d.id, d.name, d.model, d.firmware or "", d.online) for d in devices]

    async def status(self, robot: Robot) -> RobotStatus:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
        """
        with _translated_errors():
            s = await self._cloud.get_status(self._devices[robot.id], consumables=False)
        self._times[robot.id] = s.cleaning_time
        actions = set(allowed_actions(s.state, s.station, s.charging))
        can_clean_station = dreame_client.can_clean_station(self._devices[robot.id])
        if (can_clean_station
                and can_leave_for_cleaning(s.state, s.station, s.charging)):
            actions.add(Command.CLEAN_STATION)
        self._washing_paused.discard(robot.id)
        if s.station == _STATION_PAUSED:
            self._washing_paused.add(robot.id)
        self._warnings.pop(robot.id, None)
        if s.clearable:
            self._warnings[robot.id] = s.error_code
            actions.add(Command.CLEAR_WARNING)
        # without a value the library could not change the mode either
        modes = dreame_client.cleaning_modes(robot.model) if s.cleaning_mode else ()
        humidities = dreame_client.mop_humidity_levels(robot.model) if s.mop_humidity else ()
        overridden = "cleangenius" if s.cleangenius else "rooms" if s.room_settings else None
        return RobotStatus(
            state=s.state,
            actions=frozenset(actions),
            continues=s.state == "paused" or s.station == _STATION_PAUSED,
            battery=s.battery,
            charging=s.charging,
            error=s.error,
            error_code=s.error_code,
            warning=s.warning,
            cleaning_mode=s.cleaning_mode,
            suction="maximum" if s.max_suction else s.suction,
            humidity=s.mop_humidity,
            wetness=None if s.wetness in _WETNESS_SET else s.wetness,
            choices={} if overridden else possible_choices(
                s.state, s.station, modes, s.suction, humidities),
            overridden=overridden,
            cleaned_area=s.cleaned_area,
            cleaning_time=s.cleaning_time,
            station=s.station,
            can_clean_station=can_clean_station,
        )

    async def consumables(self, robot: Robot) -> dict[str, dict[str, int | None]]:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
        """
        with _translated_errors():
            parts = await self._cloud.get_consumables(self._devices[robot.id])
        return {name: {"percent": c.percent, "hours": c.hours} for name, c in parts.items()}

    async def map(self, robot: Robot, wall: tuple[int, int, int]) -> RobotMap:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            wall: Color of the walls.
        """
        try:
            with _translated_errors():
                data = await self._cloud.get_map(self._devices[robot.id])
        except errors.RobotError as error:
            if type(error) is errors.RobotError:    # without a more exact reason
                raise errors.NoMapError from None
            raise
        return convert_map(self._complete(robot.id, data), wall)

    def _complete(self, robot_id: str, data: dreame_client.VacuumMap) -> dreame_client.VacuumMap:
        """Add the last known way if the robot sent none during the same cleaning.

        Args:
            robot_id: Id of the robot.
            data: New map.
        """
        time = self._times.get(robot_id)
        before, tracks = self._ways.get(robot_id, (0, ()))
        # the duration starts again with a new cleaning
        kept = not data.tracks and bool(tracks) and time is not None and time >= before
        requestlog.map_loaded(len(data.tracks), kept)
        if kept:
            return replace(data, tracks=tracks)
        if data.tracks and time is not None:
            self._ways[robot_id] = time, data.tracks
        else:
            self._ways.pop(robot_id, None)
        return data

    async def run(self, robot: Robot, command: Command) -> None:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            command: What to do.
        """
        if command is Command.CLEAR_WARNING:
            if robot.id not in self._warnings:
                raise errors.NotAllowedError
            with _translated_errors():
                await self._cloud.clear_warning(self._devices[robot.id], self._warnings[robot.id])
            return
        send = {
            Command.START: (self._cloud.continue_washing if robot.id in self._washing_paused
                            else self._cloud.start),
            Command.PAUSE: self._cloud.pause,
            Command.STOP: self._cloud.stop,
            Command.DOCK: self._cloud.return_to_dock,
            Command.LOCATE: self._cloud.locate,
            Command.CLEAN_STATION: self._cloud.start_station_cleaning,
        }[command]
        with _translated_errors():
            await send(self._devices[robot.id])

    async def change(self, robot: Robot, setting: str, value: str) -> None:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            setting: "mode", "suction" or "humidity".
            value: Name used by the library.
        """
        send = {"mode": self._cloud.set_cleaning_mode, "suction": self._cloud.set_suction,
                "humidity": self._cloud.set_mop_humidity}[setting]
        try:
            with _translated_errors():
                await send(self._devices[robot.id], value)
        except errors.NotAllowedError:
            # the model has this setting, so only the interval can be the reason
            raise errors.WashIntervalError if value == "wet" else errors.NotAllowedError from None

    async def close(self) -> None:
        """See the base class."""
        await self._cloud.close()
