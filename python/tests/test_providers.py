"""Tests of the Dreame and the demo provider; no network, no account."""

import asyncio
import struct
import time
import unittest
import zlib
from dataclasses import replace

import common  # noqa: F401 - sets the import paths
import dreame_client
import httpx
from cleanfish.core import errors
from cleanfish.core.models import STATION_TASKS, Command, Robot
from cleanfish.providers.demo import SPEED, DemoProvider
from cleanfish.providers.dreame import DreameProvider, allowed_actions, possible_choices
from dreame_client import codes
from dreame_client.models import parse_status

LOCATE = {Command.LOCATE}
MODES = dreame_client.CLEANING_MODES


class FakeCloud:
    """Replacement for DreameCloud."""

    def __init__(self, username, password, *, region, session, on_session, on_request):
        """Remember the login data."""
        self.login_data = (username, password, region)
        self.on_request = on_request
        self.error = None
        self.values = {}            # additional raw values
        self.calls = []

    async def list_vacuums(self):
        """Return one robot."""
        return [dreame_client.Device("7", "Robbi", "dreame.vacuum.r2469x", None, True, "")]

    async def get_status(self, device, consumables):
        """Return values of a real robot that has finished."""
        return parse_status(device.model, {(2, 1): 13, (2, 2): 0, (3, 1): 100, (3, 2): 1,
                                           (4, 23): 3840, (4, 25): 0, (9, 2): 83, (9, 1): 250,
                                           (4, 4): 1, **self.values})

    async def get_station_tasks(self, device):
        """Return tasks."""
        return ("empty", "wash")

    async def get_consumables(self, device):
        """Return one part."""
        return {"main_brush": dreame_client.Consumable(83, 250)}

    def __getattr__(self, name):
        """Offer every command and remember its use."""
        async def call(device, *args):
            """Remember the call or fail."""
            if self.error:
                raise self.error
            self.calls.append((name, device.id, *args))
        return call


