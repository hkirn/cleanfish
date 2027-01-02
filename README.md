# Cleanfish

*[Deutsche Fassung](README.de.md)*

Unofficial Sailfish OS app for Dreame robot vacuums, not affiliated with Dreame.

> **Use at your own risk.** Cleanfish uses an unofficial interface that Dreame can change or
> block at any time. The app controls a real device: make sure that nobody and nothing can be
> harmed before you start it from afar. There is no warranty, see the [license](LICENSE).

<p>
  <img src="screenshots/main.jpg" width="30%" alt="Main page during a cleaning">
  <img src="screenshots/map.jpg" width="30%" alt="Map with the names of the rooms">
  <img src="screenshots/maintenance.jpg" width="30%" alt="Maintenance">
</p>

What is new: [changelog](CHANGELOG.md).

## Features
- Status with battery, area, duration, mode, suction, mop humidity, mop station, errors and notes
- Start, pause, continue, stop, send to the station and locate
- Choose cleaning mode, suction and mop humidity
- Send the robot out of its station to clean the washboard, confirm the reminder for it
- Remaining life of brushes, filter and sensors, reset their counters
- Let the station empty the dust box and wash or dry the mops
- Choose how often the mops are washed during a cleaning
- Clean single rooms by tapping them on the map
- Map with rooms, station, robot and the way of the last cleaning
- History of the last cleanings with time, kind, area, duration, result and map
- Several robots in one account
- Cover with battery, state and pause or continue
- Demo robots to try the app without an account
- English and German

Not possible yet: cleaning zones, schedules.

## Requirements
- A phone with Sailfish OS and a 64-bit processor (aarch64). Tested on a Jolla Phone with
  Sailfish OS 5.2.
