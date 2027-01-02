# AGENTS.md – guide for AI coding agents

Context, rules and decisions for agents working on **Cleanfish** that the code
alone does not tell. Read it before changing anything and keep it up to date:
update [State](#6-state-and-next-steps) and [Decisions](#7-decisions) with your work.

## 1. Working rules
- Code, comments, commit messages and this file are in **English**. UI source strings are
  English (`qsTr`), German is the first translation.
- `README.md` and `README.de.md` have the same content: change both together. Changes that
  users notice also go to `CHANGELOG.md`; the version is in `python/cleanfish/__init__.py`
  and `rpm/cleanfish.spec`.
- No commit, push or publishing without the explicit OK of the maintainer.
- Say clearly what was only tested on the host. Only a human triggers commands that reach a
  real robot.
- Never ask for passwords, print or log them or tokens.
- Never put personal data (e-mail, robot name, device id, MAC, maps) into files, logs or
  screenshots of the repository. Exception: the pictures in `screenshots/`, chosen and approved
  by the maintainer.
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

The library has its own repository, `hkirn/python-dreame-client` (package `dreame_client`).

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
   backend. Settings (mode, suction, humidity, washing) work the same way: `possible_choices()` →
   `status.choices`, sent with `Backend.change_setting`; blocked during a cleaning or pause
   and while CleanGenius or room settings replace them (`status.overridden`).
   States without a rule only allow locate: washing, emptying, draining and
   mapping need special commands that the library does not have.
   *Tasks of the station* (`STATION_TASKS`) need a request of their own to know what is possible.
   Only the maintenance page asks for it (`readStation()`), and `Backend._run_task` asks again
   right before it sends one. It then waits until the robot reports the beginning; without that
   the error is `not_started`, also if the answer to the command was missing.
   *Single rooms* (`Backend.clean_rooms`, `status.can_clean_rooms`): only ids of the last map the
   provider has read, and only if the robot has saved that map (`VacuumMap.saved`).
   *Resetting a counter* cannot be undone: always ask before (`ResetDialog.qml`);
   blocked while the robot works or is paused (`status.can_reset`).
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
python3 -m unittest discover -s python/tests

# RPM (sfdk is in the bin folder of the Sailfish SDK)
mkdir -p build-aarch64 && cd build-aarch64
# without no-fix-version sfdk names the package after the last tag, e.g. 0.5.7+master…
sfdk -c target=SailfishOS-5.1.0.11-aarch64 -c no-fix-version build ..

./deploy.sh                        # run by a human: asks for IP and passwords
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
- After a command the robot reports its old state for some seconds. The value of the station
  changes earlier than the state; emptying the dust box changes neither, it has its own value.
- The robot resets area and time to 0 a while after a cleaning.
- This robot reports no value for the mop pads.
- Low detergent is no error: only the value 27.4 changes to 2. This robot reports no level in %.
- Confirmed on the real robot with the library: login, status, renewal, locate, start,
  pause, resume, dock, stop (2026-12-23 from the app: it stops where it is, dock works
  afterwards).
- The phone has Python 3.11. Without `qmllint`, QML errors
  only show up on the phone or in the emulator.
- **Emulator test without installing** (an installation needs the user's confirmation
  in the emulator): build for `SailfishOS-5.1.0.11-i486`, `sfdk emulator start`, copy the
  RPM over SSH (port 2223, key `~/SailfishOS/vmshare/ssh/private_keys/sdk`, user
  `defaultuser`), unpack it with `rpm2cpio | cpio -idm` in a test folder and run
  `QT_LOGGING_TO_CONSOLE=1 qmlscene …/qml/cleanfish.qml`. For pages behind the login use
  a copy with a fake cloud. Screenshots: `grabToImage()` in the copy; the display must be on
  (D-Bus call `com.nokia.mce.request.req_display_state_on`). This does not test Sailjail.

**Publishing**
- First as RPM in the GitHub releases, tag `vX.Y.Z` on the commit with that version.
- SailfishOS:Chum is prepared, not submitted. Its data is the last paragraph of `%description`,
  only with `%_chum`: valid YAML without empty lines. `AIRating: V` = mostly written by AI.
- Chum's service `tar_git` packs the tag with all submodules, also the nested dreame-vacuum
  (archive of about 22 MB), but without `rpm/`. So the spec uses `$SRC`. The version comes from
  the tag. Both repositories have to be public first.

## 6. State and next steps
Tested on a Jolla Phone (Sailfish OS 5.2, aarch64) with a Dreame L10s Ultra Gen 2
(`dreame.vacuum.r2469x`, region `eu`): login and its renewal, Sailfish Secrets, status, all
buttons, mode, suction, humidity, the guide for the washboard, maintenance, map, cover, log.
Everything else was only checked with a simulated cloud or the demo robots.

**Never tried with a real robot:** confirming a note (`clear_warning`), the hint for CleanGenius,
the error `not_arrived`, "Stop" while the washing of the mops is interrupted, "Station" while an
error is still reported, other models and regions.

The tasks of the station and the frequency of the mop washing (0.6.0) were confirmed on the phone too.

**Known gaps**
- Continuing after pausing a *return* needs a different command than start, therefore pause is
  not offered while returning.
- `paused` while the station reports `returning_to_drain`: all buttons but locate are blocked.

**Lessons**
- Map: `MapDrawing.qml` loads a new map into a hidden `MapLayer.qml` and shows it when both
  pictures (rooms and way) are complete. A `Canvas` for the way or a single `Image` left the way
  or the map empty for a moment.
- `updateMap()` in `cleanfish.qml` decides when the map is loaded: with the first status, every
  30 s during a cleaning, after a change of the state, when the app becomes visible again, and
  10 minutes after a failure. `mapRequested = 0` means "with the next status".
- `Backend._read_aside` (map, history, maps of old cleanings) runs outside the operation lock, because it can take seconds, and drops
  its result if another robot was selected meanwhile.
- `HistoryPage.qml` is attached to the main page (`pushAttached`). The main page attaches
  it when it becomes active, unless it is still there. It loads the list only while
  it is visible (`updateHistory()`): when it is opened or the app comes back, if the list is older
  than a minute, and after every change of the state. The robot records a cleaning some time after
  its end; on 2026-12-30 it was missing in the official app too while the mops were drying. The names of the map files stay in the provider, QML only gets
  `Cleaning.has_map`.
- Choosing rooms: `RobotMap.grid` tells QML which room is under the finger, `marks` are pictures
  that highlight one room. Old maps of the history have neither.
- `RobotMap.active` is only valid while `status.task` is "rooms": the robot keeps the rooms of the
  last cleaning in its map. `app.activeRooms` takes the sent rooms until such a map has arrived.
- `missed` (rooms not reached) comes from the history entry and from the map. The list of the history
  only counts them, because names belong to the map of that time. Reason 0 is unknown and ignored.
- `MapView.qml` is the map with zoom, used by the map page and by `CleaningPage.qml`.
- After an interrupted washing of the mops, e.g. by an empty water tank, "Start" has to send
  `continue_washing` (`RobotStatus.continues`).
- Sailjail hides `/usr/share/licenses` and everything else outside `/usr/share/cleanfish`. Files
  the app reads have to be in its own folder; neither host tests nor the emulator test show this.
- For new buttons use `ActionTile` or `CommandButton`, not Silica's `Button`.

The history of the cleanings (0.6.0) was confirmed on the phone: swiping, list compared with the
official app, old maps with the way, zoom.

**Next** (order decided by the maintainer on 2026-12-30)
1. 0.6.0: released on 2027-01-01. Still to check when it occurs: the note about the detergent on the
   phone. A new cleaning can take a while to reach the history of the cloud.
2. 0.7.0: released on 2027-01-02. Cleaning single rooms, the note about a running cleaning and the
   hatched rooms that were not reached were confirmed on the phone. Next: cleaning zones.
3. 0.8.0: small settings together: how often the dust box is emptied, drying time, do not disturb,
   volume, CleanGenius, automatic adding of detergent (property 4.37; this robot reports 1 = on).
4. Then decide whether live data (MQTT) and notifications are worth it.

Left out on purpose: editing schedules (format unknown), changing the saved map (a mistake could
damage it), setting up a robot.

## 7. Decisions
| Date | Decision | Reason |
|---|---|---|
| 2026-12-24 | The map is loaded only every 30 s during a cleaning | Limits the load on the cloud service. Each map makes the robot upload a file and needs three requests (request, address, file), besides the status every 15 to 60 s. The API is unofficial, its limits are unknown, and requests sometimes run into timeouts or code 80001. Being a bit behind the robot is accepted |
| 2026-12-24 | AES in plain Python in the library, no `python3-cryptography` | The package 3.3.2 of Sailfish OS 5.1 cannot be loaded: `undefined symbol: FIPS_mode` with OpenSSL 3 (tested in the emulator). The key of the header is public, so nothing has to be protected |
| 2026-12-24 | Request log can be switched on, off by default | Helps to find slow or failing requests |
| 2026-12-23 | Copy parts of the app Wattfish instead of sharing a library | Not worth it for two apps |
| 2026-12-23 | Library as unchanged submodule | One source, easy updates |
| 2026-12-23 | Provider decides the allowed commands | The rules depend on the manufacturer, UI and backend stay neutral |
| 2026-12-23 | One secret with user name, region and tokens; password never stored | One question of the system, tokens are enough to continue |
| 2026-12-23 | A new cleaning starts without delay by default | The delay is a setting |
