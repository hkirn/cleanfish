# Cleanfish

*[Deutsche Fassung](README.de.md)*

Unofficial Sailfish OS app for Dreame robot vacuums, not affiliated with Dreame.

**State: feasibility version 0.0.1.** It logs in to the Dreamehome cloud and shows
the status of the first robot of the account. It sends no commands and stores
nothing: password and tokens only exist in memory while the app is running.

## Structure
| Path | Content |
|---|---|
| `qml/` | User interface (Silica) |
| `python/cleanfish/backend.py` | Bridge between QML and the library (PyOtherSide) |
| `third_party/python-dreame-client` | Library as git submodule, used unchanged |
| `python/vendor/` | Python packages, fetched by `tools/vendor.sh` |
| `rpm/cleanfish.spec` | Package; compiles pycryptodome for the phone |

## Development
Fetch the submodule without `--recursive`, its own submodule is not needed:

    git submodule update --init

Tests with a simulated cloud (needs pycryptodome on the host):

    python3 python/tests/test_backend.py

Build and install with the Sailfish SDK:

    mkdir -p build-aarch64 && cd build-aarch64
    sfdk -c target=SailfishOS-5.1.0.11-aarch64 build ..
    ../deploy.sh

## License
MIT, see [LICENSE](LICENSE). The licenses of the bundled packages are in
`python/vendor/LICENSES` and in the library.
