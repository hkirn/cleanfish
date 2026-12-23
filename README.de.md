# Cleanfish

*[English version](README.md)*

Inoffizielle Sailfish-OS-App für Dreame-Saugroboter, nicht mit Dreame verbunden.

**Stand: Machbarkeitsversion 0.0.1.** Sie meldet sich an der Dreamehome-Cloud an und
zeigt den Status des ersten Roboters im Konto. Sie sendet keine Befehle und speichert
nichts: Passwort und Tokens liegen nur im Arbeitsspeicher, solange die App läuft.

## Aufbau
| Pfad | Inhalt |
|---|---|
| `qml/` | Oberfläche (Silica) |
| `python/cleanfish/backend.py` | Brücke zwischen QML und Bibliothek (PyOtherSide) |
| `third_party/python-dreame-client` | Bibliothek als Git-Submodul, unverändert benutzt |
| `python/vendor/` | Python-Pakete, geholt mit `tools/vendor.sh` |
| `rpm/cleanfish.spec` | Paket; übersetzt pycryptodome für das Telefon |

## Entwicklung
Das Submodul ohne `--recursive` holen, sein eigenes Submodul wird nicht gebraucht:

    git submodule update --init

Tests mit simulierter Cloud (braucht pycryptodome auf dem Rechner):

    python3 python/tests/test_backend.py

Bauen und installieren mit dem Sailfish-SDK:

    mkdir -p build-aarch64 && cd build-aarch64
    sfdk -c target=SailfishOS-5.1.0.11-aarch64 build ..
    ../deploy.sh

## Lizenz
MIT, siehe [LICENSE](LICENSE). Die Lizenzen der mitgelieferten Pakete liegen in
`python/vendor/LICENSES` und in der Bibliothek.
