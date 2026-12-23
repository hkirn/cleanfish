"""Tests of the backend with a simulated cloud; no network, no account."""

import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "python"), str(ROOT / "third_party/python-dreame-client/src"),
                str(ROOT / "python/vendor")]

import dreame_client  # noqa: E402
from cleanfish import backend  # noqa: E402
from dreame_client.models import parse_status  # noqa: E402

DEVICE = dreame_client.Device("7", "Robbi", "dreame.vacuum.r2469x", "4.3.9", True, "")
VALUES = {(2, 1): 13, (2, 2): 0, (3, 1): 100, (3, 2): 1, (4, 23): 3840, (9, 2): 83, (9, 1): 250}


class FakeCloud:
    """Replacement for DreameCloud."""

    created = []

    def __init__(self, username, password, *, region):
        """Remember the login data."""
        self.login_data = (username, password, region)
        self.closed = False
        self.vacuums = [DEVICE]
        self.error = None
        if password == "wrong":
            self.error = dreame_client.AuthError("secret server text")
        if password == "empty":
            self.vacuums = []
        self.created.append(self)

    async def list_vacuums(self):
        """Return the robots or fail."""
        if self.error:
            raise self.error
        return self.vacuums

    async def get_status(self, device):
        """Return a fixed status or fail."""
        if self.error:
            raise self.error
        return parse_status(device.model, VALUES)

    async def close(self):
        """Remember the call."""
        self.closed = True


class BackendTest(unittest.TestCase):
    """Events of the backend."""

    def setUp(self):
        """Start a backend that collects its events."""
        FakeCloud.created.clear()
        self.events = []
        self.backend = backend.Backend(lambda *e: self.events.append(e), FakeCloud)
        self.addCleanup(self.backend.shutdown)

    def run_operation(self, name, *args):
        """Run an operation and return its events without busy.

        Args:
            name: Method of the backend.
            args: Its arguments.
        """
        self.events.clear()
        getattr(self.backend, name)(*args).result(5)
        self.assertEqual(self.events[0], ("busy", True))
        self.assertEqual(self.events[-1], ("busy", False))
        return self.events[1:-1]

    def test_login_and_status(self):
        """Login reports the vacuum, refresh its status without raw values."""
        [(event, vacuum)] = self.run_operation("login", " user ", "pw", "eu")
        self.assertEqual((event, vacuum["name"]), ("loggedIn", "Robbi"))
        self.assertNotIn("id", vacuum)
        self.assertEqual(FakeCloud.created[0].login_data, ("user", "pw", "eu"))
        [(event, status)] = self.run_operation("refresh")
        self.assertEqual((event, status["battery"]), ("status", 100))
        self.assertEqual(status["cleaning_mode"], "sweeping_and_mopping")
        self.assertEqual(status["consumables"]["main_brush"], {"percent": 83, "hours": 250})
        self.assertNotIn("raw", status)

    def test_login_failures(self):
        """A failed login leaves nothing behind and logs no server text."""
        for password, code in (("wrong", "auth"), ("empty", "no_vacuum")):
            with self.assertLogs("cleanfish.backend", "WARNING") as logs:
                events = self.run_operation("login", "user", password, "eu")
            self.assertEqual(events, [("error", code, "login")])
            self.assertNotIn("secret", "".join(logs.output))
            self.assertTrue(FakeCloud.created[-1].closed)
            self.assertEqual(self.run_operation("refresh"), [])

    def test_refresh_errors(self):
        """Every library error has its code and does not end the login."""
        self.run_operation("login", "user", "pw", "eu")
        for error, code in (
            (dreame_client.NoConnectionError(), "no_connection"),
            (dreame_client.RateLimitedError(), "rate_limited"),
            (dreame_client.DeviceUnavailableError(), "unavailable"),
            (dreame_client.ServerError(), "server"),
            (ValueError(), "internal"),
        ):
            FakeCloud.created[0].error = error
            with self.assertLogs("cleanfish.backend", "WARNING"):
                self.assertEqual(self.run_operation("refresh"), [("error", code, "refresh")])
        FakeCloud.created[0].error = None
        self.assertEqual(self.run_operation("refresh")[0][0], "status")

    def test_logout(self):
        """Logout closes the client; a new login replaces an old one."""
        self.run_operation("login", "user", "pw", "eu")
        self.run_operation("login", "user", "pw", "us")
        self.assertTrue(FakeCloud.created[0].closed)
        self.assertEqual(self.run_operation("logout"), [("loggedOut",)])
        self.assertTrue(FakeCloud.created[1].closed)
        self.assertEqual(self.run_operation("refresh"), [])


if __name__ == "__main__":
    unittest.main()