class DreameTest(unittest.IsolatedAsyncioTestCase):
    """Translation between library and app."""

    async def asyncSetUp(self):
        """Create a provider with a fake client."""
        self.provider = DreameProvider(
            {"username": " me ", "password": "pw", "region": "eu"}, client=FakeCloud)
        self.cloud = self.provider._cloud
        [self.robot] = await self.provider.robots()

    async def test_status(self):
        """Robot and status arrive in the neutral form."""
        self.assertEqual(self.cloud.login_data, ("me", "pw", "eu"))
        self.assertEqual(self.robot, Robot("7", "Robbi", "dreame.vacuum.r2469x", "", True))
        status = (await self.provider.status(self.robot)).to_dict()
        self.assertEqual((status["state"], status["battery"]), ("charging_completed", 100))
        self.assertEqual(status["actions"], ["start", "locate"])
        self.assertEqual(await self.provider.consumables(self.robot),
                         {"main_brush": {"percent": 83, "hours": 250}})

    async def test_commands(self):
        """Every command calls the right function of the library."""
        with self.assertRaises(errors.NotAllowedError):     # no warning
            await self.provider.run(self.robot, Command.CLEAR_WARNING)
        self.cloud.values = {(2, 2): 114}
        await self.provider.status(self.robot)
        for command in Command:
            await self.provider.run(self.robot, command)
        self.assertEqual(self.cloud.calls[-1], ("clear_warning", "7", 114))
        self.assertEqual([c[0] for c in self.cloud.calls],
                         ["start", "pause", "stop", "return_to_dock", "locate",
                          "start_station_cleaning", "clear_warning"])

    async def test_interrupted_washing(self):
        """After an empty water tank, "start" continues washing; values of a real robot."""
        self.cloud.values = {(2, 1): 21, (4, 25): 4, (3, 2): 1}
        status = await self.provider.status(self.robot)
        self.assertEqual((status.state, status.continues), ("washing_paused", True))
        self.assertEqual((status.actions, status.choices),
                         ({Command.START, Command.STOP} | LOCATE, {}))
        await self.provider.run(self.robot, Command.START)
        self.cloud.values = {}
        self.assertFalse((await self.provider.status(self.robot)).continues)
        await self.provider.run(self.robot, Command.START)
        self.assertEqual([c[0] for c in self.cloud.calls], ["continue_washing", "start"])

    async def test_warnings_and_station(self):
        """A reminder is no error; the robot only leaves if it is docked and free."""
        self.provider._devices["7"] = replace(self.provider._devices["7"], firmware="4.3.9_1642")
        for values, warning, extra in (
            ({}, False, {"clean_station"}),
            ({(2, 1): 8, (4, 25): 2, (2, 2): 114}, True, {"clean_station", "clear_warning"}),
            ({(2, 1): 2, (3, 2): 2, (2, 2): 114}, True, {"clear_warning"}),
            ({(2, 1): 4, (3, 2): 2, (2, 2): 69}, False, set()),
            ({(2, 1): 9, (4, 25): 1}, False, set()),
        ):
            self.cloud.values = values
            status = await self.provider.status(self.robot)
            self.assertEqual((status.warning, status.can_clean_station), (warning, True))
            self.assertEqual({c.value for c in status.actions}
                             & {"clean_station", "clear_warning"}, extra)

    async def test_task(self):
        """Only tasks that clean something are named."""
        for number, task in ((0, None), (1, "complete"), (3, "rooms"), (8, "rooms"), (2, "zones"),
                             (27, None), (5, None)):
            self.cloud.values = {(4, 7): number}
            self.assertEqual((await self.provider.status(self.robot)).task, task)

    async def test_detergent(self):
        """A low level is shown next to an error and blocks nothing; values of a real robot."""
        for values, low in (({}, False), ({(27, 4): 0}, False), ({(27, 4): 2}, True),
                            ({(27, 4): 2, (2, 2): 114}, True)):
            self.cloud.values = values
            status = await self.provider.status(self.robot)
            self.assertEqual((status.detergent_low, status.error_code), (low, values.get((2, 2), 0)))
            self.assertIn(Command.START, status.actions)

    async def test_humidity(self):
        """Only unusual values are shown exactly; the washing interval has its own error."""
        for value, shown in ((16, ("moist", None)), (20, ("moist", 20)), (27, ("wet", None))):
            self.cloud.values = {(28, 1): value}
            status = await self.provider.status(self.robot)
            self.assertEqual((status.humidity, status.wetness), shown)
            self.assertEqual(status.choices["humidity"], dreame_client.MOP_HUMIDITY_LEVELS)
        await self.provider.change(self.robot, "humidity", "wet")
        self.assertEqual(self.cloud.calls, [("set_mop_humidity", "7", "wet")])
        self.cloud.error = dreame_client.NotSupportedError("x")
        for value, error in (("wet", errors.WashIntervalError), ("moist", errors.NotAllowedError)):
            with self.assertRaises(error):
                await self.provider.change(self.robot, "humidity", value)

    async def test_errors(self):
        """Every library error has its counterpart and loses the server text."""
        for old, new in (
            (dreame_client.AuthError("secret"), errors.LoginError),
            (dreame_client.NoConnectionError("secret"), errors.NoConnectionError),
            (dreame_client.NoAnswerError("secret"), errors.NoAnswerError),
            (dreame_client.RateLimitedError("secret"), errors.RateLimitedError),
            (dreame_client.DeviceUnavailableError("secret"), errors.UnavailableError),
            (dreame_client.NotConfirmedError("secret"), errors.NotConfirmedError),
            (dreame_client.CommandError("secret"), errors.RefusedError),
            (dreame_client.NotSupportedError("secret"), errors.NotAllowedError),
            (dreame_client.ServerError("secret"), errors.RobotError),
        ):
            self.cloud.error = old
            with self.assertRaises(errors.RobotError) as caught:
                await self.provider.run(self.robot, Command.START)
            self.assertIs(type(caught.exception), new)
            self.assertNotIn("secret", str(caught.exception))

    async def test_settings(self):
        """Settings reach the library; CleanGenius and room settings block them."""
        choices = (await self.provider.status(self.robot)).choices
        self.assertEqual(set(choices), {"mode", "suction"})
        self.assertEqual(choices["mode"], MODES)
        await self.provider.change(self.robot, "mode", choices["mode"][1])
        await self.provider.change(self.robot, "suction", choices["suction"][0])
        self.assertEqual(self.cloud.calls, [("set_cleaning_mode", "7", "mopping"),
                                            ("set_suction", "7", "quiet")])
        for values, overridden, suction in (
            ({(4, 50): '[{"k":"SmartHost","v":1}]', (4, 26): 1}, "cleangenius", "standard"),
            ({(4, 26): 1}, "rooms", "standard"),
            ({(4, 50): '[{"k":"SuctionMax","v":1}]'}, None, "maximum"),
        ):
            self.cloud.values = values
            status = await self.provider.status(self.robot)
            self.assertEqual((status.overridden, status.suction), (overridden, suction))
            self.assertEqual(status.choices == {}, overridden is not None)

    async def test_washing(self):
        """How often the mops are washed can be read and chosen within the limits."""
        switch = '[{"k":"BackWashType","v":%d}]'
        for values, shown, last in (
            ({(4, 50): switch % 1, (4, 23): 15 << 8, (28, 1): 16}, "area:15", "time:50"),
            ({(4, 50): switch % 2, (4, 23): 20 << 8, (28, 1): 27}, "time:20", "time:20"),
            ({(4, 50): switch % 3, (4, 23): 0, (28, 1): 16}, "room", "time:50"),
        ):
            self.cloud.values = values
            status = await self.provider.status(self.robot)
            self.assertEqual(status.washing, shown)
            offered = status.choices["washing"]
            self.assertEqual([v for v in offered if v.startswith("time")][-1], last)
            self.assertIn("room", offered)
        self.cloud.values[(4, 26)] = 1      # settings per room do not concern it
        self.assertEqual(set((await self.provider.status(self.robot)).choices), {"washing"})
        self.cloud.values = {(2, 1): 1, **self.cloud.values}
        self.assertEqual((await self.provider.status(self.robot)).choices, {})
        for value in ("area:15", "room"):
            await self.provider.change(self.robot, "washing", value)
        self.assertEqual(self.cloud.calls, [("set_mop_washing", "7", "area", 15),
                                            ("set_mop_washing", "7", "room", None)])
        self.cloud.error = ValueError("too long")
        with self.assertRaises(errors.NotAllowedError):
            await self.provider.change(self.robot, "washing", "area:35")

    async def test_reset_blocked(self):
        """The counters cannot be set back while the robot or the station works."""
        for values, expected in (({}, True), ({(2, 1): 8, (4, 25): 2}, True),
                                 ({(2, 1): 1}, False), ({(2, 1): 3}, False),
                                 ({(4, 25): 1}, False)):
            self.cloud.values = values
            self.assertEqual((await self.provider.status(self.robot)).can_reset, expected, values)

    async def test_station_and_reset(self):
        """Tasks and counters reach the library; the names are the same."""
        self.assertEqual(STATION_TASKS, tuple(dreame_client.STATION_TASKS))
        self.assertEqual(await self.provider.station_tasks(self.robot), ("empty", "wash"))
        await self.provider.start_station_task(self.robot, "wash")
        await self.provider.wait_for_station_task(self.robot, "wash")
        await self.provider.reset_consumable(self.robot, "filter")
        self.assertEqual(self.cloud.calls, [
            ("start_station_task", "7", "wash"), ("wait_for_station_task", "7", "wash"),
            ("reset_consumable", "7", "filter")])

    def test_possible_choices(self):
        """Nothing can be changed while the robot or the station works."""
        for state in ("sweeping", "paused", "returning", "washing", "building", None):
            self.assertEqual(possible_choices(state, "idle", MODES, "quiet"), {})
        self.assertEqual(possible_choices("idle", "washing", MODES, "quiet"), {})
        self.assertEqual(set(possible_choices("drying", "drying", (), "quiet")), {"suction"})

    def test_allowed_actions(self):
        """Pause and stop are blocked while the station works or the robot maps."""
        for state in codes.STATES.values():
            for station in ("washing", "clean_add_water", "returning_to_drain"):
                self.assertEqual(allowed_actions(state, station, "charging"), LOCATE)
            self.assertEqual(allowed_actions(state, "paused", "charging"),
                             {Command.START, Command.STOP} | LOCATE)
        for state in ("washing", "auto_emptying", "draining", "building", "returning_to_wash",
                      "unknown_999", None):
            self.assertEqual(allowed_actions(state, "idle", "not_charging"), LOCATE)
        c = Command
        for state, charging, expected in (
            ("sweeping_and_mopping", "not_charging", {c.PAUSE, c.STOP, c.DOCK}),
            ("paused", "not_charging", {c.START, c.STOP, c.DOCK}),
            ("returning", "return_to_charge", {c.STOP}),
            ("idle", "not_charging", {c.START, c.DOCK}),
            ("drying", "charging", {c.START}),
            ("charging", "charging", {c.START}),
        ):
            self.assertEqual(allowed_actions(state, "idle", charging), expected | LOCATE, state)

    def test_known_states(self):
        """The rules only use names that the library knows."""
        from cleanfish.providers import dreame

        self.assertLessEqual(dreame._CLEANING | dreame._READY, set(codes.STATES.values()))
        self.assertLessEqual(dreame._STATION_BUSY, set(codes.STATION_STATES.values()))


