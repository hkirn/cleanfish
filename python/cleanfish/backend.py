"""Bridge between QML (PyOtherSide) and the neutral core.

QML calls the plain functions at the bottom. They return immediately; the work
runs on an asyncio loop in a background thread and answers with events:

===============  ===========================================================
event            payload
===============  ===========================================================
``busy``         (bool running)
``loggedIn``     (list of robots, see core.models.Robot)
``robot``        (dict of the selected robot)
``status``       (dict, see core.models.RobotStatus)
``map``          (dict, see core.models.RobotMap)
``history``      (list of the last cleanings, see core.models.Cleaning)
``cleaningMap``  (str id of the cleaning, dict like ``map``)
``station``      (list of what the station can do now, see core.models.STATION_TASKS)
``commandDone``  (str command, setting, "station_" + task or "reset_" + part) the robot has confirmed it, or the status
                 shows that it was carried out although the answer was missing
``loggedOut``    ()
``account``      (dict username, region) of a saved login that has expired
``savedLogin``   (bool exists) whether a login is stored for the next start
``error``        (str code, str operation), codes see core.errors, or "internal";
                 operation: "login", "restore", "select", "refresh", "logout",
                 "save", "map", "history", "cleaning_map:" + id of the cleaning, "station" or
                 like ``commandDone``
===============  ===========================================================

The password only exists in memory. If the user wants to stay logged in, the
tokens are stored in Sailfish Secrets. Every renewal replaces them, so the new ones
are written at once, independent of the running operation.
"""

from __future__ import annotations

import asyncio
import json
import logging
import platform
import threading
import time
from dataclasses import replace
from typing import TYPE_CHECKING, Any

from cleanfish import __version__, licenses, requestlog
from cleanfish.config import Config
from cleanfish.core.errors import (
    LoginError,
    LoginLockedError,
    NoRobotError,
    NotAllowedError,
    NotArrivedError,
    NotConfirmedError,
    NotReleasedError,
    NotSavedError,
    NotStartedError,
    RobotError,
)
from cleanfish.core.models import Command
from cleanfish.providers import PROVIDERS
from cleanfish.providers.dreame import LIBRARY_VERSION
from cleanfish.secretstore import SecretsError, SecretsLockedError, SecretStore

if TYPE_CHECKING:
    from collections.abc import Callable, Coroutine
    from concurrent.futures import Future

    from cleanfish.core.models import Robot, RobotStatus
    from cleanfish.core.provider import RobotProvider

LOG = logging.getLogger(__name__)


def _send_to_qml(event: str, *args: Any) -> None:
    """Send an event to QML.

    Args:
        event: Name, see the table at the top.
        args: Payload.
    """
    import pyotherside  # only available inside the app

    pyotherside.send(event, *args)


def _color(text: str) -> tuple[int, int, int]:
    """Convert a color of QML.

    Args:
        text: "#rrggbb" or "#aarrggbb".
    """
    return tuple(bytes.fromhex(text[-6:]))


