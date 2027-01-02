"""Simulated robots to try the app without account and robot."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING, Any

from cleanfish.core.errors import NoMapError
from cleanfish.core.models import Cleaning, Command, Robot, RobotMap, RobotStatus
from cleanfish.core.provider import RobotProvider

from .dreame import (
    FLOOR,
    WALL,
    MapData,
    MapPosition,
    MapRoom,
    MapTrack,
    allowed_actions,
    can_leave_for_cleaning,
    convert_map,
    is_free,
    possible_choices,
    washing_choices,
)

if TYPE_CHECKING:
    from collections.abc import Callable

#: The simulation runs this many times faster than a real robot
SPEED = 20
#: Cleaning mode -> state while cleaning, simplified
_CLEANING = {"sweeping": "sweeping", "mopping": "mopping",
             "sweeping_and_mopping": "sweeping_and_mopping",
             "mopping_after_sweeping": "sweeping"}
#: Model whose choices for the washing of the mops the demo robots have
_WASHING_MODEL = "dreame.vacuum.r2469x"
#: Duration of emptying the dust box in simulated s
_EMPTYING = 200
#: State -> (duration in simulated s, next state)
_NEXT = {"returning": (120, "washing"), "washing": (180, "drying"),
         "drying": (3600, "charging_completed"), "station_cleaning": (60, "idle")}


#: Invented cleanings: (hours ago, Cleaning without id and start)
_HISTORY = (
    (20, {"minutes": 52, "area": 46, "kind": "cleaning", "result": "completed", "mop": True,
          "has_map": True}),
    (45, {"minutes": 14, "area": 12, "kind": "segment_cleaning", "result": "manually_ended",
          "mop": True, "has_map": True, "missed": {2: "blocked_by_door"}}),
    (70, {"minutes": 9, "area": 7, "kind": "cleaning", "result": "interrupted",
          "reason": "robot_lifted", "mop": False, "has_map": True}),
    (96, {"minutes": 49, "area": 45, "kind": "cleaning", "result": "completed", "mop": True,
          "cleangenius": True}),
)


def _demo_map(docked: bool, cleaned: float, rooms_now: tuple[int, ...] = (),
              missed: dict[int, str] | None = None) -> MapData:
    """Draw an invented home of 8 x 6 m: kitchen, hall and two rooms.

    Args:
        docked: The robot is in its station, else at the end of its way.
        cleaned: Duration of the cleaning in s, decides how far it has come.
        rooms_now: Ids of the rooms that are cleaned.
        missed: Rooms that were not reached.
    """
    width, height, grid = 160, 120, 50
    rooms = [(1, 0, 0, 80, 70), (2, 80, 0, 160, 50), (3, 80, 50, 160, 70), (4, 0, 70, 160, 120)]
    doors = [(76, 55, 84, 65), (110, 46, 120, 54), (90, 66, 100, 74)]
    pixels = bytearray(width * height)
    for number, x0, y0, x1, y1 in rooms:
        for y in range(y0, y1):
            for x in range(x0, x1):
                edge = x in (x0, x1 - 1) or y in (y0, y1 - 1)
                door = any(a <= x < c and b <= y < d for a, b, c, d in doors)
                pixels[y * width + x] = FLOOR if edge and door else WALL if edge else number
    way = [(5000, 3000), (4300, 3000), (3700, 3000)]
    for i in range(12):
        way += [(3700 if i % 2 == 0 else 300, 3000 - i * 220), (300 if i % 2 == 0 else 3700, 3000 - i * 220)]
    way = way[:min(len(way), int(cleaned / 60) + 1)]
    station = MapPosition(5000, 3000)
    return MapData(
        width, height, grid, 0, 0, pixels=bytes(pixels),
        rooms=(MapRoom(1, "", "kitchen", 1, 2000, 1750, 14.0),
               MapRoom(2, "", "bathroom", 1, 6000, 1250, 10.0),
               MapRoom(3, "", "corridor", 1, 7000, 3000, 4.0),
               MapRoom(4, "Demo", "room", 4, 4000, 4750, 20.0)),
        robot=station if docked else MapPosition(*way[-1]), station=station,
        tracks=(MapTrack("sweeping", tuple(way)),) if len(way) > 1 else (), saved=True,
        active=rooms_now, missed=missed or {})


class _DemoRobot:
    """State of one simulated robot."""

    def __init__(self, now: float, battery: float) -> None:
        """Create a robot that waits in its station.

        Args:
            now: Current simulated time in s.
            battery: Battery level in %.
        """
        self.state = "charging_completed" if battery >= 100 else "charging"
        self.battery = battery
        self.settings = {"mode": "sweeping_and_mopping", "suction": "standard", "humidity": "moist",
                         "washing": "area:15"}
        self.parts = {name: {"percent": percent, "hours": hours} for name, percent, hours in (
            ("main_brush", 83, 250), ("side_brush", 75, 150), ("filter", 66, 100),
            ("sensors", 5, 1))}
        self.emptied = now      # end of the last emptying of the dust box
        self.reminder = False   # to clean the washboard, after a cleaning with mops
        self.detergent_low = False
        self.rooms: tuple[int, ...] = ()        # chosen for the last cleaning, empty = all
        self.cleaned = 0.0      # duration of the cleaning in s
        self.since = now        # start of the current state
        self.last = now

    @property
    def docked(self) -> bool:
        """Whether the robot is in its station."""
        return self.state in ("charging", "charging_completed", "washing", "drying")

    def station_tasks(self) -> tuple[str, ...]:
        """Return what the station can do now, after :meth:`advance`."""
        if (self.state not in ("charging", "charging_completed", "drying")
                or self.last < self.emptied):
            return ()
        return ("empty", "wash", "stop_drying" if self.state == "drying" else "dry")

    def enter(self, state: str, now: float) -> None:
        """Change the state.

        Args:
            state: New state.
            now: Simulated time of the change in s.
        """
        self.state, self.since = state, now

    def advance(self, now: float) -> None:
        """Simulate the time since the last call.

        Args:
            now: Current simulated time in s.
        """
        while self.last < now:
            duration, following = _NEXT.get(self.state, (None, None))
            end = now if duration is None else min(now, self.since + duration)
            passed = max(0.0, end - self.last)
            if self.state in _CLEANING.values():
                self.cleaned += passed
                self.battery = max(20.0, self.battery - passed / 90)
            elif self.docked:
                self.battery = min(100.0, self.battery + passed / 60)
            self.last = max(self.last, end)
            if duration is not None and self.last >= self.since + duration:
                self.reminder = self.reminder or self.state == "washing"
                self.enter(following, self.last)
        if self.state in ("charging", "charging_completed"):
            self.state = "charging_completed" if self.battery >= 100 else "charging"

    def run(self, command: Command, now: float) -> None:
        """Carry out a command.

        Args:
            command: What to do.
            now: Current simulated time in s.
        """
        if command is Command.START:
            if self.state != "paused":
                self.cleaned, self.rooms = 0.0, ()
            self.enter(_CLEANING[self.settings["mode"]], now)
        elif command is Command.PAUSE:
            self.enter("paused", now)
        elif command is Command.STOP:
            self.enter("idle", now)
        elif command is Command.CLEAN_STATION:
            self.enter("station_cleaning", now)
        elif command is Command.CLEAR_WARNING:
            self.reminder = False
        elif command is Command.DOCK:
            self.enter("returning", now)


class DemoProvider(RobotProvider):
    """Two robots that behave like real ones, only faster."""

    id = "demo"
    has_login = False

    def __init__(
        self,
        settings: dict[str, Any],
        on_login: Callable[[dict[str, Any]], None] = lambda saved: None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        """Create the robots.

        Args:
            settings: Not used.
            on_login: Not used.
            clock: Returns the time in s, replaced in tests.
        """
        self._clock = clock
        started = int(time.time())
        self._history = [Cleaning(str(i), started - hours * 3600, **values)
                         for i, (hours, values) in enumerate(_HISTORY)]
        now = self._now()
        self._robots = {"demo1": _DemoRobot(now, 100.0), "demo2": _DemoRobot(now, 60.0)}
        self._robots["demo2"].detergent_low = True

    def _now(self) -> float:
        """Return the simulated time in s."""
        return self._clock() * SPEED

    async def robots(self) -> list[Robot]:
        """See the base class."""
        return [Robot("demo1", "Demo 1", "demo", "1.0", True),
                Robot("demo2", "Demo 2", "demo", "1.0", True)]

    async def status(self, robot: Robot) -> RobotStatus:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
        """
        r = self._robots[robot.id]
        r.advance(self._now())
        charging = ("not_charging" if not r.docked
                    else "charging_completed" if r.battery >= 100 else "charging")
        station = r.state if r.state in ("washing", "drying") else "idle"
        actions = set(allowed_actions(r.state, station, charging))
        if can_leave_for_cleaning(r.state, station, charging):
            actions.add(Command.CLEAN_STATION)
        if r.reminder:
            actions.add(Command.CLEAR_WARNING)
        return RobotStatus(
            state=r.state,
            actions=frozenset(actions),
            task=(None if r.state != "paused" and r.state not in _CLEANING.values()
                  else "rooms" if r.rooms else "complete"),
            continues=r.state == "paused",
            error="clean_mop_pad" if r.reminder else None,
            error_code=114 if r.reminder else 0,
            warning=r.reminder,
            battery=round(r.battery),
            charging=charging,
            cleaning_mode=r.settings["mode"],
            suction=r.settings["suction"],
            humidity=r.settings["humidity"],
            choices=possible_choices(r.state, station, tuple(_CLEANING), r.settings["suction"],
                                     ("slightly_dry", "moist", "wet"),
                                     washing_choices(_WASHING_MODEL,
                                                     27 if r.settings["humidity"] == "wet" else 16)),
            washing=r.settings["washing"],
            cleaned_area=int(r.cleaned / 60 * 0.9),
            cleaning_time=int(r.cleaned / 60),
            station=station,
            detergent_low=r.detergent_low,
            can_clean_station=True,
            can_reset=is_free(r.state, station),
            can_clean_rooms=is_free(r.state, station),
        )

    async def consumables(self, robot: Robot) -> dict[str, dict[str, int | None]]:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
        """
        return dict(self._robots[robot.id].parts)

    async def station_tasks(self, robot: Robot) -> tuple[str, ...]:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
        """
        r = self._robots[robot.id]
        r.advance(self._now())
        return r.station_tasks()

    async def start_station_task(self, robot: Robot, task: str) -> None:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            task: Name from models.STATION_TASKS.
        """
        now, r = self._now(), self._robots[robot.id]
        r.advance(now)
        if task == "empty":
            r.emptied = now + _EMPTYING
        else:
            r.enter({"wash": "washing", "dry": "drying", "stop_drying": "charging"}[task], now)

    async def wait_for_station_task(self, robot: Robot, task: str) -> bool:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            task: The task that was sent.
        """
        return True

    async def reset_consumable(self, robot: Robot, name: str) -> None:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            name: Key of RobotStatus.consumables.
        """
        self._robots[robot.id].parts[name] = {
            "percent": 100, "hours": {"main_brush": 300, "side_brush": 200, "filter": 150}.get(name, 30)}

    async def map(self, robot: Robot, wall: tuple[int, int, int]) -> RobotMap:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            wall: Color of the walls.
        """
        r = self._robots[robot.id]
        r.advance(self._now())
        # whoever chooses the bathroom finds its door closed
        missed = {2: "blocked_by_door"} if 2 in r.rooms else {}
        return convert_map(_demo_map(r.docked, r.cleaned, r.rooms, missed), wall, True)

    async def history(self, robot: Robot) -> list[Cleaning]:
        """See the base class; new cleanings are not added.

        Args:
            robot: Robot from :meth:`robots`.
        """
        return list(self._history)

    async def cleaning_map(
        self, robot: Robot, cleaning_id: str, wall: tuple[int, int, int]
    ) -> RobotMap:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            cleaning_id: Cleaning.id from :meth:`history`.
            wall: Color of the walls.
        """
        cleaning = next((c for c in self._history if c.id == cleaning_id and c.has_map), None)
        if cleaning is None:
            raise NoMapError
        return convert_map(_demo_map(True, cleaning.minutes * 60, missed=cleaning.missed), wall)

    async def run(self, robot: Robot, command: Command) -> None:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            command: What to do.
        """
        now = self._now()
        self._robots[robot.id].advance(now)
        self._robots[robot.id].run(command, now)

    async def clean_rooms(self, robot: Robot, rooms: list[int]) -> None:
        """See the base class; the demo robots drive as in a complete cleaning.

        Args:
            robot: Robot from :meth:`robots`.
            rooms: Ids from the map.
        """
        await self.run(robot, Command.START)
        self._robots[robot.id].rooms = tuple(rooms)

    async def change(self, robot: Robot, setting: str, value: str) -> None:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            setting: "mode", "suction", "humidity" or "washing".
            value: New value.
        """
        self._robots[robot.id].settings[setting] = value

    async def close(self) -> None:
        """Nothing to close."""
