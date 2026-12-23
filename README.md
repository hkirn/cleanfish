# Cleanfish

*[Deutsche Fassung](README.de.md)*

Unofficial Sailfish OS app for Dreame robot vacuums, not affiliated with Dreame.

**State: early version 0.0.3.** It logs in to the Dreamehome cloud, shows status and
consumables of your robots and can start, pause, stop, locate them and send them to
the station. *Start* cleans the whole home with the current settings of the robot.
Without an account, choose *Try with a demo robot* on the login page. It stores nothing: password and tokens only exist in memory while the app is running.

## Structure
| Path | Content |
|---|---|
| `qml/` | User interface (Silica) |
| `python/cleanfish/backend.py` | Bridge between QML and Python (PyOtherSide) |
| `python/cleanfish/core/` | Neutral model of robots, status and commands |
| `python/cleanfish/providers/` | Dreame cloud and simulated demo robots |
| `third_party/python-dreame-client` | Library as git submodule, used unchanged |
| `python/vendor/` | Python packages, fetched by `tools/vendor.sh` |
| `rpm/cleanfish.spec` | Package; compiles pycryptodome for the phone |

## Development
Fetch the submodule without `--recursive`, its own submodule is not needed:

    git submodule update --init

Tests with a simulated cloud (needs pycryptodome on the host):

    python3 -m unittest discover -s python/tests

Build and install with the Sailfish SDK:

    mkdir -p build-aarch64 && cd build-aarch64
    sfdk -c target=SailfishOS-5.1.0.11-aarch64 build ..
    ../deploy.sh

## License
MIT, see [LICENSE](LICENSE). The licenses of the bundled packages are in
`python/vendor/LICENSES` and in the library.
