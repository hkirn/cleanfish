"""Bridge between QML (PyOtherSide) and dreame_client, feasibility version.

QML calls the plain functions at the bottom. They return immediately; the work
runs on an asyncio loop in a background thread and answers with events:

=============  =============================================================
event          payload
=============  =============================================================
``busy``       (bool running)
``loggedIn``   (dict vacuum: name, model, firmware, online)
``status``     (dict VacuumStatus without raw values)
``loggedOut``  ()
``error``      (str code, str operation "login", "refresh" or "logout")
=============  =============================================================

Nothing is stored: password and tokens only exist in memory. The app only
reads, it does not send commands to the robot.
"""

from __future__ import annotations

import asyncio
import logging
import platform
import threading
from typing import TYPE_CHECKING, Any

import dreame_client
from dreame_client import DreameCloud

from cleanfish import __version__

if TYPE_CHECKING:
    from collections.abc import Callable, Coroutine
    from concurrent.futures import Future

    from dreame_client import Device

LOG = logging.getLogger(__name__)

#: Error of the library -> code that QML translates; the first match counts
ERROR_CODES = (
    (dreame_client.AuthError, "auth"),
    (dreame_client.NoConnectionError, "no_connection"),
    (dreame_client.RateLimitedError, "rate_limited"),
    (dreame_client.DeviceUnavailableError, "unavailable"),
    (dreame_client.DreameError, "server"),
)


class NoVacuumError(Exception):
    """The account contains no robot vacuum."""


def _send_to_qml(event: str, *args: Any) -> None:
    """Send an event to QML.

    Args:
        event: Name, see the table at the top.
        args: Payload.
    """
    import pyotherside  # only available inside the app

    pyotherside.send(event, *args)


def error_code(error: Exception) -> str:
    """Find the code for an exception.

    Args:
        error: Exception of an operation.

    Returns:
        Code for QML, "internal" for unexpected exceptions.
    """
    if isinstance(error, NoVacuumError):
        return "no_vacuum"
    return next((code for cls, code in ERROR_CODES if isinstance(error, cls)), "internal")


class Backend:
    """State and operations behind the user interface."""

    def __init__(
        self, send: Callable[..., None] = _send_to_qml, client: Callable[..., Any] = DreameCloud
    ) -> None:
        """Start the background loop.

        Args:
            send: Called as ``send(event, *payload)`` from the background thread.
            client: Creates the cloud client, replaced in tests.
        """
        self._send = send
        self._client = client
        self._cloud: DreameCloud | None = None
        self._device: Device | None = None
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
                    code = error_code(error)
                    # no message or traceback of known errors: they may quote the server
                    LOG.warning("%s failed: %s", operation, type(error).__name__,
                                exc_info=code == "internal")
                    self._send("error", code, operation)
                finally:
                    self._send("busy", False)

        return asyncio.run_coroutine_threadsafe(run(), self._loop)

    async def _close(self) -> None:
        """Forget the login including password and tokens."""
        cloud, self._cloud, self._device = self._cloud, None, None
        if cloud:
            await cloud.close()

    async def _login(self, username: str, password: str, region: str) -> None:
        """Log in and take the first vacuum of the account.

        Args:
            username: E-mail address or phone number.
            password: Password of the account.
            region: Server region.
        """
        await self._close()
        cloud = self._client(username, password, region=region)
        try:
            vacuums = await cloud.list_vacuums()
            if not vacuums:
                raise NoVacuumError
        except BaseException:
            await cloud.close()
            raise
        self._cloud, self._device = cloud, vacuums[0]
        self._send("loggedIn", {
            "name": self._device.name, "model": self._device.model,
            "firmware": self._device.firmware or "", "online": self._device.online})

    async def _refresh(self) -> None:
        """Read the status; does nothing without a login."""
        if self._cloud is None:
            return
        status = (await self._cloud.get_status(self._device)).to_dict()
        del status["raw"]
        self._send("status", status)

    async def _logout(self) -> None:
        """Forget the login and tell QML."""
        await self._close()
        self._send("loggedOut")

    # ---- called by QML ---------------------------------------------------
    def login(self, username: str, password: str, region: str) -> Future[None]:
        """Log in; answers with ``loggedIn`` or ``error``.

        Args:
            username: E-mail address or phone number.
            password: Password of the account.
            region: Server region, e.g. "eu".
        """
        return self._submit("login", self._login(username.strip(), password, region))

    def refresh(self) -> Future[None]:
        """Read the status; answers with ``status`` or ``error``."""
        return self._submit("refresh", self._refresh())

    def logout(self) -> Future[None]:
        """Forget the login; answers with ``loggedOut``."""
        return self._submit("logout", self._logout())

    def shutdown(self) -> None:
        """Stop the background loop when the app is closed."""
        self._loop.call_soon_threadsafe(self._loop.stop)
        self._thread.join(timeout=2)


def versions() -> dict[str, str]:
    """Return the versions of app, library and Python."""
    return {"app": __version__, "library": dreame_client.__version__,
            "python": platform.python_version()}


_backend: Backend | None = None


def startup() -> dict[str, str]:
    """Create the backend.

    Returns:
        See :func:`versions`.
    """
    global _backend
    if _backend is None:
        _backend = Backend()
    return versions()


def login(username: str, password: str, region: str) -> None:
    """Call :meth:`Backend.login`.

    Args:
        username: E-mail address or phone number.
        password: Password of the account.
        region: Server region.
    """
    _backend.login(username, password, region)


def refresh() -> None:
    """Call :meth:`Backend.refresh`."""
    _backend.refresh()


def logout() -> None:
    """Call :meth:`Backend.logout`."""
    _backend.logout()


def shutdown() -> None:
    """Call :meth:`Backend.shutdown` if the backend was started."""
    if _backend:
        _backend.shutdown()
