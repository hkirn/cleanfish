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
``commandDone``  (str command) the robot has confirmed it
``loggedOut``    ()
``error``        (str code, str operation), codes see core.errors, or "internal";
                 operation: "login", "select", "refresh", "logout" or a command
===============  ===========================================================

Nothing is stored: password and tokens only exist in memory.
"""

from __future__ import annotations

import asyncio
import logging
import platform
import threading
import time
from typing import TYPE_CHECKING, Any

from cleanfish import __version__
from cleanfish.core.errors import NoRobotError, NotAllowedError, RobotError
from cleanfish.core.models import Command
from cleanfish.providers import PROVIDERS
from cleanfish.providers.dreame import LIBRARY_VERSION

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


class Backend:
    """State and operations behind the user interface."""

    #: Seconds until the status is read after a command
    follow_up_delay = 3.0
    #: A status older than this (s) is read again before a command is checked
    status_max_age = 20.0

    def __init__(
        self,
        send: Callable[..., None] = _send_to_qml,
        providers: dict[str, type[RobotProvider]] = PROVIDERS,
    ) -> None:
        """Start the background loop.

        Args:
            send: Called as ``send(event, *payload)`` from the background thread.
            providers: Id -> provider class, replaced in tests.
        """
        self._send = send
        self._providers = providers
        self._provider: RobotProvider | None = None
        self._robots: dict[str, Robot] = {}
        self._robot: Robot | None = None
        self._status: RobotStatus | None = None
        self._status_time = 0.0         # time.monotonic() of the last status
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
                    self._send("error", code, operation)
                finally:
                    self._send("busy", False)

        return asyncio.run_coroutine_threadsafe(run(), self._loop)

    async def _close(self) -> None:
        """Forget the login including password and tokens."""
        provider, self._provider = self._provider, None
        self._robots, self._robot, self._status = {}, None, None
        if provider:
            await provider.close()

    async def _login(self, provider_id: str, settings: dict[str, str]) -> None:
        """Log in, list the robots and select the first one.

        Args:
            provider_id: Key of the providers.
            settings: Values of the login form.
        """
        await self._close()
        provider = self._providers[provider_id](settings)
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
        self._choose(robots[0])

    def _choose(self, robot: Robot) -> None:
        """Make a robot the current one and forget the status of the old one.

        Args:
            robot: Robot of the account.
        """
        self._robot, self._status = robot, None
        self._send("robot", robot.to_dict())

    async def _select(self, robot_id: str) -> None:
        """Select a robot and read its status.

        Args:
            robot_id: Id from the list of ``loggedIn``.
        """
        self._choose(self._robots[robot_id])
        await self._read_status()

    async def _read_status(self) -> None:
        """Read and send the status; does nothing without a login."""
        if self._provider is None:
            return
        self._status = await self._provider.status(self._robot)
        self._status_time = time.monotonic()
        self._send("status", self._status.to_dict())

    async def _run(self, command: Command) -> None:
        """Check a command against the status and send it once.

        Args:
            command: What to do.

        Raises:
            NotAllowedError: It does not fit the current state; nothing was sent.
        """
        if self._provider is None:
            return
        if (self._status is None or command not in self._status.actions
                or time.monotonic() - self._status_time > self.status_max_age):
            await self._read_status()
        if command not in self._status.actions:
            raise NotAllowedError
        self._status_time = float("-inf")   # outdated from now on
        try:
            await self._provider.run(self._robot, command)
            self._send("commandDone", command.value)
        finally:
            # also after an error: the robot may have got the command. Runs as an
            # operation of its own, so that the next command need not wait for it.
            self._loop.call_later(self.follow_up_delay, self.refresh)

    async def _logout(self) -> None:
        """Forget the login and tell QML."""
        await self._close()
        self._send("loggedOut")

    # ---- called by QML ---------------------------------------------------
    def login(self, provider_id: str, settings: dict[str, str]) -> Future[None]:
        """Log in; answers with ``loggedIn`` and ``robot`` or ``error``.

        Args:
            provider_id: "dreame" or "demo".
            settings: Values of the login form, see the provider.
        """
        return self._submit("login", self._login(provider_id, settings))

    def select_robot(self, robot_id: str) -> Future[None]:
        """Select a robot; answers with ``robot`` and ``status``.

        Args:
            robot_id: Id from the list of ``loggedIn``.
        """
        return self._submit("select", self._select(robot_id))

    def refresh(self) -> Future[None]:
        """Read the status; answers with ``status`` or ``error``."""
        return self._submit("refresh", self._read_status())

    def run_command(self, name: str) -> Future[None]:
        """Send a command; answers with ``commandDone`` or ``error``, later ``status``.

        Args:
            name: Value of core.models.Command.
        """
        command = Command(name)
        return self._submit(command.value, self._run(command))

    def logout(self) -> Future[None]:
        """Forget the login; answers with ``loggedOut``."""
        return self._submit("logout", self._logout())

    def shutdown(self) -> None:
        """Stop the background loop when the app is closed."""
        self._loop.call_soon_threadsafe(self._loop.stop)
        self._thread.join(timeout=2)


_backend: Backend | None = None


def startup() -> dict[str, str]:
    """Create the backend.

    Returns:
        Versions of "app", "library" and "python".
    """
    global _backend
    if _backend is None:
        _backend = Backend()
    return {"app": __version__, "library": LIBRARY_VERSION, "python": platform.python_version()}


def login(provider_id: str, settings: dict[str, str]) -> None:
    """Call :meth:`Backend.login`.

    Args:
        provider_id: "dreame" or "demo".
        settings: Values of the login form.
    """
    _backend.login(provider_id, settings)


def select_robot(robot_id: str) -> None:
    """Call :meth:`Backend.select_robot`.

    Args:
        robot_id: Id of the robot.
    """
    _backend.select_robot(robot_id)


def refresh() -> None:
    """Call :meth:`Backend.refresh`."""
    _backend.refresh()


def run_command(name: str) -> None:
    """Call :meth:`Backend.run_command`.

    Args:
        name: Value of core.models.Command.
    """
    _backend.run_command(name)


def logout() -> None:
    """Call :meth:`Backend.logout`."""
    _backend.logout()


def shutdown() -> None:
    """Call :meth:`Backend.shutdown` if the backend was started."""
    if _backend:
        _backend.shutdown()
