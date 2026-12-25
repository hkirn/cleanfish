# AGENTS.md – guide for AI coding agents

Context, rules and decisions for agents working on **Cleanfish** that the code
alone does not tell. Read it before changing anything and keep it up to date:
update [State](#6-state-and-next-steps) and [Decisions](#7-decisions) with your work.

## 1. Working with the user
- Talk to the user in **German**. Code, comments, commit messages and this file
  are in **English**. UI source strings are English (`qsTr`).
- `README.md` and `README.de.md` have the same content: change both together. Changes that
  users notice also go to `CHANGELOG.md`; the version is in `python/cleanfish/__init__.py`
  and `rpm/cleanfish.spec`.
- Asked for an explanation or a plan: explain first and wait.
- **No build, commit, push or publishing without an explicit OK.** Usual flow:
  implement → host tests → summary → user reviews → *bauen* → user tests on the
  phone → *committen* → *pushen*.
- The user tests on a real phone (Jolla Phone, Sailfish OS 5.2, aarch64) and a real
  robot (Dreame L10s Ultra Gen 2, `dreame.vacuum.r2469x`, region `eu`). Say clearly
  what was only tested on the host. Only the user triggers commands that move the robot.
- The user types passwords; never ask for them in the chat, print or log them or tokens.
- Never put personal data (e-mail, robot name, device id, MAC, maps) into files,
  logs or screenshots of the repository.
- Document every function including its parameters: Python docstrings with `Args:`,
  `Returns:`, `Raises:`; QML/JS with `/** @param … @returns … */`.

## 2. Overview
Unofficial Sailfish OS app for Dreame robot vacuums, not affiliated with Dreame.
Do not use the Dreame logo or "Dreame" in the app name.

```
QML (Silica) ─PyOtherSide─▶ backend.py ─▶ core (neutral) ─▶ providers/dreame.py ─▶ dreame_client
                                                         └▶ providers/demo.py (simulated)
```

| Path | Content |
|---|---|
| `qml/cleanfish.qml` | Shared state, Python bridge, error texts, refresh timer |
| `qml/pages/`, `qml/cover/` | Pages, building blocks, cover |
| `python/cleanfish/backend.py` | asyncio loop in a thread; the events are listed at its top |
| `python/cleanfish/core/` | Neutral robot, status, commands, errors, provider interface |
| `python/cleanfish/providers/` | Dreame and demo robots |
| `python/cleanfish/secretstore.py` | Login in Sailfish Secrets (ctypes, copied from Wattfish) |
| `python/cleanfish/requestlog.py` | Optional log of the requests (name, duration, codes), off by default |
| `python/cleanfish/config.py` | Settings as JSON (0600) in the Sailjail config directory |
| `python/cleanfish/licenses.py` | License texts for the licenses page |
| `qml/pages/Names.js` | Texts for the names of the library (states, warnings, …) |
| `translations/`, `tools/translations_de.py` | German; the texts are in the tool |
| `python/tests/` | Host tests with a simulated cloud |
| `python/vendor/` | Unpacked wheels, only changed by `tools/vendor.sh` |
| `third_party/python-dreame-client` | Own library as submodule |
| `rpm/cleanfish.spec`, `cleanfish.pro`, `cleanfish.desktop` | Package, Sailjail permissions |

Related projects of the user on this computer:
- `~/Softwareprojekte/DreameBib`: working copy of the library (GitHub
  `hkirn/python-dreame-client`, private; package `dreame_client`).
- `../MG4App`: **Wattfish**, the model for this app. Read it, never change it from
  here. Its `AGENTS.md`, section 6, describes many Sailfish pitfalls.

## 3. Rules
1. Never edit files in `third_party/python-dreame-client`. Change the library in its
   own repository, then move the submodule to the new commit.
2. QML never blocks: work runs through `Backend._submit`, results are events.
3. QML gets error *codes* and translates them (`errorText()`). Server texts are
   neither shown nor logged.
4. **Commands** are sent exactly once. Never repeat one after `NotConfirmedError`; the
   backend reads the status 3 s after every command, also after an error, and tries again
   if that fails (`Backend._follow`); QML blocks the buttons until then. A confirmed
   setting is put into the status at once (`Backend._send_once`, `field`).
   Which commands are possible is decided by the provider (`allowed_actions()` in
   `providers/dreame.py`, sent to QML as `status.actions`) and checked again by the
   backend. Settings (mode, suction, humidity) work the same way: `possible_choices()` →
   `status.choices`, sent with `Backend.change_setting`; blocked during a cleaning or pause
   and while CleanGenius or room settings replace them (`status.overridden`).
   States without a rule only allow locate: washing, emptying, draining and
   mapping need special commands that the library does not have.
5. A refused password must not be sent again automatically (account lock).
6. Every token renewal returns new tokens. They are saved at once (`on_session` of
   `DreameCloud` → `on_login` of the provider → `Backend._save`), in Sailfish Secrets
   only, never as plain text and never the password. Without Secrets the login counts
   until the app is closed and QML shows the error `not_saved`.
   At the start Secrets is read silently; only the button *Use saved login* may make the
   system ask for the device lock. Changing `COLLECTION` or `NAME` in `secretstore.py`
   forces a new login.
7. Refresh automatically only while the app is visible (15, 30 or 60 s, see the settings).
8. Only `providers/dreame.py` imports `dreame_client`. `tests/test_rules.py` checks this,
   the documentation of functions, the error texts and the version numbers.

## 4. Commands
```sh
# translations: add new German texts to DE in tools/translations_de.py, then
~/SailfishOS/bin/sfdk tools exec SailfishOS-5.1.0.11-i486 -- sh -c \
    "cd $PWD && lupdate -no-obsolete qml -ts translations/cleanfish-de.ts translations/cleanfish.ts"
python3 tools/translations_de.py   # reports missing and unused texts

git submodule update --init        # not --recursive: saves 140 MB nobody needs here

# host tests
~/Softwareprojekte/DreameBib/.venv/bin/python -m unittest discover -s python/tests

# RPM, only when the user asked for it (sfdk is in ~/SailfishOS/bin)
mkdir -p build-aarch64 && cd build-aarch64
sfdk -c target=SailfishOS-5.1.0.11-aarch64 build ..

./deploy.sh                        # the user runs it: asks for IP and passwords
python3 tools/make_icons.py        # icon, needs Pillow
tools/vendor.sh                    # downloads the pinned Python packages again
```

## 5. Facts about cloud and robot
- The cloud API is unofficial and can change. Normal Python TLS is sufficient.
- The cloud often answers `sendCommand` with code 80001 ("device offline") within 0.3 s
  although the robot works seconds later. According to the project node-dreame the robot may
  have carried out such a command; not verified here. No official documentation.
- Log over SSH: `~/.local/share/org.cleanfish/cleanfish/requests.log` of `defaultuser`.
- Access tokens are valid for 120 minutes; renewal without password works. Unknown:
  how long an unused refresh token stays valid.
- The official app stays logged in next to the library.
- The robot resets area and time to 0 a while after a cleaning.
- This robot reports no value for the mop pads.
- Confirmed on the real robot with the library: login, status, renewal, locate, start,
  pause, resume, dock, stop (2026-12-23 from the app: it stops where it is, dock works
  afterwards).
- The phone has Python 3.11. There is no `qmllint` on this computer, so QML errors
  only show up on the phone or in the emulator.
- **Emulator test without installing** (an installation needs the user's confirmation
  in the emulator): build for `SailfishOS-5.1.0.11-i486`, `sfdk emulator start`, copy the
  RPM over SSH (port 2223, key `~/SailfishOS/vmshare/ssh/private_keys/sdk`, user
  `defaultuser`), unpack it with `rpm2cpio | cpio -idm` in a test folder and run
  `QT_LOGGING_TO_CONSOLE=1 qmlscene …/qml/cleanfish.qml`. For pages behind the login use
  a copy with a fake cloud. Screenshots: `grabToImage()` in the copy; the display must be on
  (D-Bus call `com.nokia.mce.request.req_display_state_on`). This does not test Sailjail.

## 6. State and next steps
**Step 1, feasibility version 0.0.1:** login and status of the first robot, nothing
stored, no commands. Code written, host tests pass. RPM built.
In the emulator (Python 3.11.15) the UI, wrong login, status and logout were tested with
a fake cloud, plus a TLS connection to the real server. **Confirmed on the user's phone**
(2026-12-23, Python 3.11.17): login with the real account and status of the real robot.
GitHub: `hkirn/cleanfish`, private, created 2026-12-24.

1. ~~Test step 1 on the phone~~ done.
2. ~~Neutral core with a Dreame provider and a demo robot, with tests~~ done as 0.0.2:
   18 host tests, sequence with the demo robots checked in the emulator.
3. ~~UI: main page with start/continue, pause, stop, dock and locate; consumables, robot
   selection, about page, cover~~ done as 0.0.3, checked in the emulator with the demo
   robots. The user tested it on the phone (2026-12-23) and reported that everything works;
   including stop and dock on the real robot.
   While a command is pending (`app.pendingCommand`: until the next status after its
   confirmation) all buttons are blocked. The cover only offers pause and continue, never
   a new cleaning, to avoid accidental starts.
4. ~~Login in Sailfish Secrets, settings, license page, German translation~~ done as
   0.0.4. 32 host tests, among them the renewal with the real library against a simulated
   server. In the emulator with fake robots and a fake storage: login, restart, release,
   logout, missing Secrets, all new pages in German. The icon stays as it is.
   **Confirmed by the user on the phone** (2026-12-24): login kept in the real Sailfish
   Secrets after closing the app, release after a phone restart, opening the app more
   than two hours after the login (renewal) and again after that, logout.
5. ~~Version 0.1.0~~ done (2026-12-24): review, texts for all names of the library (checked by
   `test_rules.py`), a fix for *Use saved login* after a failed login with another account,
   READMEs and changelog. 35 host tests.
   **Confirmed by the user on the phone** (2026-12-24): update from 0.0.4 with the login
   kept, status, locate, cover.
6. Version 0.2.0: choice of cleaning mode and suction, library 0.4.0
   (the RPM tested first had 0.3.0; 0.4.0 adds the modes of other models, taken from the
   original project and not tested). 38 host tests, in the
   emulator with demo robots. With the library's `dreame-control`, the user set `sweeping`,
   `sweeping_and_mopping`, `quiet` and `standard` on the real robot and compared them with
   the Dreamehome app. **Confirmed by the user on the phone** (2026-12-24): changing the
   settings works, a real cleaning used the chosen `sweeping` and `turbo`. **Open:**
   the hint for CleanGenius with the real robot.
7. Version 0.3.0, library 0.5.0: the user reported long delays and once "No connection to the
   server" (2026-12-24); the server answered an unauthenticated request in 0.1 to 2.6 s.
   Added the request log (switch in the settings, as in Wattfish), the immediate display of
   confirmed settings, 8 s limit for reading, a new try one minute after a failed refresh.
   40 host tests; checked in the emulator with a slow simulated server that failed for a
   while. Installed on the phone; the log works there.
8. Version 0.3.1, library 0.5.1, after the log of the phone (2026-12-24, 28 requests):
   requests took 2.2 to 6 s, 6 were answered with code 80001, 1 timed out. After a confirmed
   pause the status could not be read, the app kept showing "Pause" for a minute, a second
   tap was refused with `not_allowed`. Now: 80001 is tried again when reading and is
   `not_confirmed` for commands, reading after a command is repeated, the log contains the
   state. 41 host tests; checked in the emulator with a simulated server that sent 80001.
   **Confirmed by the user on the phone** (2026-12-24): pause and continue during a real
   cleaning, each followed by the right state, tiles blocked meanwhile. In the log all
   finished refreshes succeeded although 80001 came several times. One "continue" was
   answered with 80001 and not carried out: the robot was still paused 22 s later.
9. Version 0.3.2: the page *Consumables* is called *Maintenance* ("Wartung", user's wish).
   In the code the name stays `consumables`, as in the library. A refresh needed two requests
   (22 values, 15 per request, about 5 s). Now library 0.6.0 reads the status alone (12
   values) and the consumables separately (`Backend._read_consumables`), after the first
   status and every 10 min, never while the status after a command is missing.
   **Confirmed by the user on the phone** (2026-12-24): a refresh takes 2.5 s, the values of
   the page match the Dreamehome app.
10. Version 0.3.3: three commands were answered with 80001 up to now, none was carried out.
   After `not_confirmed` the next status decides (`Backend._resolve_unclear`): `commandDone`
   or the error `not_arrived`. Still never repeated automatically. 43 host tests.
   Installed on the phone (2026-12-24): commands and states work, the error `not_arrived` has
   not occurred there yet. A real error of the robot (69, a mop has come off) was shown
   correctly, the Dreamehome app reported the same. After it was fixed at the robot the state
   changed from `error` to `returning` without a command of the app; the button "Station"
   after an error is not tested.
11. Version 0.3.4, library 0.6.1: no pycryptodome any more (archive in git, compiled by the
   spec). The library encrypts its one AES header in plain Python. The app now only contains
   Python and QML. The request log names errors of the robot.
   **Confirmed on the phone** (2026-12-24): the real cloud accepts the header; status, locate
   and mode work. A suction level answered with 80001 after 8.9 s was carried out according to
   the next status (no `not_arrived` in the log). So 80001 does not tell whether a command
   arrived; never repeat it automatically.
   Lifting the robot during a cleaning: it announces an error, but clears it itself when it is
   put down and then reports `paused` without an error. The button "Station" worked from there.
12. Version 0.4.0, library 0.7.0: mop humidity (tile, hidden in the mode "sweeping"), warnings
   shown as notes with "Done" (`clear_warning`), `CleanStationPage.qml` (`clean_station`).
   Tried with the real robot through `dreame-control`: humidity 5 set and read back (the answer
   was 80001 although it arrived), station cleaning, also while drying. It reports
   `station_cleaning` within seconds, later `idle`; the button on the robot and "To station" of
   version 0.3.4 (free as soon as it reports `idle`) both send it back. Afterwards
   warning 114 was gone without a command of ours, reason unknown.
   Checked in the emulator with the demo robot. **Open:** test on the
   phone; `clear_warning` was never tried.
13. Version 0.4.1: "Clean the washboard" moved from the pulley menu to `ConsumablesPage.qml`
   (user's wish). 0.4.0 was installed on the phone on 2026-12-24, results are still open.
14. Version 0.4.2 (user's wish): `CleanStationPage.qml` is a guide that stays open, with
   "Send out" and "To station". Use `ActionTile`/`CommandButton`, not Silica's `Button`: the
   user finds that it does not fit the design. 0.4.1 was installed on the phone.
   0.4.2 on the phone: sending out and "To station" work (`station_cleaning` lasts about 1.5 to
   2 minutes before `idle`), humidity "wet" (28.1=27) is accepted;
   the user confirmed that choosing the humidity works.
15. Version 0.4.3, library 0.7.1: dead end found by the user. The water tank ran empty at the
   start: `sweeping_and_mopping`, then `washing_paused`, station `paused`, first with error 107.
   The error disappeared after filling the tank, but the robot did not go on. "Start" now sends
   `continue_washing` (4.4 with "1,1") in this case; `RobotStatus.continues` tells QML that it is
   no new cleaning. Tried with the real robot through
   `dreame-control continue-washing`: accepted, 3 s later `sweeping_and_mopping`. "Stop" in this
   state was never tried.
   `washboardReady` in `cleanfish.qml` blocks the guide while the robot works (user's wish), but
   not while it stands outside for the cleaning. The user confirmed on the phone that it is
   blocked during a cleaning (2026-12-24).
   Similar and still blocked: `paused` while the station reports `returning_to_drain`.

16. Version 0.5.0, library 0.8.0: `MapPage.qml`. `Backend._read_map` runs outside the operation
   lock (it takes several seconds) and drops its result if the robot has changed. Provider method
   `map` → `core.models.RobotMap`: PNG with pixels as positions, colors in `providers/dreame.py`.
   The map is personal: only in memory. The library's drawing of the real home matched the
   Dreamehome app, also during a cleaning (user, 2026-12-24). The robot once answered without a
   map; the library asks up to three times, then the error is `no_map`.
   Checked in the emulator with the demo robot: page, `zoomTo()`, reloading, error text.
   **Open:** test on the phone, above all zooming with two fingers (not possible there).

17. Version 0.5.1 (user's wish): the map is on the main page (`MapCard.qml`, same drawing
   `MapDrawing.qml` as `MapPage.qml`). `updateMap()` in `cleanfish.qml` decides when it is loaded:
   first status, every minute during a cleaning, change of the state, 10 min after a failure.
   Checked in the emulator with the demo robot. **Confirmed by the user on the phone**
   (2026-12-24): the map appears at once, size and place of the card, zooming with two fingers,
   refreshing during a cleaning (a bit behind the robot, as expected), pause and continue.
18. Version 0.5.2: the user reported that the way is missing sometimes. The canvas is not the
   reason (emulator: growing map, map arriving while the page is covered). The way is optional in
   the map, so presumably the robot omits it. `DreameProvider._complete` then keeps the last one as
   long as the duration of the cleaning does not decrease; the log shows "map  0 lines, …".
   Refuted: later the way was missing again for a moment, but all 16 maps in the log of the phone
   contained it (30 to 40 lines). `_complete` was removed again.
19. Version 0.5.3: the reason is in the drawing on the phone. The old `Canvas` drew the way on its
   own, apart from the map; the gap never occurred in the emulator, so the exact cause is unknown.
   Now `providers/dreame.py` draws the way as a second PNG (`_draw_way`), and `MapDrawing.qml`
   loads a new map into a hidden `MapLayer.qml` and shows it when both pictures are complete.
   Do not use a `Canvas` or a single `Image` here: an `Image` is empty while it loads. Checked in
   the emulator frame by frame. On the phone the way of the last cleaning disappears 20 to 30 s
   after a new one has started (user, 2026-12-24), which fits `updateMap()`.
   After the return the map shows the robot in its station, the way stays visible until then
   (user). First impression on the phone: no gap. **Open:** the user keeps watching it.
20. Version 0.5.4 (user's wish, 2026-12-25): the map refreshes every 30 s during a cleaning, with
   its own timer because the status may be read only every 60 s, and at once when the app becomes
   visible again. `mapRequested = 0` means "with the next status": without a connection only the
   status fails then, and the map does not run into its pause of ten minutes. Checked in the
   emulator with the demo robot and a simulated change to the background. **Confirmed on the
   phone** (2026-12-25): the log shows a map every 30 s and right after returning to the app, no
   errors; pause, continue and locate worked. At the start of a cleaning maps have 0 lines.
21. Version 0.5.5 (user's wish, 2026-12-25): `AboutPage.qml` names the licenses directly and links
   to the list; dreame-vacuum by Tasshack has its own entry, made by the spec from the library's
   `licenses/`. **Confirmed by the user on the phone.**

Known gap: continuing after pausing a *return* needs a different command than start,
therefore pause is not offered while returning.

Next: tap rooms on the map to clean them, then a live map (perhaps by loading it regularly:
during a cleaning the complete map contained the current way). Later: live updates (MQTT);
they need work in the library first.
SailfishOS:Chum would need a public library repository.

RPM of 0.5.5 for aarch64 was built on 2026-12-25 (`build-aarch64/RPMS`, not in git).

## 7. Decisions
| Date | Decision | Reason |
|---|---|---|
| 2026-12-24 | The map is loaded only every 30 s during a cleaning (until 0.5.3 once a minute; changed by the user on 2026-12-25) | Limits the load on the cloud service. Each map makes the robot upload a file and needs three requests (request, address, file), besides the status every 15 to 60 s. The API is unofficial, its limits are unknown, and requests sometimes run into timeouts or code 80001. Being a bit behind the robot is accepted |
| 2026-12-24 | AES in plain Python in the library, no `python3-cryptography` | The package 3.3.2 of Sailfish OS 5.1 cannot be loaded: `undefined symbol: FIPS_mode` with OpenSSL 3 (tested in the emulator). The key of the header is public, so nothing has to be protected |
| 2026-12-24 | Request log can be switched on, off by default | User's wish, like Wattfish |
| 2026-12-23 | Name Cleanfish | User's choice; no valid mark found in the EU or Germany (TMview), US marks cover other goods |
| 2026-12-23 | Copy parts of Wattfish instead of sharing a library | Not worth it for two apps |
| 2026-12-23 | Library as unchanged submodule | One source, easy updates |
| 2026-12-23 | Provider decides the allowed commands | The rules depend on the manufacturer, UI and backend stay neutral |
| 2026-12-23 | One secret with user name, region and tokens; password never stored | One question of the system, tokens are enough to continue |
| 2026-12-23 | A new cleaning starts without delay by default | The delay is a setting |
| 2026-12-23 | Step 1 stores nothing | Secrets follow in step 4 |