class Backend:
    """State and operations behind the user interface."""

    #: Seconds until the status is read after a command or a changed setting, then until
    #: each new try if that fails
    follow_up_delays = (3.0, 5.0, 5.0, 10.0)
    #: A status older than this (s) is read again before a command is checked
    status_max_age = 20.0
    #: Seconds until the consumables are read again, after a success and after a failure
    consumables_interval = 600.0
    consumables_retry = 60.0

    def __init__(
        self,
        send: Callable[..., None] = _send_to_qml,
        providers: dict[str, type[RobotProvider]] = PROVIDERS,
        config: Config | None = None,
        store: SecretStore | None = None,
    ) -> None:
        """Start the background loop.

        Args:
            send: Called as ``send(event, *payload)`` from the background thread.
            providers: Id -> provider class, replaced in tests.
            config: Settings, None = the ones of the app.
            store: Protected storage, None = Sailfish Secrets.
        """
        self._send = send
        self._providers = providers
        self.config = config or Config()
        self._store = store or SecretStore()
        self._keep = False                      # store the current login
        self._login_data: str | None = None     # newest login as JSON
        self._stored: str | None = None         # what the storage contains, if known
        self._store_lock = asyncio.Lock()       # one access to the storage at a time
        self._saving: set[asyncio.Task[None]] = set()
        self._provider: RobotProvider | None = None
        self._robots: dict[str, Robot] = {}
        self._robot: Robot | None = None
        self._status: RobotStatus | None = None
        self._status_time = 0.0         # time.monotonic() of the last status
        self._consumables: dict[str, dict[str, int | None]] = {}
        self._consumables_due = 0.0     # time.monotonic() of the next reading
        self._follow_up: asyncio.TimerHandle | None = None
        self._following = False         # the status after a command is still missing
        #: Command without an answer: name, test of a new status whether it was carried
        #: out, time.monotonic() from which on a status can show this
        self._unclear: tuple[str, Callable[[RobotStatus], bool], float] | None = None
        self._lock = asyncio.Lock()     # one operation at a time
        self._loop = asyncio.new_event_loop()
        self._thread = threading.Thread(
            target=self._loop.run_forever, name="cleanfish-loop", daemon=True)
        self._thread.start()

    def _submit(self, operation: str, work: Coroutine[Any, Any, None]) -> Future[None]:
        """Run an operation in the background after the ones before it.

        Args:
            operation: Name for the error event.
            work: What to do.

        Returns:
            Future that is done when the operation has ended, also after an error.
        """

        async def run() -> None:
            """Do the work and report busy state and errors."""
            async with self._lock:
                self._send("busy", True)
                try:
                    await work
                except Exception as error:  # noqa: BLE001 - never lose an error
                    code = error.code if isinstance(error, RobotError) else "internal"
                    LOG.warning("%s failed: %s", operation, type(error).__name__,
                                exc_info=code == "internal")
                    requestlog.failure(operation, code)
                    if isinstance(error, LoginError) and operation != "login":
                        await self._expire()
                    self._send("error", code, operation)
                finally:
                    self._send("busy", False)

        return asyncio.run_coroutine_threadsafe(run(), self._loop)

    # ---- saved login -----------------------------------------------------
    def _set_config(self, name: str, value: Any) -> None:
        """Change a setting; a file that cannot be written is only logged.

        Args:
            name: Key of config.DEFAULTS.
            value: New value.
        """
        try:
            self.config.set(name, value)
        except OSError as error:
            LOG.warning("settings not written: %s", type(error).__name__)

    def _login_changed(self, provider_id: str, saved: dict[str, Any]) -> None:
        """Take over new tokens and store them if wanted.

        Args:
            provider_id: Key of the providers.
            saved: Settings to continue with.
        """
        self._login_data = json.dumps({"provider": provider_id, "settings": saved})
        if self._keep:
            self._save_soon()

    def _save_soon(self) -> None:
        """Start storing the newest login; the user may have to release the storage."""
        task = self._loop.create_task(self._save())
        self._saving.add(task)
        task.add_done_callback(self._saving.discard)

    async def _save(self) -> None:
        """Store the newest login unless that has happened or it was forgotten."""
        async with self._store_lock:
            data = self._login_data
            if not self._keep or data is None or data == self._stored:
                return
            self._stored = None
            try:
                await asyncio.to_thread(self._store.write, data)
            except SecretsError as error:
                LOG.warning("login not stored: %s", error)
                # what is still stored may contain tokens that no longer work
                self._send("error", NotSavedError.code, "save")
                return
            self._stored = data
            if self._keep:      # else a logout is waiting to delete it
                self._set_config("saved_login", True)
                self._send("savedLogin", True)

    async def _forget(self) -> None:
        """Delete the stored login.

        Raises:
            NotSavedError: It could not be deleted, but is not used any more.
        """
        self._keep = False
        self._login_data = None
        async with self._store_lock:
            existed = self.config["saved_login"] or self._stored is not None
            self._stored = None
            self._set_config("saved_login", False)
            self._send("savedLogin", False)
            if existed:
                try:
                    await asyncio.to_thread(self._store.delete)
                except SecretsError as error:
                    LOG.warning("login not deleted: %s", error)
                    raise NotSavedError from None

    async def _expire(self) -> None:
        """Forget a login that the server refuses, but let QML fill in the form."""
        if self._login_data:
            settings = json.loads(self._login_data)["settings"]
            self._send("account", {k: settings.get(k, "") for k in ("username", "region")})
        await self._close()
        try:
            await self._forget()
        except NotSavedError:
            pass    # already logged; the refused login is not used any more

    async def _restore(self, ask: bool) -> None:
        """Continue with the saved login.

        Args:
            ask: The system may ask for the device lock.

        Raises:
            LoginLockedError: It would have to ask, but must not.
            NotReleasedError: The storage gave no login.
        """
        if self._login_data is None:    # else: a try before got no connection
            try:
                data = await asyncio.to_thread(self._store.read, ask)
            except SecretsLockedError:
                raise LoginLockedError from None
            except SecretsError as error:
                LOG.warning("login not read: %s", error)
                raise NotReleasedError from None
            if not data:
                await self._forget()
                self._send("loggedOut")
                return
            self._login_data = self._stored = data
        try:
            saved = json.loads(self._login_data)
            provider_id, settings = saved["provider"], saved["settings"]
            self._providers[provider_id]
        except (ValueError, KeyError, TypeError):
            await self._forget()
            raise NotReleasedError from None
        self._keep = True       # new tokens count from the first request on
        await self._connect(provider_id, settings)

    # ---- operations ------------------------------------------------------
    async def _close(self) -> None:
        """End the connection and forget the password."""
        self._stop_following()
        self._unclear = None
        provider, self._provider = self._provider, None
        self._robots, self._robot, self._status = {}, None, None
        if provider:
            await provider.close()

    async def _login(self, provider_id: str, settings: dict[str, str], keep: bool) -> None:
        """Log in with the login form.

        Args:
            provider_id: Key of the providers.
            settings: Values of the login form.
            keep: Store the login after it has worked.
        """
        self._keep = False
        self._login_data = None
        try:
            await self._connect(provider_id, settings)
        except BaseException:
            # e.g. an account without robots; "restore" must not continue with it
            self._login_data = None
            raise
        if not self._providers[provider_id].has_login:
            return              # trying the demo keeps a saved login
        if keep:
            self._keep = True
            self._save_soon()
        elif self.config["saved_login"]:
            data = self._login_data
            await self._forget()
            self._login_data = data

    async def _connect(self, provider_id: str, settings: dict[str, Any]) -> None:
        """List the robots and select the one shown last or the first one.

        Args:
            provider_id: Key of the providers.
            settings: Login form or saved login.
        """
        await self._close()
        provider = self._providers[provider_id](
            settings, lambda saved: self._login_changed(provider_id, saved))
        try:
            robots = await provider.robots()
            if not robots:
                raise NoRobotError
        except BaseException:
            await provider.close()
            raise
        self._provider = provider
        self._robots = {r.id: r for r in robots}
        self._send("loggedIn", [r.to_dict() for r in robots])
        self._choose(self._robots.get(self.config["robot"], robots[0]))

    def _choose(self, robot: Robot) -> None:
        """Make a robot the current one and forget the status of the old one.

        Args:
            robot: Robot of the account.
        """
        self._robot, self._status = robot, None
        self._consumables, self._consumables_due = {}, 0.0
        self._unclear = None
        self._send("robot", robot.to_dict())

    async def _select(self, robot_id: str) -> None:
        """Select a robot and read its status.

        Args:
            robot_id: Id from the list of ``loggedIn``.
        """
        self._choose(self._robots[robot_id])
        self._set_config("robot", robot_id)
        await self._read_status()
        await self._read_consumables()

    async def _read_status(self) -> None:
        """Read and send the status; does nothing without a login."""
        if self._provider is None:
            return
        self._status = replace(await self._provider.status(self._robot),
                               consumables=self._consumables)
        self._status_time = time.monotonic()
        requestlog.state(self._status.state, self._status.station,
                         self._status.error, self._status.error_code)
        self._send("status", self._status.to_dict())

    async def _refresh(self) -> None:
        """Read the status; while it is read after a command anyway, failures are not shown."""
        try:
            await self._read_status()
        except LoginError:
            raise
        except RobotError as error:
            if not self._following:
                raise
            requestlog.failure("refresh", f"{error.code}, not shown")
            return
        if not self._following:     # else the user may be about to send the next command
            await self._read_consumables()

    async def _read_consumables(self) -> None:
        """Add the consumables to the status if it is time; failures are only logged.

        They need a request of their own, so the status is shown before.
        """
        if self._provider is None or time.monotonic() < self._consumables_due:
            return
        self._consumables_due = time.monotonic() + self.consumables_retry
        try:
            parts = await self._provider.consumables(self._robot)
        except LoginError:
            raise
        except RobotError as error:
            requestlog.failure("consumables", f"{error.code}, not shown")
            return
        self._consumables_due = time.monotonic() + self.consumables_interval
        if parts:
            self._consumables = parts
            self._status = replace(self._status, consumables=parts)
            self._send("status", self._status.to_dict())

    async def _read_station(self) -> None:
        """Read and send what the station can do; failures are only logged."""
        if self._provider is None:
            return
        try:
            tasks = await self._provider.station_tasks(self._robot)
        except LoginError:
            raise
        except RobotError as error:
            requestlog.failure("station", f"{error.code}, not shown")
            return
        self._send("station", list(tasks))

    async def _read_aside(
        self,
        operation: str,
        event: str,
        read: Callable[[RobotProvider, Robot], Coroutine[Any, Any, tuple[Any, ...]]],
    ) -> None:
        """Read something slow and send it without blocking the other operations.

        Args:
            operation: Name for the error event.
            event: Name of the event with the result.
            read: Reads it from a provider for a robot, returns the payload of the event.
        """
        provider, robot = self._provider, self._robot
        if provider is None:
            return
        try:
            result = await read(provider, robot)
        except Exception as error:  # noqa: BLE001 - never lose an error
            if self._provider is not provider or self._robot is not robot:
                return      # logged out or another robot: nobody waits for it
            code = error.code if isinstance(error, RobotError) else "internal"
            # without the text, it could contain parts of the map
            LOG.warning("%s failed: %s", operation, type(error).__name__)
            requestlog.failure(operation, code)
            if isinstance(error, LoginError):
                async with self._lock:
                    if self._provider is not provider:
                        return
                    await self._expire()
            self._send("error", code, operation)
            return
        if self._provider is provider and self._robot is robot:
            self._send(event, *result)

    def _stop_following(self) -> None:
        """Do not read the status because of the last command any more."""
        self._following = False
        if self._follow_up:
            self._follow_up.cancel()
            self._follow_up = None

    def _follow(self, delays: tuple[float, ...]) -> None:
        """Read the status later, because a command has changed it.

        Args:
            delays: Seconds until then and until each new try after a failure.
        """
        self._stop_following()
        self._following = True
        # an operation of its own, so that the next command need not wait for it
        self._follow_up = self._loop.call_later(
            delays[0], lambda: self._submit("refresh", self._read_after_command(delays[1:])))

    async def _read_after_command(self, delays: tuple[float, ...]) -> None:
        """Read the status after a command, trying again after failures.

        Args:
            delays: Remaining delays, see :meth:`_follow`; empty = the last try.
        """
        try:
            if self._consumables_due == 0 and self._status:     # a counter was reset
                await self._read_consumables()
            await self._read_status()
        except LoginError:
            raise
        except RobotError as error:
            if delays:
                requestlog.failure("refresh", f"{error.code}, again in {delays[0]:.0f} s")
                self._follow(delays)
                return
            self._stop_following()
            self._unclear = None
            raise
        self._stop_following()
        self._resolve_unclear()

    def _resolve_unclear(self) -> None:
        """Tell whether a command without an answer was carried out, from a new status."""
        if self._unclear is None or self._status_time < self._unclear[2]:
            return
        (name, done, _), self._unclear = self._unclear, None
        if done(self._status):
            self._send("commandDone", name)
        else:
            requestlog.failure(name, NotArrivedError.code)
            self._send("error", NotArrivedError.code, name)

    async def _run(self, command: Command) -> None:
        """Check a command against the status and send it once.

        Args:
            command: What to do.

        Raises:
            NotAllowedError: It does not fit the current state; nothing was sent.
        """
        await self._send_once(command.value, lambda status: command in status.actions,
                              lambda: self._provider.run(self._robot, command))

    async def _clean_rooms(self, rooms: list[int]) -> None:
        """Check the state and start the cleaning of single rooms once.

        Args:
            rooms: Ids from RobotMap.rooms.

        Raises:
            NotAllowedError: It does not fit the state or the map; nothing was sent.
        """
        if not rooms:
            raise NotAllowedError
        await self._send_once("rooms", lambda status: status.can_clean_rooms,
                              lambda: self._provider.clean_rooms(self._robot, rooms))

    async def _change(self, setting: str, value: str) -> None:
        """Check a new value for a setting against the status and send it once.

        The robot confirms settings, so the new value is reported without reading it.

        Args:
            setting: Key of RobotStatus.choices.
            value: New value.

        Raises:
            NotAllowedError: It cannot be changed now; nothing was sent.
        """
        await self._send_once(setting, lambda status: value in status.choices.get(setting, ()),
                              lambda: self._provider.change(self._robot, setting, value),
                              {"mode": {"cleaning_mode": value}, "suction": {"suction": value},
                               "humidity": {"humidity": value, "wetness": None},
                               "washing": {"washing": value}}.get(setting))

    async def _run_task(self, task: str) -> None:
        """Let the station do something: check it, send it once and wait for its beginning.

        Args:
            task: Name from core.models.STATION_TASKS.

        Raises:
            NotAllowedError: It is not possible now; nothing was sent.
            NotStartedError: The robot does not report that it has begun.
        """
        if self._provider is None:
            return
        tasks = await self._provider.station_tasks(self._robot)
        if task not in tasks:
            self._send("station", list(tasks))
            raise NotAllowedError
        self._status_time = float("-inf")
        self._unclear = None
        try:
            try:
                await self._provider.start_station_task(self._robot, task)
            except NotConfirmedError:
                pass        # what the robot reports now tells whether it got it
            try:
                started = await self._provider.wait_for_station_task(self._robot, task)
            except LoginError:
                raise
            except RobotError:
                started = False
            if not started:
                raise NotStartedError
            self._send("commandDone", f"station_{task}")
        finally:
            self._follow(self.follow_up_delays)

    async def _reset(self, part: str) -> None:
        """Set the counter of a part back to 100 %, sent once.

        Args:
            part: Key of RobotStatus.consumables.

        Raises:
            NotAllowedError: The robot works or has no such counter; nothing was sent.
        """
        if self._provider is None:
            return
        if part not in self._consumables:
            raise NotAllowedError
        if (self._status is None or not self._status.can_reset
                or time.monotonic() - self._status_time > self.status_max_age):
            await self._read_status()
        if not self._status.can_reset:
            raise NotAllowedError
        old = self._consumables[part]["percent"] or 0
        self._unclear = None
        try:
            await self._provider.reset_consumable(self._robot, part)
            self._send("commandDone", f"reset_{part}")
        except NotConfirmedError:
            self._unclear = (
                f"reset_{part}",
                lambda new: (new.consumables.get(part, {}).get("percent") or 0) > old,
                time.monotonic() + self.follow_up_delays[0])
            raise
        finally:
            self._consumables_due = 0.0     # read the counters with the next status
            self._follow(self.follow_up_delays)

    async def _send_once(
        self,
        name: str,
        allowed: Callable[[RobotStatus], bool],
        send: Callable[[], Coroutine[Any, Any, None]],
        after: dict[str, str | None] | None = None,
    ) -> None:
        """Send something to the robot if the status allows it, then read the status.

        Args:
            name: Payload of ``commandDone``.
            allowed: Tells whether it fits a status.
            send: Sends it.
            after: Fields of RobotStatus that change and their new values; the rest of
                the status stays valid. None = the whole status is outdated.

        Raises:
            NotAllowedError: It does not fit the current state; nothing was sent.
        """
        if self._provider is None:
            return
        if (self._status is None or not allowed(self._status)
                or time.monotonic() - self._status_time > self.status_max_age):
            await self._read_status()
        if not allowed(self._status):
            raise NotAllowedError
        before = self._status
        read_at, self._status_time = self._status_time, float("-inf")   # outdated from now on
        self._unclear = None
        try:
            await send()
            if after:
                self._status = replace(self._status, **after)
                self._status_time = read_at
                self._send("status", self._status.to_dict())
            self._send("commandDone", name)
        except NotConfirmedError:
            # these change nothing in the status or only after a while
            if name not in (Command.LOCATE.value, Command.CLEAN_STATION.value):
                self._unclear = (
                    name,
                    (lambda new: all(getattr(new, k) == v for k, v in after.items())) if after
                    else (lambda new: new.error_code != before.error_code)
                    if name == Command.CLEAR_WARNING.value
                    else (lambda new: new.state != before.state),
                    time.monotonic() + self.follow_up_delays[0])
            raise
        finally:
            # also after an error: the robot may have got the command
            self._follow(self.follow_up_delays)

    async def _logout(self) -> None:
        """Forget the login, also the stored one, and tell QML."""
        saves = self._provider is None or self._provider.has_login
        await self._close()
        self._send("loggedOut")
        if saves:
            await self._forget()

    # ---- called by QML ---------------------------------------------------
    def login(
        self, provider_id: str, settings: dict[str, str], keep: bool = False
    ) -> Future[None]:
        """Log in; answers with ``loggedIn`` and ``robot`` or ``error``.

        Args:
            provider_id: "dreame" or "demo".
            settings: Values of the login form, see the provider.
            keep: Stay logged in after the app is closed.
        """
        return self._submit("login", self._login(provider_id, settings, keep))

    def restore(self, ask: bool) -> Future[None]:
        """Continue with the saved login; answers like :meth:`login`.

        Args:
            ask: The system may ask for the device lock. Without it, the error
                "locked" tells that this is necessary.
        """
        return self._submit("restore", self._restore(ask))

    def select_robot(self, robot_id: str) -> Future[None]:
        """Select a robot; answers with ``robot`` and ``status``.

        Args:
            robot_id: Id from the list of ``loggedIn``.
        """
        return self._submit("select", self._select(robot_id))

    def refresh(self) -> Future[None]:
        """Read the status; answers with ``status`` or ``error``."""
        return self._submit("refresh", self._refresh())

    def read_map(self, wall: str) -> Future[None]:
        """Read the map; answers with ``map`` or ``error``, without ``busy``.

        No answer comes if the user logs out or selects another robot meanwhile.

        Args:
            wall: Color of the walls as "#rrggbb" or "#aarrggbb".
        """
        color = _color(wall)

        async def read(provider: RobotProvider, robot: Robot) -> tuple[Any, ...]:
            """Read the current map.

            Args:
                provider: Where to read it.
                robot: The robot.
            """
            return ((await provider.map(robot, color)).to_dict(),)

        return asyncio.run_coroutine_threadsafe(
            self._read_aside("map", "map", read), self._loop)

    def read_history(self) -> Future[None]:
        """Read the last cleanings; answers with ``history``, otherwise like :meth:`read_map`."""

        async def read(provider: RobotProvider, robot: Robot) -> tuple[Any, ...]:
            """Read the list.

            Args:
                provider: Where to read it.
                robot: The robot.
            """
            return ([c.to_dict() for c in await provider.history(robot)],)

        return asyncio.run_coroutine_threadsafe(
            self._read_aside("history", "history", read), self._loop)

    def read_cleaning_map(self, cleaning_id: str, wall: str) -> Future[None]:
        """Read the map of a cleaning; answers with ``cleaningMap``, else like :meth:`read_map`.

        Args:
            cleaning_id: Id from the list of ``history``.
            wall: Color of the walls.
        """
        color = _color(wall)

        async def read(provider: RobotProvider, robot: Robot) -> tuple[Any, ...]:
            """Read the old map.

            Args:
                provider: Where to read it.
                robot: The robot.
            """
            return cleaning_id, (await provider.cleaning_map(robot, cleaning_id, color)).to_dict()

        return asyncio.run_coroutine_threadsafe(
            self._read_aside(f"cleaning_map:{cleaning_id}", "cleaningMap", read), self._loop)

    def run_command(self, name: str) -> Future[None]:
        """Send a command; answers with ``commandDone`` or ``error``, later ``status``.

        Args:
            name: Value of core.models.Command.
        """
        command = Command(name)
        return self._submit(command.value, self._run(command))

    def clean_rooms(self, rooms: list[float]) -> Future[None]:
        """Clean single rooms; answers like :meth:`run_command`, its name is "rooms".

        Args:
            rooms: Ids from RobotMap.rooms; QML may send them as fractions.
        """
        return self._submit("rooms", self._clean_rooms([int(room) for room in rooms]))

    def change_setting(self, setting: str, value: str) -> Future[None]:
        """Change a setting of the robot; answers like :meth:`run_command`.

        Args:
            setting: Key of RobotStatus.choices.
            value: One of its values.
        """
        return self._submit(setting, self._change(setting, value))

    def read_station(self) -> Future[None]:
        """Read what the station can do; answers with ``station``, after a failure not at all."""
        return self._submit("station", self._read_station())

    def run_station_task(self, task: str) -> Future[None]:
        """Let the station do something; answers with ``commandDone`` or ``error``, later
        ``status``. This may take more than 20 s.

        Args:
            task: Name from core.models.STATION_TASKS.
        """
        return self._submit(f"station_{task}", self._run_task(task))

    def reset_part(self, part: str) -> Future[None]:
        """Set the counter of a part back; answers like :meth:`run_command`.

        Args:
            part: Key of RobotStatus.consumables.
        """
        return self._submit(f"reset_{part}", self._reset(part))

    def logout(self) -> Future[None]:
        """Forget the login; answers with ``loggedOut``."""
        return self._submit("logout", self._logout())

    def shutdown(self) -> None:
        """Finish storing the login and stop the background loop."""

        async def wait() -> None:
            """Wait for the tasks that store the login, but not for the user."""
            if self._saving:
                await asyncio.wait(self._saving, timeout=3)

        try:
            asyncio.run_coroutine_threadsafe(wait(), self._loop).result(4)
        except TimeoutError:
            LOG.warning("login possibly not stored")
        self._loop.call_soon_threadsafe(self._loop.stop)
        self._thread.join(timeout=2)


