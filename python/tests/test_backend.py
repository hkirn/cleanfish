"""Tests of the backend with a provider made for them; no network, no account."""

import time
import unittest

import common  # noqa: F401 - sets the import paths
from cleanfish import backend
from cleanfish.core import errors
from cleanfish.core.models import Command, Robot, RobotStatus
from cleanfish.core.provider import RobotProvider

ALL = frozenset(Command)


class FakeProvider(RobotProvider):
    """Provider whose answers the tests choose."""

    id = "fake"
    last = None

    def __init__(self, settings):
        """Remember the settings."""
        FakeProvider.last = self
        self.settings = settings
        self.error = None           # raised by every request
        self.run_error = None       # raised by commands
        self.actions = ALL
        self.sent = []
        self.reads = 0
        self.closed = False
        self.list = [Robot("a", "A", "m"), Robot("b", "B", "m")]
        if settings.get("password") == "wrong":
            self.error = errors.LoginError("secret server text")
        if settings.get("password") == "empty":
            self.list = []

    async def robots(self):
        """Return the robots or fail."""
        if self.error:
            raise self.error
        return self.list

    async def status(self, robot):
        """Return a status that contains the robot id."""
        self.reads += 1
        if self.error:
            raise self.error
        return RobotStatus(state=robot.id, actions=self.actions)

    async def run(self, robot, command):
        """Remember the command, then fail if wanted."""
        self.sent.append((robot.id, command))
        if self.run_error:
            raise self.run_error

    async def close(self):
        """Remember the call."""
        self.closed = True


class BackendTest(unittest.TestCase):
    """Events and rules of the backend."""

    def setUp(self):
        """Start a backend that collects its events."""
        self.events = []
        self.backend = backend.Backend(lambda *e: self.events.append(e), {"fake": FakeProvider})
        self.backend.follow_up_delay = 60       # not during a test
        self.addCleanup(self.backend.shutdown)

    def do(self, name, *args):
        """Run an operation and return its events without busy.

        Args:
            name: Method of the backend.
            args: Its arguments.
        """
        self.events.clear()
        getattr(self.backend, name)(*args).result(5)
        self.assertEqual((self.events[0], self.events[-1]), (("busy", True), ("busy", False)))
        return self.events[1:-1]

    def login(self):
        """Log in and return the provider."""
        self.do("login", "fake", {})
        return FakeProvider.last

    def test_login_select_status(self):
        """Login selects the first robot; another one can be selected."""
        events = self.do("login", "fake", {"password": "pw"})
        self.assertEqual([e[0] for e in events], ["loggedIn", "robot"])
        self.assertEqual([r["name"] for r in events[0][1]], ["A", "B"])
        self.assertEqual(events[1][1]["id"], "a")
        [(event, status)] = self.do("refresh")
        self.assertEqual((event, status["state"]), ("status", "a"))
        self.assertEqual(status["actions"], ["start", "pause", "stop", "dock", "locate"])
        events = self.do("select_robot", "b")
        self.assertEqual((events[0][1]["id"], events[1][1]["state"]), ("b", "b"))

    def test_login_failures(self):
        """A failed login leaves nothing behind and logs no server text."""
        for password, code in (("wrong", "auth"), ("empty", "no_robot")):
            with self.assertLogs("cleanfish.backend", "WARNING") as logs:
                events = self.do("login", "fake", {"password": password})
            self.assertEqual(events, [("error", code, "login")])
            self.assertNotIn("secret", "".join(logs.output))
            self.assertTrue(FakeProvider.last.closed)
            self.assertEqual(self.do("refresh"), [])
            self.assertEqual(self.do("run_command", "start"), [])

    def test_refresh_errors(self):
        """Errors are reported with their code and do not end the login."""
        provider = self.login()
        for error, code in ((errors.UnavailableError(), "unavailable"), (ValueError(), "internal")):
            provider.error = error
            with self.assertLogs("cleanfish.backend", "WARNING"):
                self.assertEqual(self.do("refresh"), [("error", code, "refresh")])
        provider.error = None
        self.assertEqual(self.do("refresh")[0][0], "status")

    def test_command(self):
        """A command uses a fresh status, is sent once and outdates the status."""
        provider = self.login()
        self.do("refresh")
        self.assertEqual(self.do("run_command", "start"), [("commandDone", "start")])
        self.assertEqual((provider.sent, provider.reads), ([("a", Command.START)], 1))
        self.assertEqual([e[0] for e in self.do("run_command", "pause")], ["status", "commandDone"])
        self.assertEqual(provider.reads, 2)

    def test_command_not_allowed(self):
        """A command that does not fit is checked again and not sent."""
        provider = self.login()
        provider.actions = frozenset({Command.LOCATE})
        self.do("refresh")
        with self.assertLogs("cleanfish.backend", "WARNING"):
            events = self.do("run_command", "stop")
        self.assertEqual(events[-1], ("error", "not_allowed", "stop"))
        self.assertEqual((provider.sent, provider.reads), ([], 2))
        provider.actions = ALL      # the state has changed in the meantime
        self.assertEqual(self.do("run_command", "stop")[-1], ("commandDone", "stop"))

    def test_command_needs_status(self):
        """Without a readable status nothing is sent."""
        provider = self.login()
        provider.error = errors.NoConnectionError()
        with self.assertLogs("cleanfish.backend", "WARNING"):
            self.assertEqual(self.do("run_command", "dock"), [("error", "no_connection", "dock")])
        self.assertEqual(provider.sent, [])

    def test_unclear_command(self):
        """An unclear command is not repeated, but the status is read afterwards."""
        provider = self.login()
        provider.run_error = errors.NotConfirmedError()
        self.backend.follow_up_delay = 0.05
        with self.assertLogs("cleanfish.backend", "WARNING"):
            events = self.do("run_command", "start")
        self.assertEqual(events[-1], ("error", "not_confirmed", "start"))
        end = time.monotonic() + 3
        while provider.reads < 2 and time.monotonic() < end:
            time.sleep(0.01)
        self.assertEqual((provider.reads, len(provider.sent)), (2, 1))

    def test_logout(self):
        """Logout closes the provider; a new login replaces an old one."""
        first, second = self.login(), self.login()
        self.assertTrue(first.closed)
        self.assertEqual(self.do("logout"), [("loggedOut",)])
        self.assertTrue(second.closed)
        self.assertEqual(self.do("refresh"), [])


if __name__ == "__main__":
    unittest.main()
