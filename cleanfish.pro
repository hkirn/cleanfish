# Cleanfish - QML (Silica) UI + Python backend via PyOtherSide.
# Launched by sailfish-qml, so no C++ sources are needed.

TARGET = cleanfish

CONFIG += sailfishapp_qml

SAILFISHAPP_ICONS = 86x86 108x108 128x128 172x172

DISTFILES += \
    qml/cleanfish.qml \
    qml/cover/CoverPage.qml \
    qml/pages/*.qml \
    qml/pages/Names.js \
    translations/*.ts \
    rpm/cleanfish.spec \
    cleanfish.desktop

# Python backend + vendored libraries (pycryptodome is added by the spec)
python.files = python/cleanfish python/vendor
python.path = /usr/share/$${TARGET}/python
INSTALLS += python

# Own library from the git submodule, unchanged
client.files = third_party/python-dreame-client/src/dreame_client
client.path = /usr/share/$${TARGET}/python/vendor
INSTALLS += client

CONFIG += sailfishapp_i18n
TRANSLATIONS += translations/cleanfish-de.ts