_backend: Backend | None = None


def startup() -> dict[str, dict[str, Any]]:
    """Create the backend.

    Returns:
        "versions" of "app", "library" and "python", "settings" see config.DEFAULTS.
    """
    global _backend
    if _backend is None:
        _backend = Backend()
        _configure_log()
    return {
        "versions": {"app": __version__, "library": LIBRARY_VERSION,
                     "python": platform.python_version()},
        "settings": _backend.config.to_dict(),
    }


def set_setting(name: str, value: Any) -> None:
    """Change and store a setting.

    Args:
        name: Key of config.DEFAULTS.
        value: New value of the same type as the default.
    """
    _backend.config.set(name, value)
    if name == "request_log":
        _configure_log()


def _configure_log() -> None:
    """Switch the request log as in the settings; the app also works without it."""
    try:
        requestlog.configure(_backend.config["request_log"])
    except OSError as error:
        LOG.warning("request log not written: %s", type(error).__name__)


def request_log() -> dict[str, Any]:
    """Call :func:`requestlog.content`."""
    return requestlog.content()


def clear_request_log() -> dict[str, Any]:
    """Delete the request log; returns the new :func:`requestlog.content`."""
    requestlog.clear()
    return requestlog.content()


def all_licenses() -> list[dict[str, str]]:
    """Call :func:`licenses.all_licenses`."""
    return licenses.all_licenses()


