# Changelog

## 0.7.0 – not released yet

- Clean single rooms: tap them on the large map
- The map page tells when a cleaning is running; the map highlights the rooms that are cleaned
- Main page, map and history name the rooms the robot did not reach and why, e.g. a closed
  door; the map shows these rooms hatched

## 0.6.0 – 2027-01-01

- The page *Maintenance* is divided into parts, station and settings
- Empty the dust box, wash the mops, start and stop drying them
- Set the counter of a part back after it was replaced or cleaned
- Choose how often the mops are washed during a cleaning: by area, by time or after every room
- Swiping left on the main page shows the last cleanings with time, kind, area, duration and
  result; tapping one shows its map
- The main page tells when the detergent of the station is almost empty
- The app tells a Dreame server that does not answer from a missing connection
- Fix: a reminder without meaning for the robot could hide an error

## 0.5.7 – 2026-12-26

- Fix: the list of licenses showed no text for Cleanfish itself

## 0.5.6 – 2026-12-26

- The login page and the page *About* say that the app is used at your own risk
- The app says that the robot has to be set up in the Dreamehome app first, on the login page and
  if the account contains no robot

## 0.5.5 – 2026-12-25

- The page *About* names the licenses directly, before they were only in its pulley menu
- The original project dreame-vacuum by Tasshack has its own entry in the list of licenses

## 0.5.4 – 2026-12-25

- The map refreshes every 30 seconds during a cleaning, before it was once a minute
- The map refreshes at once when the app becomes visible again

## 0.5.3 – 2026-12-24

- Fix: the way of the robot was missing for a moment after the map had been refreshed. Map and way
  now appear together

## 0.5.2 – 2026-12-24

- The way of the robot stays visible if the robot sends a map without it during a cleaning
- The request log contains the number of lines of the way

## 0.5.1 – 2026-12-24

- The main page shows the map; tapping it opens the large one. While the app is visible, the map
  is loaded at the start, about once a minute during a cleaning and after a change of the state

## 0.5.0 – 2026-12-24

- Map with rooms, walls, station, robot and the way of the last cleaning; zoom with two fingers
  or a double tap. It is loaded when the page is opened and with "Reload the map"
- Library python-dreame-client 0.8.0

## 0.4.3 – 2026-12-24

- Fix: after an interrupted washing of the mops, e.g. by an empty water tank, all buttons were
  blocked. "Continue" and "Stop" are possible now
- "Clean the washboard" is blocked while the robot is working
- Library python-dreame-client 0.7.1

## 0.4.2 – 2026-12-24

- "Clean the washboard" opens a page that explains the steps and sends the robot out and back
- Its buttons match the rest of the app

## 0.4.1 – 2026-12-24

- "Clean the washboard" is a button on the page "Maintenance" instead of a menu item

## 0.4.0 – 2026-12-24

- Mop humidity can be chosen
- Reminders of the robot are shown as notes instead of errors and can be confirmed
- "Clean the washboard" lets the robot leave its station
- Library python-dreame-client 0.7.0

## 0.3.4 – 2026-12-24

- pycryptodome is not needed any more: smaller package without compiled code
- The request log also shows number and name of an error of the robot
- Library python-dreame-client 0.6.1

## 0.3.3 – 2026-12-24

- If a command got no answer, the status read afterwards decides: either the message
  disappears or the app says that the command did not reach the robot

## 0.3.2 – 2026-12-24

- *Consumables* is now called *Maintenance*: the sensors are only cleaned, not replaced
- A refresh takes about half the time: the values for the maintenance are read separately,
  after the first status and then every 10 minutes
- Library python-dreame-client 0.6.0

## 0.3.1 – 2026-12-24

- "Device offline" answers of the server (code 80001), which are often wrong, are tried again
  when reading; for commands the app says that the result is unclear
- If the status cannot be read after a command, the app tries again after 5 to 10 s, and the
  buttons stay blocked until then
- The request log also contains the state of the robot
- Library python-dreame-client 0.5.1

## 0.3.0 – 2026-12-24

- *Settings → Record requests* writes duration and result of every request to a log that can
  be shown, copied and deleted; off by default, without login data and names
- A changed mode or suction is shown as soon as the robot has confirmed it
- Reading gives up after 8 s instead of 15 s per attempt
- After a failed refresh the app tries again every minute
- Library python-dreame-client 0.5.0

## 0.2.0 – 2026-12-24

- Choose cleaning mode and suction by tapping their tiles
- Hint if CleanGenius or settings per room replace them; the maximum suction is shown
- The mode can also be chosen on other models with a known format; not tested with them
- Library python-dreame-client 0.4.0

## 0.1.0 – 2026-12-24

First complete version.

- All states and errors known to the library have English and German texts
- Fixed: after a failed login with another account, *Use saved login* could continue with
  that account
- Documentation of installation, usage and privacy

## 0.0.4 – 2026-12-23

- *Stay logged in* with Sailfish Secrets, the password is never stored
- Settings, licenses and German translation

## 0.0.3 – 2026-12-23

- Command buttons, consumables, robot selection, about page and cover actions

## 0.0.2 – 2026-12-23

- Neutral core with a provider for Dreame and simulated demo robots

## 0.0.1 – 2026-12-23

- Login and status of the first robot
