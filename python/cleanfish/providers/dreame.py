"""Dreame robots via the Dreamehome cloud. The only module that knows dreame_client."""

from __future__ import annotations

import asyncio
from contextlib import contextmanager
from typing import TYPE_CHECKING, Any

import dreame_client

from cleanfish import requestlog
from cleanfish.core import errors
from cleanfish.core.models import Cleaning, Command, Robot, RobotMap, RobotStatus
from cleanfish.core.provider import RobotProvider

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Iterator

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
    (dreame_client.NoAnswerError, errors.NoAnswerError),     # before its base class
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
#: Tasks of the library that clean something
_CLEANING_TASKS = {"complete", "rooms", "zones", "spots"}
#: The station is busy with the mops, also if the state says something else
_STATION_BUSY = {"washing", "clean_add_water", "returning_to_drain"}
#: Washing the mops was interrupted, e.g. by an empty water tank. The state is then usually
#: "washing_paused", at first still that of the cleaning.
_STATION_PAUSED = "paused"
#: Mop humidities that the app sets; other values are shown exactly
_WETNESS_SET = {5, 16, 27}

#: Distance between the intervals for the washing of the mops that can be chosen
_WASH_STEP = 5

#: Rooms that were not reached: stripes and the gaps between them. Two colors, so that it is
#: clear on every color of a room.
_MISSED_COLORS = ((240, 40, 40, 255), (0, 0, 0, 110))
#: Number of stripes along the longer side of the map
_STRIPES = 32

#: Longer side of the picture with the way in pixels
_MAX_WAY_SIZE = 2048