def restore(ask: bool) -> None:
    """Call :meth:`Backend.restore`.

    Args:
        ask: The system may ask for the device lock.
    """
    _backend.restore(ask)


def login(provider_id: str, settings: dict[str, str], keep: bool) -> None:
    """Call :meth:`Backend.login`.

    Args:
        provider_id: "dreame" or "demo".
        settings: Values of the login form.
        keep: Stay logged in after the app is closed.
    """
    _backend.login(provider_id, settings, keep)


def select_robot(robot_id: str) -> None:
    """Call :meth:`Backend.select_robot`.

    Args:
        robot_id: Id of the robot.
    """
    _backend.select_robot(robot_id)


def refresh() -> None:
    """Call :meth:`Backend.refresh`."""
    _backend.refresh()


def read_map(wall: str) -> None:
    """Call :meth:`Backend.read_map`.

    Args:
        wall: Color of the walls.
    """
    _backend.read_map(wall)


def read_history() -> None:
    """Call :meth:`Backend.read_history`."""
    _backend.read_history()


def read_cleaning_map(cleaning_id: str, wall: str) -> None:
    """Call :meth:`Backend.read_cleaning_map`.

    Args:
        cleaning_id: Id from the list of ``history``.
        wall: Color of the walls.
    """
    _backend.read_cleaning_map(cleaning_id, wall)