- A robot in the **Dreamehome** app and the e-mail address or phone number and password
  of that account. Tested with a Dreame L10s Ultra Gen 2 in the region Europe; other
  models are not tested. They may show wrong values or refuse commands; on some, the mode
  cannot be chosen. [Reports](#reporting-problems) about other models are welcome.
- An account that was created with Google or Apple may need a password first. Set it in the
  Dreamehome app.
- **Set up the robot with the original Dreamehome app first:** connect it to the Wi-Fi and add
  it to your account there. Cleanfish cannot do this, it only shows robots that are already in
  the account. The Dreamehome app is also needed for a new Wi-Fi, firmware updates and the names
  of the rooms.
- An internet connection. The app talks to the cloud, not directly to the robot.

## Installation
1. On the phone, allow *Settings → Untrusted software*.
2. Download the file `cleanfish-….aarch64.rpm` from the
   [releases](https://github.com/hkirn/cleanfish/releases) in the browser of the phone.
3. Tap the file in *Settings → Transfers* or in a file manager and confirm the installation.

Or with the developer mode in the terminal of the phone, in the folder of the file:

    devel-su pkcon install-local cleanfish-*.aarch64.rpm

Install a newer version the same way, the login and the settings are kept. The app does not look
for updates itself. You can also [build](#development) the package yourself.

## Usage
- **Log in:** Enter the account of the Dreamehome app and choose its region. Do not try a
  refused password too often, the server might lock the account.
- **Without an account:** Pull down on the login page and choose *Try with a demo robot*.
- **Buttons:** Only commands that fit the current state are active. *Start* cleans the whole
  home with the current settings of the robot. While the station washes the mops, only
  *Locate* is possible.
- **Mode, suction and mop humidity:** Tap the tile to choose another value for the next
  cleaning. This is only possible while the robot is neither cleaning nor paused. While
  CleanGenius or settings per room are on in the Dreamehome app, the robot ignores them; the
  app then tells you so.
  Choosing a suction level switches off the maximum suction.
- **Notes:** Reminders of the robot are no errors. *Done* confirms them. The note about the
  detergent has no button: it is shown until the robot reports enough detergent again.
- **Clean the washboard:** The page *Maintenance* leads to a guide that sends the robot out of
  its station and back again.
- **Parts:** *Reset* on the page *Maintenance* sets a counter back to 100 %. Do this only after you
  have replaced or cleaned the part, it cannot be undone. Not possible
  during a cleaning.
- **Station:** *Empty dust box*, *Wash mops* and *Dry mops* on the page *Maintenance* are possible
  while the robot is in its station and has nothing to do. Emptying is loud. The app waits up to
  20 seconds until the robot confirms that it has begun.
- **Washing the mops:** On the page *Maintenance* you choose whether the robot washes them after an
  area, a time or every room. This is not possible during a cleaning or with CleanGenius. For the
  mop humidity *Wet* at most 20 m² or 20 minutes are allowed.
- **Map:** Tap the small map on the main page to enlarge it. Two fingers or a double tap zoom.
  During a cleaning the map refreshes about every 30 seconds, otherwise when the state changes,
  when you return to the app or with *Reload the map*. So the robot on the map is a bit behind
  the real one. This is on purpose, to limit the load on the cloud: for every map the robot
  uploads a file and the app sends three requests, in addition to those for the status. Names
  and types of the rooms come from the Dreamehome app. Carpets, no-go zones and furniture are
  not shown.
- **Clean single rooms:** Open the large map, tap the rooms and choose *Clean*. Another tap takes a
  room back. The robot uses the current settings. This is possible while it has nothing to do and
  has saved a map with rooms. During the cleaning these rooms stay highlighted. *Pause*, *Continue* and *Stop* work as in a complete cleaning.
- **Rooms not reached:** If the robot could not get into a room, the app names it with the reason,
  e.g. a closed door, on the main page, on the map and in the history. The map
  shows this room hatched in red.
- **History:** Swipe left on the main page to see up to 30 finished cleanings, the newest first. Tap
  one to see its map. The list comes from the cloud, the robot is not asked. A new cleaning can
  appear some time after its end, in the Dreamehome app too. Older maps may no
  longer be available, and they show the rooms as they were divided and named then.
- **Refresh:** The app refreshes while it is visible, every 15, 30 or 60 seconds. After a
  failed refresh it tries again once a minute until it works.
- **Settings:** There you can also switch on a few seconds to cancel before a new cleaning.
- **Cover:** It can pause and continue, but never start a new cleaning.

## Login and privacy
- With *Stay logged in* the app stores the tokens of the login encrypted in Sailfish
  Secrets, but never the password. *Log out* deletes them.
- After a restart of the phone you have to release them once: tap *Use saved login*, then
  Sailfish OS asks for the device lock.
- The map is the floor plan of your home. The app loads it from the Dreame cloud and only keeps
  it in memory, not in files or the log.
- The settings are in `~/.config/org.cleanfish/cleanfish/settings.json`. They contain the id
  of the robot chosen last, but no login data.
- The app only connects to the servers of the Dreamehome cloud.
- If requests are slow or fail, *Settings → Record requests* writes a log. It contains the
  time, name, duration and result codes of every request and the state of the robot, but no
  login data, no names and no answers of the server. It stays on the phone until you copy or
  delete it.

## Problems
- **"The login has expired":** Log in again with your password.
- **"The Dreame server does not answer at the moment":** This is usually an outage of the cloud,
  the Dreamehome app then has problems too. The buttons on the robot still work.
- **"There is no robot vacuum in this account":** Set up the robot in the Dreamehome app first
  and log in with the same account and region.
- **"It is unclear whether the robot received the command":** The app never repeats a
  command by itself. Look at the robot before you try again.
- **Empty page or grey *Log in*:** Start the app over SSH on the phone with
  `sailfish-qml cleanfish` to see the error messages.
- While the robot returns to the station the app offers no pause, only *Stop*.

## Reporting problems
Please open an [issue](https://github.com/hkirn/cleanfish/issues). Helpful are:
- model and firmware of the robot and the version of Cleanfish, all on the page *About*
- the version of Sailfish OS and the region of the account
- what you did, what you expected and what the Dreamehome app shows
- the log of the requests, if you had switched it on

**Do not publish** passwords, tokens or your map, it is the floor plan of your home. Take
screenshots with a demo robot, or hide the map and the name of the robot.

Reports about robots that work are useful too, so far only one model is tested.

## Structure
| Path | Content |
|---|---|
| `qml/` | User interface (Silica) |
| `python/cleanfish/backend.py` | Bridge between QML and Python (PyOtherSide) |
| `python/cleanfish/core/` | Neutral model of robots, status and commands |
| `python/cleanfish/providers/` | Dreame cloud and simulated demo robots |
| `third_party/python-dreame-client` | Library as git submodule, used unchanged |
| `python/vendor/` | Python packages, fetched by `tools/vendor.sh` |
| `rpm/cleanfish.spec` | Package |

## Development
Fetch the submodule without `--recursive`, its own submodule is not needed:

    git submodule update --init

Tests with a simulated cloud:

    python3 -m unittest discover -s python/tests

Build and install with the Sailfish SDK:

    mkdir -p build-aarch64 && cd build-aarch64
    sfdk -c target=SailfishOS-5.1.0.11-aarch64 build ..
    ../deploy.sh

`deploy.sh` needs the developer mode and the remote connection of the phone. It asks for the IP
address and twice for the password of the developer mode.

## How it was made
The code was mostly written by Claude, an AI model by Anthropic. The developer tested it on a
phone with a real robot.

## License and credits
MIT, see [LICENSE](LICENSE). The licenses of the bundled packages are in
`python/vendor/LICENSES` and in the library.

The access to the cloud is based on
[dreame-vacuum](https://github.com/Tasshack/dreame-vacuum) by Tasshack (MIT). Thanks for the
work behind it!

"Dreame" and "Dreamehome" are names of their respective owners and are only used to describe
what this app works with.
