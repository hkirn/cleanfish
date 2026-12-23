"""Simulated robots to try the app without account and robot."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING, Any

from cleanfish.core.models import Command, Robot, RobotStatus
from cleanfish.core.provider import RobotProvider

from .dreame import allowed_actions

if TYPE_CHECKING:
    from collections.abc import Callable

#: The simulation runs this many times faster than a real robot
SPEED = 20
#: State -> (duration in simulated s, next state)
_NEXT = {"returning": (120, "washing"), "washing": (180, "drying"),
         "drying": (3600, "charging_completed")}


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
        self.cleaned = 0.0      # duration of the cleaning in s
        self.since = now        # start of the current state
        self.last = now

    @property
    def docked(self) -> bool:
        """Whether the robot is in its station."""
        return self.state in ("charging", "charging_completed", "washing", "drying")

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
            if self.state == "sweeping_and_mopping":
                self.cleaned += passed
                self.battery = max(20.0, self.battery - passed / 90)
            elif self.docked:
                self.battery = min(100.0, self.battery + passed / 60)
            self.last = max(self.last, end)
            if duration is not None and self.last >= self.since + duration:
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
                self.cleaned = 0.0
            self.enter("sweeping_and_mopping", now)
        elif command is Command.PAUSE:
            self.enter("paused", now)
        elif command is Command.STOP:
            self.enter("idle", now)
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
        now = self._now()
        self._robots = {"demo1": _DemoRobot(now, 100.0), "demo2": _DemoRobot(now, 60.0)}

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
        return RobotStatus(
            state=r.state,
            actions=allowed_actions(r.state, station, charging),
            battery=round(r.battery),
            charging=charging,
            cleaning_mode="sweeping_and_mopping",
            suction="standard",
            cleaned_area=int(r.cleaned / 60 * 0.9),
            cleaning_time=int(r.cleaned / 60),
            station=station,
            consumables={
                "main_brush": {"percent": 83, "hours": 250},
                "side_brush": {"percent": 75, "hours": 150},
                "filter": {"percent": 66, "hours": 100},
                "sensors": {"percent": 5, "hours": 1},
            },
        )

    async def run(self, robot: Robot, command: Command) -> None:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            command: What to do.
        """
        now = self._now()
        self._robots[robot.id].advance(now)
        self._robots[robot.id].run(command, now)

    async def close(self) -> None:
        """Nothing to close."""