class MapTest(unittest.IsolatedAsyncioTestCase):
    """Map for the app."""

    def pixels(self, png):
        """Return the rows of a picture.

        Args:
            png: Picture with one byte per pixel.
        """
        width, height = struct.unpack(">II", png[16:24])
        start = png.index(b"IDAT")
        size = struct.unpack(">I", png[start - 4:start])[0]
        data = zlib.decompress(png[start + 4:start + 4 + size])
        return [data[i * (width + 1) + 1:(i + 1) * (width + 1)] for i in range(height)]

    def lines(self, png):
        """Return the middle of the line in each row of a picture that has one.

        Args:
            png: Picture with one byte per pixel.
        """
        return [(round((row.index(1) + row.rindex(1)) / 2), y)
                for y, row in enumerate(self.pixels(png)) if 1 in row]

    async def test_dreame(self):
        """Positions are pixels of the picture, errors have a code of their own."""
        provider = DreameProvider({"username": "me", "password": "pw", "region": "eu"},
                                  client=FakeCloud)
        [robot] = await provider.robots()
        data = dreame_client.VacuumMap(
            4, 2, 50, -100, 0, 0, bytes([1, 1, 255, 0, 1, 1, 254, 0]),
            (dreame_client.Room(1, "", "kitchen", 1, -50, 50, 0.0),),
            station=dreame_client.Position(0, 0),
            tracks=(dreame_client.Track("sweeping", ((-100, 0), (0, 100))),))

        async def load(_device):
            """Return the map or fail."""
            if provider._cloud.error:
                raise provider._cloud.error
            return data

        provider._cloud.get_map = load
        result = await provider.map(robot, (1, 2, 3))
        self.assertEqual((result.width, result.height, result.station, result.robot),
                         (4, 2, (2.0, 2.0), None))
        self.assertTrue(result.way.startswith(b"\x89PNG"))
        # 8 times as fine; from the lower left corner to the middle of the upper edge
        self.assertEqual(struct.unpack(">II", result.way[16:24]), (32, 16))
        middle = self.lines(result.way)
        self.assertGreater(len(middle), 12)
        for x, y in middle:
            self.assertAlmostEqual(x, 16 - y, delta=2.5)
        self.assertEqual([(r["kind"], r["x"], r["y"]) for r in result.rooms], [("kitchen", 1, 1)])
        self.assertIn(bytes((1, 2, 3)), result.image)
        # this map is not saved: its rooms cannot be cleaned
        self.assertEqual((result.grid, result.to_dict()["rooms"][0]["mark"]), ("", ""))
        with self.assertRaises(errors.NotAllowedError):
            await provider.clean_rooms(robot, [1])
        data = replace(data, saved=True, active=(1,), missed={1: "blocked_by_door"})
        result = await provider.map(robot, (1, 2, 3))
        self.assertEqual(result.to_dict()["active"], [1])
        self.assertEqual(result.to_dict()["missed"], [{"room": 1, "reason": "blocked_by_door"}])
        # only this room is hatched: same area as the way, otherwise transparent
        self.assertEqual(result.hatching[16:24], result.way[16:24])
        for row in self.pixels(result.hatching):
            self.assertEqual((set(row[:16]), set(row[16:])), ({1, 2}, {0}))
        data = replace(data, missed={})
        self.assertEqual((await provider.map(robot, (1, 2, 3))).hatching, b"")
        inside = chr(256 + 1)       # the upper row comes first
        self.assertEqual(result.grid, inside * 2 + ".." + inside * 2 + "..")
        self.assertTrue(result.to_dict()["rooms"][0]["mark"].startswith("data:image/png"))
        for rooms in ([], [2], [1, 2]):
            with self.assertRaises(errors.NotAllowedError):
                await provider.clean_rooms(robot, rooms)
        self.assertEqual(provider._cloud.calls, [])
        await provider.clean_rooms(robot, [1])
        self.assertEqual(provider._cloud.calls, [("clean_rooms", "7", [1])])
        for error, expected in ((dreame_client.ServerError("x"), errors.NoMapError),
                                (dreame_client.NoConnectionError("x"), errors.NoConnectionError)):
            provider._cloud.error = error
            with self.assertRaises(expected):
                await provider.map(robot, (1, 2, 3))

    async def test_history(self):
        """Cleanings keep the name of their map file inside the provider."""
        provider = DreameProvider({"username": "me", "password": "pw", "region": "eu"},
                                  client=FakeCloud)
        [robot] = await provider.robots()
        entry = dreame_client.Cleaning(1000, 52, 46, "cleaning", "interrupted", "robot_lifted",
                                       "cleangenius", None, True, "secret,key", {})
        entry = replace(entry, missed={2: "blocked_by_door"})
        old = replace(entry, missed={}, start=900, file=None, method="default_mode")
        asked = []

        async def history(_device):
            """Return two cleanings."""
            return [entry, old]

        async def cleaning_map(_device, cleaning):
            """Return a map or fail."""
            asked.append(cleaning)
            if provider._cloud.error:
                raise provider._cloud.error
            return dreame_client.VacuumMap(1, 1, 50, 0, 0, pixels=b"\1")

        provider._cloud.get_history, provider._cloud.get_cleaning_map = history, cleaning_map
        with self.assertRaises(errors.NoMapError):      # the list was not read yet
            await provider.cleaning_map(robot, "1000", (1, 2, 3))
        first, second = await provider.history(robot)
        self.assertNotIn("secret", repr(first) + str(first.to_dict()))
        self.assertEqual((first.id, first.start, first.reason, first.cleangenius, first.has_map),
                         ("1000", 1000, "robot_lifted", True, True))
        self.assertEqual((second.cleangenius, second.has_map), (False, False))
        self.assertEqual([c.to_dict()["missed"] for c in (first, second)],
                         [[{"room": 2, "reason": "blocked_by_door"}], []])
        self.assertEqual((await provider.cleaning_map(robot, "1000", (1, 2, 3))).width, 1)
        self.assertEqual(asked, [entry])
        provider._cloud.error = dreame_client.ServerError("x")
        with self.assertRaises(errors.NoMapError):
            await provider.cleaning_map(robot, "1000", (1, 2, 3))

    async def test_demo_history(self):
        """The demo robots have invented cleanings, not all with a map."""
        provider = DemoProvider({})
        robot = (await provider.robots())[0]
        cleanings = await provider.history(robot)
        self.assertEqual(cleanings, sorted(cleanings, key=lambda c: -c.start))
        self.assertTrue((await provider.cleaning_map(robot, cleanings[0].id, (0, 0, 0))).way)
        with self.assertRaises(errors.NoMapError):
            await provider.cleaning_map(robot, cleanings[-1].id, (0, 0, 0))

    async def test_demo(self):
        """The demo robot stands in its station, later at the end of its way."""
        clock = [0.0]
        provider = DemoProvider({}, clock=lambda: clock[0])
        robot = (await provider.robots())[0]
        result = await provider.map(robot, (0, 0, 0))
        self.assertEqual((result.robot, result.way, len(result.rooms)), (result.station, b"", 4))
        self.assertEqual(len(result.grid), result.width * result.height)
        self.assertTrue((await provider.status(robot)).can_clean_rooms)
        await provider.clean_rooms(robot, [1])
        status = await provider.status(robot)
        self.assertEqual((status.can_clean_rooms, status.task), (False, "rooms"))
        self.assertEqual((await provider.map(robot, (0, 0, 0))).active, (1,))
        clock[0] += 600 / SPEED
        result = await provider.map(robot, (0, 0, 0))
        self.assertTrue(result.way)
        self.assertNotEqual(result.robot, result.station)


