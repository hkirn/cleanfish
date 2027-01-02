"""Tests of the backend with a provider made for them; no network, no account."""

import asyncio
import json
import os
import pathlib
import tempfile
import threading
import time
import unittest
from unittest import mock

import common  # noqa: F401 - sets the import paths
from cleanfish import backend, requestlog
from cleanfish.core import errors
from cleanfish.core.models import Cleaning, Command, Robot, RobotMap, RobotStatus
from cleanfish.config import Config
from cleanfish.core.provider import RobotProvider
from cleanfish.secretstore import SecretsError, SecretsLockedError

ALL = frozenset(Command)


class FakeProvider(RobotProvider):
    """Provider whose answers the tests choose."""

    id = "fake"
    last = None
    next_error = None           # raised by robots() of the next providers

    def __init__(self, settings, on_login=None):
        """Remember the settings."""
        FakeProvider.last = self
        self.on_login = on_login
        self.settings = settings
        self.error = None           # raised by every request
        self.run_error = None       # raised by commands
        self.actions = ALL
        self.choices = {"mode": ("mopping",)}
        self.sent = []
        self.reads = 0
        self.changed = {"can_reset": True}      # fields of the status
        self.tasks, self.starts = ("empty", "dry"), True    # station; whether a task begins
        self.wait_error = None
        self.parts, self.part_reads, self.part_error = {}, 0, None
        self.closed = False
        self.walls, self.map_waits, self.map_error = [], False, None
        self.list = [Robot("a", "A", "m"), Robot("b", "B", "m")]
        if settings.get("password") == "wrong":
            self.error = errors.LoginError("secret server text")
        if settings.get("password") == "empty":
            self.list = []

    async def robots(self):
        """Return the robots or fail; the login works before that."""
        if self.settings.get("password") != "wrong":
            self.renew("first")
        if FakeProvider.next_error:
            raise FakeProvider.next_error
        if self.error:
            raise self.error
        return self.list

    def renew(self, token):
        """Report new tokens."""
        self.on_login({"username": "me", "region": "eu", "session": token})

    async def status(self, robot):
        """Return a status that contains the robot id."""
        self.reads += 1
        if self.error:
            raise self.error
        return RobotStatus(**{"state": robot.id, "actions": self.actions,
                              "choices": self.choices, **self.changed})

    async def consumables(self, robot):
        """Return the parts or fail."""
        self.part_reads += 1
        if self.part_error:
            raise self.part_error
        return self.parts

    async def station_tasks(self, robot):
        """Return what the station can do or fail."""
        if self.error:
            raise self.error
        return self.tasks

    async def start_station_task(self, robot, task):
        """Remember the task, then fail if wanted."""
        await self.run(robot, task)

    async def wait_for_station_task(self, robot, task):
        """Tell whether it has begun or fail."""
        if self.wait_error:
            raise self.wait_error
        return self.starts

    async def reset_consumable(self, robot, name):
        """Remember the part, then fail if wanted."""
        await self.run(robot, name)

    async def map(self, robot, wall):
        """Return a tiny map, as soon as the test allows it, or fail."""
        self.walls.append(wall)
        while self.map_waits:
            await asyncio.sleep(0.01)
        if self.map_error:
            raise self.map_error
        return RobotMap(2, 1, robot.id.encode(), station=(1.0, 0.5))

    async def history(self, robot):
        """Return one cleaning, with the same waiting and errors as the map."""
        await self.map(robot, None)
        return [Cleaning("7", 1000, 52, 46, "cleaning", "completed", has_map=True)]

    async def cleaning_map(self, robot, cleaning_id, wall):
        """Return a map that contains the id."""
        await self.map(robot, wall)
        return RobotMap(2, 1, cleaning_id.encode())

    async def run(self, robot, command):
        """Remember the command, then fail if wanted."""
        self.sent.append((robot.id, command))
        if self.run_error:
            raise self.run_error

    async def clean_rooms(self, robot, rooms):
        """Remember the rooms, then fail if wanted."""
        await self.run(robot, rooms)

    async def change(self, robot, setting, value):
        """Remember the setting."""
        self.sent.append((robot.id, setting, value))
        if self.run_error:
            raise self.run_error

    async def close(self):
        """Remember the call."""
        self.closed = True


