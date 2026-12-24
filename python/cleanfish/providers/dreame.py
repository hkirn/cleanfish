"""Dreame robots via the Dreamehome cloud. The only module that knows dreame_client."""

from __future__ import annotations

from contextlib import contextmanager
from typing import TYPE_CHECKING, Any

import dreame_client

from cleanfish import requestlog
from cleanfish.core import errors
from cleanfish.core.models import Command, Robot, RobotStatus
from cleanfish.core.provider import RobotProvider

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

LIBRARY_VERSION = dreame_client.__version__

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
_STATION_BUSY = {"washing", "paused", "clean_add_water", "returning_to_drain"}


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
    if state in _CLEANING:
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


def possible_choices(
    state: str | None, station: str | None, modes: tuple[str, ...], suction: str | None
) -> dict[str, tuple[str, ...]]:
    """Decide which settings can be changed: none during a cleaning or a pause.

    Args:
        state: State of the robot.
        station: State of the mop station or None.
        modes: Cleaning modes of the model, empty = they cannot be changed.
        suction: Current suction level or None.

    Returns:
        See RobotStatus.choices.
    """
    if state not in _READY or station in _STATION_BUSY:
        return {}
    choices = {}
    if modes:
        choices["mode"] = modes
    if suction is not None:
        choices["suction"] = dreame_client.SUCTION_LEVELS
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
        # without a value the library could not change the mode either
        modes = dreame_client.cleaning_modes(robot.model) if s.cleaning_mode else ()
        overridden = "cleangenius" if s.cleangenius else "rooms" if s.room_settings else None
        return RobotStatus(
            state=s.state,
            actions=allowed_actions(s.state, s.station, s.charging),
            battery=s.battery,
            charging=s.charging,
            error=s.error,
            error_code=s.error_code,
            cleaning_mode=s.cleaning_mode,
            suction="maximum" if s.max_suction else s.suction,
            choices={} if overridden else possible_choices(
                s.state, s.station, modes, s.suction),
            overridden=overridden,
            cleaned_area=s.cleaned_area,
            cleaning_time=s.cleaning_time,
            station=s.station,
        )

    async def consumables(self, robot: Robot) -> dict[str, dict[str, int | None]]:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
        """
        with _translated_errors():
            parts = await self._cloud.get_consumables(self._devices[robot.id])
        return {name: {"percent": c.percent, "hours": c.hours} for name, c in parts.items()}

    async def run(self, robot: Robot, command: Command) -> None:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            command: What to do.
        """
        send = {
            Command.START: self._cloud.start,
            Command.PAUSE: self._cloud.pause,
            Command.STOP: self._cloud.stop,
            Command.DOCK: self._cloud.return_to_dock,
            Command.LOCATE: self._cloud.locate,
        }[command]
        with _translated_errors():
            await send(self._devices[robot.id])

    async def change(self, robot: Robot, setting: str, value: str) -> None:
        """See the base class.

        Args:
            robot: Robot from :meth:`robots`.
            setting: "mode" or "suction".
            value: Name used by the library.
        """
        send = {"mode": self._cloud.set_cleaning_mode, "suction": self._cloud.set_suction}[setting]
        with _translated_errors():
            await send(self._devices[robot.id], value)

    async def close(self) -> None:
        """See the base class."""
        await self._cloud.close()