class RenewalTest(unittest.IsolatedAsyncioTestCase):
    """Continuing with stored tokens, with the real library and a simulated server."""

    async def restore(self, answer):
        """Start with an expired session and list the robots.

        Args:
            answer: HTTP answer to the renewal.

        Returns:
            Logins reported by the provider and bodies of the login requests.
        """
        saved, bodies = [], []

        def server(request):
            """Answer renewal and device list."""
            if b"grant_type" in request.content:
                bodies.append(request.content.decode())
                return answer
            return httpx.Response(200, json={"code": 0, "data": {"page": {"records": []}}})

        old = dreame_client.Session("a1", "r1", time.time() - 9999, "eu").to_dict()
        provider = DreameProvider(
            {"username": "me", "region": "eu", "session": old}, saved.append,
            lambda *a, **k: dreame_client.DreameCloud(
                *a, **k, transport=httpx.MockTransport(server)))
        try:
            await provider.robots()
        finally:
            await provider.close()
            self.assertEqual(len(bodies), 1)
            self.assertIn("r1", bodies[0])
        return saved

    async def test_renewal(self):
        """The new tokens are reported in a form that a new provider accepts."""
        [saved] = await self.restore(httpx.Response(
            200, json={"access_token": "a2", "refresh_token": "r2", "expires_in": 7200}))
        self.assertEqual((saved["username"], saved["session"]["refresh_token"]), ("me", "r2"))
        self.assertNotIn("password", saved)
        await DreameProvider(saved).close()

    async def test_expired(self):
        """A refused renewal means a new login."""
        with self.assertRaises(errors.LoginError):
            await self.restore(httpx.Response(401, json={}))