def convert_map(
    data: dreame_client.VacuumMap, wall: tuple[int, int, int], choose: bool = False
) -> RobotMap:
    """Prepare a map for the app.

    Args:
        data: Map of the library.
        wall: Color of the walls and of the way.
        choose: Add what is needed to choose rooms, if the map allows to clean them.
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
                      "number": room.number, "x": x, "y": y, "area": room.area})
    grid, marks = "", {}
    if choose and data.saved and data.rooms:
        ids = {room.id for room in data.rooms}
        # no character 0, it would end the text on its way to QML
        names = {n: chr(256 + n) if n in ids else "." for n in range(256)}
        grid = b"".join(data.rows()).decode("latin-1").translate(names)
        marks = {number: data.png({number: (*palette[number][:3], 220)}) for number in ids}
    width, height = data.size
    return RobotMap(
        width, height, data.png(palette), tuple(rooms),
        robot=place(data.robot.x, data.robot.y) if data.robot else None,
        station=place(data.station.x, data.station.y) if data.station else None,
        way=_draw_way(data, wall) if data.tracks else b"",
        grid=grid, marks=marks, active=data.active, missed=data.missed,
        hatching=_draw_missed(data) if data.missed else b"")


def _draw_way(data: dreame_client.VacuumMap, color: tuple[int, int, int]) -> bytes:
    """Draw the way of the robot as PNG with a transparent background.

    Args:
        data: Map of the library.
        color: Color of the lines.

    Returns:
        Picture that covers the same area as the map, but with finer pixels.
    """
    detail = max(1, min(8, _MAX_WAY_SIZE // max(data.size)))
    width, height = (side * detail for side in data.size)
    brush = max(1, detail // 2)
    line = b"\1" * brush
    pixels = bytearray(width * height)
    for track in data.tracks:
        points = [data.place(*point) for point in track.points]
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            steps = max(1, round(max(abs(x1 - x0), abs(y1 - y0)) * detail))
            for i in range(steps + 1):
                left = round((x0 + (x1 - x0) * i / steps) * detail) - brush // 2
                top = round((y0 + (y1 - y0) * i / steps) * detail) - brush // 2
                if 0 <= left <= width - brush and 0 <= top <= height - brush:
                    for row in range(top, top + brush):
                        # the library expects the lowest row first
                        start = (height - 1 - row) * width + left
                        pixels[start:start + brush] = line
    return dreame_client.VacuumMap(width, height, 1, 0, 0, pixels=bytes(pixels)).png(
        {1: (*color, 180)})


def _draw_missed(data: dreame_client.VacuumMap) -> bytes:
    """Hatch the rooms the robot did not reach.

    Args:
        data: Map of the library with such rooms.

    Returns:
        PNG that covers the same area as the map, but with finer pixels; the rest is transparent.
    """
    detail = max(1, min(8, _MAX_WAY_SIZE // max(data.size)))
    width, height = (side * detail for side in data.size)
    period = max(4, max(width, height) // _STRIPES)
    stripe = b"\1" * (period * 2 // 5)
    stripes = (stripe + b"\2" * (period - len(stripe))) * (width // period + 2)
    shifted = [int.from_bytes(stripes[i:i + width], "big") for i in range(period)]
    inside = bytes(3 if n in data.missed else 0 for n in range(256))
    rows = []
    for row in data.rows():
        fine = bytearray(width)
        for i in range(detail):
            fine[i::detail] = row.translate(inside)
        mask = int.from_bytes(fine, "big")
        for _ in range(detail):
            # 3 & color = color, 0 & color = 0; all pixels of a row at once
            rows.append((mask & shifted[len(rows) % period]).to_bytes(width, "big"))
    # the library expects the lowest row first
    return dreame_client.VacuumMap(width, height, 1, 0, 0, pixels=b"".join(reversed(rows))).png(
        {1: _MISSED_COLORS[0], 2: _MISSED_COLORS[1]})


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


def is_free(state: str | None, station: str | None) -> bool:
    """Tell whether the robot neither works nor is paused, so that settings can be changed.

    Args:
        state: State of the robot.
        station: State of the mop station or None.
    """
    return state in _READY and station not in _STATION_BUSY | {_STATION_PAUSED}


def possible_choices(
    state: str | None, station: str | None, modes: tuple[str, ...], suction: str | None,
    humidities: tuple[str, ...] = (), washings: tuple[str, ...] = (),
) -> dict[str, tuple[str, ...]]:
    """Decide which settings can be changed: none during a cleaning or a pause.

    Args:
        state: State of the robot.
        station: State of the mop station or None.
        modes: Cleaning modes of the model, empty = they cannot be changed.
        suction: Current suction level or None.
        humidities: Mop humidities of the model, empty = they cannot be changed.
        washings: Values for RobotStatus.washing, empty = it cannot be changed.

    Returns:
        See RobotStatus.choices.
    """
    if not is_free(state, station):
        return {}
    choices = {}
    if modes:
        choices["mode"] = modes
    if suction is not None:
        choices["suction"] = dreame_client.SUCTION_LEVELS
    if humidities:
        choices["humidity"] = humidities
    if washings:
        choices["washing"] = washings
    return choices


def washing_choices(model: str, wetness: int | None) -> tuple[str, ...]:
    """List how often the mops can be washed.

    Args:
        model: Model id of the robot.
        wetness: Exact mop humidity; wet mops have to be washed more often.

    Returns:
        Values for RobotStatus.washing, empty if the model does not allow to choose.
    """
    if not dreame_client.can_set_mop_washing(model):
        return ()
    values = []
    for kind in dreame_client.MOP_WASH_KINDS:
        low, high = dreame_client.mop_wash_limits(model, kind, wetness)
        values += ([f"{kind}:{n}" for n in range(low, high + 1, _WASH_STEP)] if high else [kind])
    return tuple(values)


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
        #: robot id -> ids of the rooms that can be cleaned, from the last map
        self._rooms: dict[str, set[int]] = {}
        #: robot id -> id of the cleaning -> cleaning, see history()
        self._cleanings: dict[str, dict[str, dreame_client.Cleaning]] = {}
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
        washing = s.mop_wash_kind
        if washing and s.mop_wash_interval is not None:
            washing = f"{washing}:{s.mop_wash_interval}"
        washings = washing_choices(robot.model, s.wetness) if washing else ()
        choices = possible_choices(s.state, s.station, modes, s.suction, humidities, washings)
        overridden = "cleangenius" if s.cleangenius else "rooms" if s.room_settings else None
        return RobotStatus(
            state=s.state,
            actions=frozenset(actions),
            task=s.task if s.task in _CLEANING_TASKS else None,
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
            washing=washing,
            # settings per room do not replace the washing of the mops, CleanGenius does
            choices={name: values for name, values in choices.items()
                     if not overridden or (overridden == "rooms" and name == "washing")},
            overridden=overridden,
            cleaned_area=s.cleaned_area,
            cleaning_time=s.cleaning_time,
            station=s.station,
            detergent_low=s.detergent == "low_detergent",
            can_clean_station=can_clean_station,
            can_reset=is_free(s.state, s.station),
            can_clean_rooms=is_free(s.state, s.station),
        )

    async def consumables(self, robot: Robot) -> dict[str, dict[str, int | None]]:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
        """
        with _translated_errors():
            parts = await self._cloud.get_consumables(self._devices[robot.id])
        return {name: {"percent": c.percent, "hours": c.hours} for name, c in parts.items()}

    async def station_tasks(self, robot: Robot) -> tuple[str, ...]:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
        """
        with _translated_errors():
            return await self._cloud.get_station_tasks(self._devices[robot.id])

    async def start_station_task(self, robot: Robot, task: str) -> None:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            task: Name from models.STATION_TASKS, the same as in the library.
        """
        with _translated_errors():
            await self._cloud.start_station_task(self._devices[robot.id], task)

    async def wait_for_station_task(self, robot: Robot, task: str) -> bool:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            task: The task that was sent.
        """
        with _translated_errors():
            return await self._cloud.wait_for_station_task(self._devices[robot.id], task)

    async def reset_consumable(self, robot: Robot, name: str) -> None:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            name: Key of RobotStatus.consumables.
        """
        with _translated_errors():
            await self._cloud.reset_consumable(self._devices[robot.id], name)

    async def map(self, robot: Robot, wall: tuple[int, int, int]) -> RobotMap:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            wall: Color of the walls.
        """
        data = await self._load_map(self._cloud.get_map(self._devices[robot.id]))
        requestlog.map_loaded(len(data.tracks))
        self._rooms[robot.id] = {room.id for room in data.rooms} if data.saved else set()
        # takes a moment, other operations have to go on
        return await asyncio.to_thread(convert_map, data, wall, True)

    async def _load_map(
        self, request: Awaitable[dreame_client.VacuumMap]
    ) -> dreame_client.VacuumMap:
        """Wait for a map.

        Args:
            request: Call of the library.

        Raises:
            NoMapError: There is no usable map.
        """
        try:
            with _translated_errors():
                return await request
        except errors.RobotError as error:
            if type(error) is errors.RobotError:    # without a more exact reason
                raise errors.NoMapError from None
            raise

    async def history(self, robot: Robot) -> list[Cleaning]:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
        """
        with _translated_errors():
            found = await self._cloud.get_history(self._devices[robot.id])
        self._cleanings[robot.id] = {str(c.start): c for c in found}
        return [Cleaning(
            id=str(c.start), start=c.start, minutes=c.minutes, area=c.area, kind=c.kind,
            result=c.result, reason=c.reason, mop=c.mop,
            cleangenius=c.method == "cleangenius", has_map=bool(c.file),
            missed=c.missed) for c in found]

    async def cleaning_map(
        self, robot: Robot, cleaning_id: str, wall: tuple[int, int, int]
    ) -> RobotMap:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            cleaning_id: Cleaning.id from the last :meth:`history`.
            wall: Color of the walls.
        """
        cleaning = self._cleanings.get(robot.id, {}).get(cleaning_id)
        if cleaning is None:
            raise errors.NoMapError
        data = await self._load_map(
            self._cloud.get_cleaning_map(self._devices[robot.id], cleaning))
        return await asyncio.to_thread(convert_map, data, wall)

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

    async def clean_rooms(self, robot: Robot, rooms: list[int]) -> None:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            rooms: Ids from the last map.
        """
        if not rooms or not set(rooms) <= self._rooms.get(robot.id, set()):
            raise errors.NotAllowedError
        with _translated_errors():
            await self._cloud.clean_rooms(self._devices[robot.id], rooms)

    async def change(self, robot: Robot, setting: str, value: str) -> None:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            setting: "mode", "suction", "humidity" or "washing".
            value: Name used by the library, for "washing" see RobotStatus.washing.
        """
        if setting == "washing":
            kind, _, interval = value.partition(":")
            try:
                with _translated_errors():
                    await self._cloud.set_mop_washing(
                        self._devices[robot.id], kind, int(interval) if interval else None)
            except ValueError:      # the mop humidity was changed meanwhile
                raise errors.NotAllowedError from None
            return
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