class DemoLike(FakeProvider):
    """Provider without a login to save."""

    has_login = False


class FakeStore:
    """Replacement for Sailfish Secrets."""

    def __init__(self):
        """Start empty and released."""
        self.value, self.locked, self.error = None, False, None
        self.written = []
        self.gate = threading.Event()
        self.gate.set()

    def read(self, ask):
        """Return the value; asking releases it."""
        if self.error:
            raise self.error
        if self.locked and not ask:
            raise SecretsLockedError("locked", 60)
        self.locked = False
        return self.value

    def write(self, value):
        """Replace the value."""
        self.gate.wait(5)
        if self.error:
            raise self.error
        self.value = value
        self.written.append(json.loads(value)["settings"]["session"])

    def delete(self):
        """Delete the value."""
        if self.error:
            raise self.error
        self.value = None


class Base(unittest.TestCase):
    """Runs a backend."""

    def setUp(self):
        """Start a backend that collects its events."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = pathlib.Path(folder.name) / "sub" / "settings.json"
        self.store = FakeStore()
        FakeProvider.next_error = None
        self.start()

    def start(self):
        """Start a backend, also as a restart of the app."""
        self.events = events = []
        self.backend = backend.Backend(
            lambda *e: events.append(e), {"fake": FakeProvider, "demo": DemoLike},
            Config(self.path), self.store)
        self.backend.follow_up_delays = (60,)       # not during a test
        self.addCleanup(self.stop, self.backend)

    def stop(self, old=None):
        """Close the app.

        Args:
            old: Backend to stop, None = the current one.
        """
        old = old or self.backend
        if old._thread.is_alive():
            old.shutdown()

    def do(self, name, *args):
        """Run an operation and return its events without busy.

        Args:
            name: Method of the backend.
            args: Its arguments.
        """
        self.events.clear()
        getattr(self.backend, name)(*args).result(5)
        # storing the login runs independently and may report in between
        events = [e for e in list(self.events)
                  if e not in (("savedLogin", True), ("error", "not_saved", "save"))]
        self.assertEqual((events[0], events[-1]), (("busy", True), ("busy", False)))
        return events[1:-1]

    def login(self, keep=False):
        """Log in and return the provider."""
        self.do("login", "fake", {}, keep)
        return FakeProvider.last

    def wait_for(self, condition):
        """Wait until a background task has done its work.

        Args:
            condition: Function that returns true then.
        """
        end = time.monotonic() + 3
        while not condition():
            self.assertLess(time.monotonic(), end, "timeout")
            time.sleep(0.005)


class BackendTest(Base):
    """Events and rules of the backend."""

    def test_login_select_status(self):
        """Login selects the first robot; another one can be selected."""
        events = self.do("login", "fake", {"password": "pw"})
        self.assertEqual([e[0] for e in events], ["loggedIn", "robot"])
        self.assertEqual([r["name"] for r in events[0][1]], ["A", "B"])
        self.assertEqual(events[1][1]["id"], "a")
        [(event, status)] = self.do("refresh")
        self.assertEqual((event, status["state"]), ("status", "a"))
        self.assertEqual(status["actions"], ["start", "pause", "stop", "dock", "locate", "clean_station",
                                             "clear_warning"])
        events = self.do("select_robot", "b")
        self.assertEqual((events[0][1]["id"], events[1][1]["state"]), ("b", "b"))

    def test_map(self):
        """The map arrives without blocking other operations."""
        provider = self.login()
        provider.map_waits = True
        self.events.clear()
        result = self.backend.read_map("#ff102030")
        self.wait_for(lambda: provider.walls)
        self.assertEqual(self.do("run_command", "pause")[-1], ("commandDone", "pause"))
        self.events.clear()
        provider.map_waits = False
        result.result(5)
        [(event, data)] = self.events
        self.assertEqual((event, data["width"], data["station"], data["robot"]),
                         ("map", 2, {"x": 1.0, "y": 0.5}, None))
        self.assertEqual(data["image"], "data:image/png;base64,YQ==")
        self.assertEqual(provider.walls, [(16, 32, 48)])

    def test_map_of_another_robot(self):
        """A map that arrives too late is dropped, also its error."""
        for error in (None, errors.NoMapError()):
            provider = self.login()
            provider.map_waits, provider.map_error = True, error
            result = self.backend.read_map("#102030")
            self.wait_for(lambda: provider.walls)
            self.do("select_robot", "a" if self.backend._robot.id == "b" else "b")
            self.events.clear()
            provider.map_waits = False
            result.result(5)
            self.assertEqual(self.events, [])

    def test_map_errors(self):
        """Errors have their own operation; a refused session ends the login."""
        provider = self.login()
        for error, code in ((errors.NoMapError(), "no_map"), (ValueError("secret"), "internal"),
                            (errors.LoginError(), "auth")):
            provider.map_error = error
            self.events.clear()
            with self.assertLogs("cleanfish.backend", "WARNING") as logs:
                self.backend.read_map("#102030").result(5)
            self.assertEqual(self.events[-1], ("error", code, "map"))
            self.assertNotIn("secret", "".join(logs.output))
        self.assertTrue(provider.closed)
        self.events.clear()
        self.backend.read_map("#102030").result(5)
        self.assertEqual(self.events, [])

    def test_history(self):
        """List and maps of the cleanings arrive like the map, their errors are told apart."""
        provider = self.login()
        self.events.clear()
        self.backend.read_history().result(5)
        self.backend.read_cleaning_map("7", "#ff102030").result(5)
        [(event, [cleaning]), (event2, number, data)] = self.events
        self.assertEqual((event, cleaning["id"], cleaning["area"], cleaning["reason"]),
                         ("history", "7", 46, None))
        self.assertEqual((event2, number, data["image"]),
                         ("cleaningMap", "7", "data:image/png;base64,Nw=="))
        self.assertEqual(provider.walls, [None, (16, 32, 48)])
        provider.map_error = errors.NoMapError()
        self.events.clear()
        with self.assertLogs("cleanfish.backend", "WARNING"):
            self.backend.read_history().result(5)
            self.backend.read_cleaning_map("7", "#102030").result(5)
        self.assertEqual(self.events, [("error", "no_map", "history"),
                                       ("error", "no_map", "cleaning_map:7")])
        # too late for another robot
        provider.map_error, provider.map_waits = None, True
        result = self.backend.read_history()
        self.wait_for(lambda: len(provider.walls) == 5)
        self.do("select_robot", "b")
        self.events.clear()
        provider.map_waits = False
        result.result(5)
        self.assertEqual(self.events, [])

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

    def test_rooms(self):
        """Rooms are sent once and only if the state allows it."""
        provider = self.login()
        with self.assertLogs("cleanfish.backend", "WARNING"):
            self.assertEqual(self.do("clean_rooms", [1.0])[-1], ("error", "not_allowed", "rooms"))
        self.assertEqual(provider.sent, [])
        provider.changed = {"can_clean_rooms": True}
        with self.assertLogs("cleanfish.backend", "WARNING"):
            self.assertEqual(self.do("clean_rooms", [])[-1], ("error", "not_allowed", "rooms"))
        self.assertEqual(self.do("clean_rooms", [2.0, 1])[-1], ("commandDone", "rooms"))
        self.assertEqual(provider.sent, [("a", [2, 1])])
        provider.run_error = errors.NotConfirmedError()
        self.backend.follow_up_delays = (0.05,)
        with self.assertLogs("cleanfish.backend", "WARNING"):
            self.do("clean_rooms", [1])
        self.wait_for(lambda: ("error", "not_arrived", "rooms") in self.events)
        self.assertEqual(len(provider.sent), 2)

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

    def test_setting(self):
        """A setting is sent once; values that are not offered are not sent."""
        provider = self.login()
        self.assertEqual(self.do("refresh")[0][1]["choices"], {"mode": ["mopping"]})
        events = self.do("change_setting", "mode", "mopping")
        self.assertEqual([e[0] for e in events], ["status", "commandDone"])
        self.assertEqual((events[0][1]["cleaning_mode"], events[0][1]["state"]), ("mopping", "a"))
        self.assertEqual(provider.reads, 1)     # the new value is known without reading
        self.assertEqual(provider.sent, [("a", "mode", "mopping")])
        for setting, value in (("mode", "fly"), ("suction", "quiet")):
            with self.assertLogs("cleanfish.backend", "WARNING"):
                events = self.do("change_setting", setting, value)
            self.assertEqual(events[-1], ("error", "not_allowed", setting))
        self.assertEqual(len(provider.sent), 1)

    def test_unclear_command(self):
        """An unclear command is not repeated, but the status is read afterwards."""
        provider = self.login()
        provider.run_error = errors.NotConfirmedError()
        self.backend.follow_up_delays = (0.05,)
        with self.assertLogs("cleanfish.backend", "WARNING"):
            events = self.do("run_command", "start")
        self.assertEqual(events[-1], ("error", "not_confirmed", "start"))
        self.wait_for(lambda: ("error", "not_arrived", "start") in self.events)
        self.assertEqual((provider.reads, len(provider.sent)), (2, 1))

    def test_unclear_command_worked(self):
        """The status shows that an unclear command or setting was carried out."""
        provider = self.login()
        provider.changed = {"error_code": 114}
        provider.choices = {"mode": ("mopping",), "humidity": ("wet",)}
        self.do("refresh")
        provider.run_error = errors.NotConfirmedError()
        self.backend.follow_up_delays = (0.05,)
        for name, args, new in (("run_command", ("pause",), {"state": "paused"}),
                                ("change_setting", ("mode", "mopping"),
                                 {"cleaning_mode": "mopping"}),
                                ("change_setting", ("humidity", "wet"), {"humidity": "wet"}),
                                ("run_command", ("clear_warning",), {"error_code": 0})):
            with self.assertLogs("cleanfish.backend", "WARNING"):
                self.do(name, *args)
            provider.changed = {**provider.changed, **new}
            self.wait_for(lambda: ("commandDone", args[0]) in self.events)
            self.assertNotIn(("error", "not_arrived", args[0]), self.events)
        self.assertEqual(len(provider.sent), 4)
        # these leave no trace in the status or only after a while
        for command in ("locate", "clean_station"):
            with self.assertLogs("cleanfish.backend", "WARNING"):
                self.do("run_command", command)
            self.wait_for(lambda: not self.backend._following)
            self.assertEqual([e for e in self.events if e[0] in ("error", "commandDone")],
                             [("error", "not_confirmed", command)])

    def test_consumables(self):
        """They follow the first status, are kept and seldom read; failures are not shown."""
        provider = self.login()
        provider.parts = {"filter": {"percent": 5, "hours": 1}}
        first, second = self.do("refresh")
        self.assertEqual((first[1]["consumables"], second[1]["consumables"]), ({}, provider.parts))
        [(_, status)] = self.do("refresh")
        self.assertEqual((status["consumables"], provider.part_reads), (provider.parts, 1))
        provider.part_error = errors.UnavailableError()
        self.backend._consumables_due = 0
        [(_, status)] = self.do("refresh")
        self.assertEqual((status["consumables"], provider.part_reads), (provider.parts, 2))
        self.do("refresh")
        self.assertEqual(provider.part_reads, 2)    # not at once again
        self.assertEqual([e[0] for e in self.do("select_robot", "b")], ["robot", "status"])
        self.assertEqual((provider.part_reads, self.events[2][1]["consumables"]), (3, {}))

    def test_station(self):
        """A task is checked with a fresh list, sent once and has to begin."""
        provider = self.login()
        self.assertEqual(self.do("read_station"), [("station", ["empty", "dry"])])
        self.assertEqual(self.do("run_station_task", "empty"), [("commandDone", "station_empty")])
        self.assertTrue(self.backend._following)
        with self.assertLogs("cleanfish.backend", "WARNING"):
            self.assertEqual(self.do("run_station_task", "wash"),
                             [("station", ["empty", "dry"]), ("error", "not_allowed", "station_wash")])
        self.assertEqual(provider.sent, [("a", "empty")])
        # without an answer the robot tells whether it has begun
        provider.run_error = errors.NotConfirmedError()
        self.assertEqual(self.do("run_station_task", "dry"), [("commandDone", "station_dry")])
        for provider.starts, provider.wait_error in ((False, None),
                                                     (True, errors.RateLimitedError())):
            with self.assertLogs("cleanfish.backend", "WARNING"):
                self.assertEqual(self.do("run_station_task", "dry"),
                                 [("error", "not_started", "station_dry")])
        self.assertEqual(len(provider.sent), 4)
        provider.wait_error, provider.run_error = None, errors.RefusedError()
        with self.assertLogs("cleanfish.backend", "WARNING"):
            self.assertEqual(self.do("run_station_task", "dry"),
                             [("error", "refused", "station_dry")])
        provider.error = errors.UnavailableError()      # reading fails: not shown
        self.assertEqual(self.do("read_station"), [])

    def test_station_expired(self):
        """A session that is refused while waiting ends the login, nothing goes on."""
        provider = self.login()
        provider.wait_error = errors.LoginError()
        with self.assertLogs("cleanfish.backend", "WARNING"):
            events = self.do("run_station_task", "dry")
        self.assertEqual(events[-1], ("error", "auth", "station_dry"))
        self.assertFalse(self.backend._following)
        self.assertEqual(self.do("run_station_task", "dry"), [])

    def test_reset(self):
        """A counter is reset once; the new values arrive with the next status."""
        provider = self.login()
        provider.parts = {"filter": {"percent": 5, "hours": 1}}
        self.do("refresh")
        with self.assertLogs("cleanfish.backend", "WARNING"):
            self.assertEqual(self.do("reset_part", "wheel"), [("error", "not_allowed", "reset_wheel")])
        provider.changed = {"can_reset": False}     # a cleaning has begun meanwhile
        self.backend._status_time -= 60
        with self.assertLogs("cleanfish.backend", "WARNING"):
            self.assertEqual(self.do("reset_part", "filter")[-1],
                             ("error", "not_allowed", "reset_filter"))
        self.assertEqual(provider.sent, [])
        provider.changed = {"can_reset": True}
        self.backend.follow_up_delays = (0.05,)
        self.assertEqual([e for e in self.do("reset_part", "filter") if e[0] != "status"],
                         [("commandDone", "reset_filter")])
        self.events.clear()
        provider.parts = {"filter": {"percent": 100, "hours": 150}}
        self.wait_for(lambda: not self.backend._following)
        self.assertEqual([e[1]["consumables"] for e in self.events if e[0] == "status"],
                         [provider.parts] * 2)
        self.assertEqual(provider.sent, [("a", "filter")])

    def test_unclear_reset(self):
        """The counter shows whether an unclear reset was carried out."""
        provider = self.login()
        provider.parts = {"filter": {"percent": 5, "hours": 1}}
        self.do("refresh")
        self.backend.follow_up_delays = (0.05,)
        provider.run_error = errors.NotConfirmedError()
        for parts, expected in (
            (provider.parts, ("error", "not_arrived", "reset_filter")),
            ({"filter": {"percent": 100, "hours": 150}}, ("commandDone", "reset_filter")),
        ):
            with self.assertLogs("cleanfish.backend", "WARNING"):
                self.do("reset_part", "filter")
            provider.parts = parts
            self.wait_for(lambda: expected in self.events)
        self.assertEqual(len(provider.sent), 2)

    def test_status_after_command(self):
        """The status after a command is tried several times before an error is shown."""
        provider = self.login()
        self.do("refresh")
        self.backend.follow_up_delays = (0.02, 0.4, 0.02)
        self.do("run_command", "pause")
        provider.error = errors.UnavailableError()
        self.wait_for(lambda: provider.reads >= 2)
        self.assertEqual(self.do("refresh"), [])        # also not shown meanwhile
        provider.error = None
        self.wait_for(lambda: not self.backend._following)
        self.assertEqual([e for e in self.events if e[0] == "error"], [])
        self.assertEqual(self.events[-2][0], "status")
        self.do("run_command", "pause")
        provider.error = errors.UnavailableError()
        reads = provider.reads
        with self.assertLogs("cleanfish.backend", "WARNING"):
            self.wait_for(lambda: ("error", "unavailable", "refresh") in self.events)
        self.assertEqual(provider.reads - reads, 3)
        self.assertFalse(self.backend._following)

    def test_logout(self):
        """Logout closes the provider; a new login replaces an old one."""
        first, second = self.login(), self.login()
        self.assertTrue(first.closed)
        self.assertEqual(self.do("logout")[0], ("loggedOut",))
        self.assertTrue(second.closed)
        self.assertEqual(self.do("refresh"), [])


class SavedLoginTest(Base):
    """Staying logged in."""

    def renew(self, token):
        """Let the provider report new tokens, as during a request."""
        self.backend._loop.call_soon_threadsafe(FakeProvider.last.renew, token)

    def test_restart(self):
        """The login and the robot survive a restart; the password is never stored."""
        self.do("login", "fake", {"password": "pw"}, True)
        self.do("select_robot", "b")
        self.stop()
        self.assertNotIn("pw", self.store.value)
        self.assertNotIn("first", self.path.read_text())
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
        self.start()
        self.assertTrue(self.backend.config["saved_login"])
        events = self.do("restore", False)
        self.assertEqual(events[1][1]["id"], "b")
        self.assertEqual(FakeProvider.last.settings["session"], "first")

    def test_renewal(self):
        """New tokens are stored at once, the last ones win, closing waits for them."""
        self.login(True)
        self.wait_for(lambda: self.store.written == ["first"])
        self.store.gate.clear()
        for token in ("second", "third", "fourth"):
            self.renew(token)
        threading.Timer(0.2, self.store.gate.set).start()
        self.stop()
        self.assertEqual(json.loads(self.store.value)["settings"]["session"], "fourth")

    def test_renewal_without_connection(self):
        """Tokens renewed during a failed start are kept and used for the next try."""
        self.login(True)
        self.stop()
        self.start()
        FakeProvider.next_error = errors.NoConnectionError()
        self.store.value = self.store.value.replace("first", "old")
        with self.assertLogs("cleanfish.backend", "WARNING"):
            self.assertEqual(self.do("restore", False)[-1], ("error", "no_connection", "restore"))
        self.wait_for(lambda: "first" in self.store.value)
        FakeProvider.next_error = None
        self.assertEqual(self.do("restore", False)[0][0], "loggedIn")
        self.assertEqual(FakeProvider.last.settings["session"], "first")

    def test_locked(self):
        """The device lock is only asked for if the user wants it."""
        self.login(True)
        self.stop()
        self.store.locked = True
        self.start()
        with self.assertLogs("cleanfish.backend", "WARNING"):
            self.assertEqual(self.do("restore", False), [("error", "locked", "restore")])
        self.assertEqual(self.do("restore", True)[0][0], "loggedIn")

    def test_refused_release(self):
        """A refused release keeps the stored login."""
        self.login(True)
        self.stop()
        self.start()
        self.store.error = SecretsError("refused", 1)
        with self.assertLogs("cleanfish.backend", "WARNING"):
            self.assertEqual(self.do("restore", True), [("error", "not_released", "restore")])
        self.store.error = None
        self.assertEqual(self.do("restore", True)[0][0], "loggedIn")

    def test_expired(self):
        """A refused session is deleted, the form gets user name and region."""
        self.login(True)
        self.wait_for(lambda: self.store.written)
        FakeProvider.last.error = errors.LoginError()
        with self.assertLogs("cleanfish.backend", "WARNING"):
            events = self.do("refresh")
        self.assertEqual(events, [("account", {"username": "me", "region": "eu"}),
                                  ("savedLogin", False), ("error", "auth", "refresh")])
        self.assertIsNone(self.store.value)
        self.assertFalse(self.backend.config["saved_login"])

    def test_not_saved(self):
        """Without Sailfish Secrets the app works until it is closed."""
        self.store.error = SecretsError("missing")
        with self.assertLogs("cleanfish.backend", "WARNING"):
            self.login(True)
            self.wait_for(lambda: ("error", "not_saved", "save") in self.events)
        self.assertEqual(self.do("refresh")[0][0], "status")
        self.assertFalse(self.backend.config["saved_login"])

    def test_not_wanted(self):
        """Without the option nothing is stored and an older login is deleted."""
        self.login()
        self.renew("second")
        self.assertEqual(self.do("refresh")[0][0], "status")
        self.assertIsNone(self.store.value)
        self.login(True)
        self.wait_for(lambda: self.store.value)
        self.login()
        self.assertIsNone(self.store.value)

    def test_logout(self):
        """Logout deletes the login, also while it is being stored."""
        self.login(True)
        self.wait_for(lambda: self.store.written)
        self.store.gate.clear()
        self.renew("second")
        threading.Timer(0.1, self.store.gate.set).start()
        self.assertEqual(self.do("logout")[0], ("loggedOut",))
        self.assertIsNone(self.store.value)
        self.assertFalse(self.backend.config["saved_login"])

    def test_failed_login(self):
        """A failed login with another account does not replace the saved one."""
        self.login(True)
        self.stop()
        self.start()
        self.store.value = self.store.value.replace("first", "saved")
        with self.assertLogs("cleanfish.backend", "WARNING"):
            self.do("login", "fake", {"password": "empty"}, True)
        self.assertEqual(self.do("restore", False)[0][0], "loggedIn")
        self.assertEqual(FakeProvider.last.settings["session"], "saved")

    def test_demo(self):
        """Trying the demo neither stores nor deletes a login."""
        self.login(True)
        self.stop()
        self.start()
        self.do("login", "demo", {}, True)
        self.assertEqual(self.do("logout"), [("loggedOut",)])
        self.assertEqual(len(self.store.written), 1)
        self.assertEqual(self.do("restore", False)[0][0], "loggedIn")

    def test_damaged(self):
        """An unusable or missing login leads to the login page."""
        for value, expected in (("[]", ("error", "not_released", "restore")),
                                (None, ("loggedOut",))):
            self.store.value = value
            self.backend.config.set("saved_login", True)
            events = self.do("restore", False)
            self.assertEqual(events, [("savedLogin", False), expected])


class RequestLogTest(Base):
    """The log for troubleshooting."""

    def setUp(self):
        """Use a data folder of the test."""
        super().setUp()
        patch = mock.patch.dict(os.environ, XDG_DATA_HOME=str(self.path.parent.parent))
        patch.start()
        self.addCleanup(patch.stop)
        self.addCleanup(requestlog.configure, False)

    def test_switch(self):
        """It only writes while it is on, survives switching off and can be deleted."""
        requestlog.request("login", 1, "HTTP 200", 1)
        self.assertEqual(requestlog.content()["size"], 0)
        requestlog.configure(True)
        requestlog.request("get_properties", 2.64, "ReadTimeout", 2)
        requestlog.state("paused", "idle")
        requestlog.state("error", "idle", "mop_removed", 69)
        provider = self.login()
        provider.error = errors.LoginError("secret")
        with self.assertLogs("cleanfish.backend", "WARNING"):
            self.do("refresh")
        requestlog.configure(False)
        requestlog.request("login", 1, "HTTP 200", 1)
        log = requestlog.content()
        lines = [line[21:] for line in log["text"].splitlines()]
        self.assertEqual(lines, ["log switched on", "  2.6 s  get_properties: ReadTimeout  (attempt 2)",
                                 "state     paused, station idle",
                                 "state     error, station idle, error 69 mop_removed",
                                 "error     refresh: auth", "log switched off"])
        self.assertEqual(pathlib.Path(log["path"]).parent.stat().st_mode & 0o777, 0o700)
        requestlog.clear()
        self.assertEqual(requestlog.content()["text"], "")

    def test_limit(self):
        """Old entries are dropped, the page shows the newest ones."""
        requestlog.configure(True)
        for number in range(12000):
            requestlog.request(str(number), 0, "HTTP 200", 1)
        log = requestlog.content()
        self.assertLessEqual(log["size"], 2 * requestlog.MAX_BYTES)
        self.assertEqual(len(log["text"].splitlines()), requestlog.SHOWN_LINES)
        self.assertIn(" 11999: ", log["text"])


class ConfigTest(Base):
    """The settings file."""

    def test_values(self):
        """Only known settings of the right type are accepted, damage is survived."""
        config = Config(self.path)
        config.set("interval", 60)
        self.assertEqual(Config(self.path)["interval"], 60)
        for name, value in (("interval", "60"), ("confirm_start", 1), ("other", 1)):
            with self.assertRaises(ValueError):
                config.set(name, value)
        for text in ("{", "[]", '{"interval": "x"}'):
            self.path.write_text(text)
            self.assertEqual(Config(self.path)["interval"], 15)


if __name__ == "__main__":
    unittest.main()