class DemoTest(unittest.TestCase):
    """The simulated robots."""

    def test_cleaning(self):
        """A cleaning runs through all states."""
        clock = [100.0]
        provider = DemoProvider({}, clock=lambda: clock[0])
        robot, _ = asyncio.run(provider.robots())

        def after(minutes):
            """Return the status after some simulated minutes."""
            clock[0] += minutes * 60 / SPEED
            return asyncio.run(provider.status(robot))

        def run(name):
            """Send a command that has to be allowed."""
            self.assertIn(Command(name), after(0).actions)
            asyncio.run(provider.run(robot, Command(name)))

        self.assertEqual(after(5).state, "charging_completed")
        asyncio.run(provider.change(robot, "mode", "mopping"))
        run("start")
        self.assertEqual((after(1).state, after(0).choices), ("mopping", {}))
        run("stop")
        asyncio.run(provider.change(robot, "mode", "sweeping_and_mopping"))
        run("start")
        status = after(10)
        self.assertEqual((status.state, status.cleaning_time, status.cleaned_area),
                         ("sweeping_and_mopping", 10, 9))
        self.assertLess(status.battery, 100)
        run("pause")
        self.assertEqual((after(10).state, after(0).cleaning_time), ("paused", 10))
        run("start")
        self.assertEqual(after(5).cleaning_time, 15)
        run("dock")
        self.assertEqual(after(1).state, "returning")
        self.assertEqual((after(2).state, after(0).actions), ("washing", LOCATE))
        self.assertEqual(after(3).state, "drying")
        self.assertEqual((after(0).error, after(0).warning), ("clean_mop_pad", True))
        run("clean_station")
        self.assertEqual((after(0).state, after(2).state), ("station_cleaning", "idle"))
        run("clear_warning")
        self.assertIsNone(after(0).error)
        run("dock")
        self.assertEqual((after(3).state, after(3).state), ("washing", "drying"))
        self.assertEqual((after(120).state, after(0).battery), ("charging_completed", 100))
        run("start")
        self.assertEqual(after(1).cleaning_time, 1)
        run("stop")
        self.assertEqual((after(1).state, Command.DOCK in after(0).actions), ("idle", True))

    def test_station(self):
        """Station tasks, counters and the washing of the mops."""
        clock = [100.0]
        provider = DemoProvider({}, clock=lambda: clock[0])
        robot, other = asyncio.run(provider.robots())

        def tasks():
            """Return what the station can do."""
            return asyncio.run(provider.station_tasks(robot))

        def start(task):
            """Start a task that has to be possible."""
            self.assertIn(task, tasks())
            asyncio.run(provider.start_station_task(robot, task))

        start("empty")
        self.assertEqual(tasks(), ())
        clock[0] += 300 / SPEED
        start("wash")
        self.assertEqual(tasks(), ())
        clock[0] += 200 / SPEED
        start("stop_drying")
        start("dry")
        self.assertIn("stop_drying", tasks())
        asyncio.run(provider.reset_consumable(robot, "sensors"))
        self.assertEqual([asyncio.run(provider.consumables(r))["sensors"]["percent"]
                          for r in (robot, other)], [100, 5])
        status = asyncio.run(provider.status(robot))
        self.assertIn(status.washing, status.choices["washing"])
        asyncio.run(provider.change(robot, "humidity", "wet"))
        self.assertNotIn("area:25", asyncio.run(provider.status(robot)).choices["washing"])


if __name__ == "__main__":
    unittest.main()