def run_command(name: str) -> None:
    """Call :meth:`Backend.run_command`.

    Args:
        name: Value of core.models.Command.
    """
    _backend.run_command(name)


def clean_rooms(rooms: list[float]) -> None:
    """Call :meth:`Backend.clean_rooms`.

    Args:
        rooms: Ids from core.models.RobotMap.rooms.
    """
    _backend.clean_rooms(rooms)


def change_setting(setting: str, value: str) -> None:
    """Call :meth:`Backend.change_setting`.

    Args:
        setting: Key of core.models.RobotStatus.choices.
        value: One of its values.
    """
    _backend.change_setting(setting, value)


def read_station() -> None:
    """Call :meth:`Backend.read_station`."""
    _backend.read_station()


def run_station_task(task: str) -> None:
    """Call :meth:`Backend.run_station_task`.

    Args:
        task: Name from core.models.STATION_TASKS.
    """
    _backend.run_station_task(task)


def reset_part(part: str) -> None:
    """Call :meth:`Backend.reset_part`.

    Args:
        part: Key of core.models.RobotStatus.consumables.
    """
    _backend.reset_part(part)


def logout() -> None:
    """Call :meth:`Backend.logout`."""
    _backend.logout()


def shutdown() -> None:
    """Call :meth:`Backend.shutdown` if the backend was started."""
    if _backend:
        _backend.shutdown()
