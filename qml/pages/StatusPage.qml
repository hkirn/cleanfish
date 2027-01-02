import QtQuick 2.6
import Sailfish.Silica 1.0
import "Names.js" as Names

/* Main page: status of the robot and commands. */
Page {
    id: page
    allowedOrientations: Orientation.All

    // The history is reached by swiping to the left.
    onStatusChanged: if (status === PageStatus.Active && !pageStack.nextPage(page))
                         pageStack.pushAttached(Qt.resolvedUrl("HistoryPage.qml"))

    readonly property var s: app.status
    readonly property bool known: s.state !== undefined
    readonly property string worn: known ? app.mostWorn() : ""
    readonly property int wornPercent: worn ? s.consumables[worn].percent : 100

    /**
     * Translate a cleaning mode.
     * @param {string} name  name of the library, may be missing
     * @returns {string} text for the tile and the choice
     */
    function modeText(name) { return Names.mode(name) || app.readable(name) }

    /**
     * Open the choice for a setting of the robot.
     * @param {string} setting  "mode", "suction" or "humidity"
     * @param {string} title  title of the page
     * @param {string} current  value the robot has now
     * @param {function} label  value -> translated text
     */
    function choose(setting, title, current, label) {
        pageStack.push(Qt.resolvedUrl("ChoicePage.qml"), {
            setting: setting, title: title, current: current || "",
            values: app.choices(setting), label: label
        })
    }

    SilicaFlickable {
        anchors.fill: parent
        contentHeight: column.height + Theme.paddingLarge

        PullDownMenu {
            MenuItem {
                text: qsTr("About")
                onClicked: pageStack.push(Qt.resolvedUrl("AboutPage.qml"))
            }
            MenuItem {
                text: qsTr("Settings")
                onClicked: pageStack.push(Qt.resolvedUrl("SettingsPage.qml"))
            }
            MenuItem {
                text: qsTr("Log out")
                onClicked: app.logout()
            }
            MenuItem {
                visible: app.robots.length > 1
                text: qsTr("Choose robot")
                onClicked: pageStack.push(Qt.resolvedUrl("RobotsPage.qml"))
            }
            MenuItem {
                text: qsTr("Refresh")
                onClicked: app.refresh()
            }
        }

        Column {
            id: column
            width: parent.width
            spacing: Theme.paddingLarge

            PageHeader {
                title: app.robot.name || ""
                description: app.statusTime ? qsTr("As of %1").arg(app.statusTime)
                             : app.robot.online === false ? qsTr("Offline")
                             : app.errorMessage ? "" : qsTr("Reading status…")
            }

            ErrorBanner { }

            Card {
                Label {
                    width: parent.width
                    wrapMode: Text.Wrap
                    font.pixelSize: Theme.fontSizeExtraLarge
                    font.family: Theme.fontFamilyHeading
                    color: Theme.highlightColor
                    text: app.readable(s.state)
                }
                Label {
                    visible: !!s.error
                    width: parent.width
                    wrapMode: Text.Wrap
                    color: s.warning ? Theme.primaryColor : Theme.errorColor
                    text: s.warning ? qsTr("Note: %1").arg(app.readable(s.error))
                          : qsTr("Error %1: %2").arg(s.error_code).arg(app.readable(s.error))
                }
                Row {
                    id: noteButtons
                    visible: (s.actions || []).indexOf("clear_warning") >= 0
                    width: parent.width
                    spacing: Theme.paddingMedium
                    readonly property bool washboard: s.error === "clean_mop_pad" && !!s.can_clean_station
                    readonly property real cell: washboard ? (width - spacing) / 2 : width
                    ActionTile {
                        visible: noteButtons.washboard
                        width: noteButtons.cell
                        enabled: app.washboardReady
                        text: qsTr("Clean")
                        onClicked: pageStack.push(Qt.resolvedUrl("CleanStationPage.qml"))
                    }
                    ActionTile {
                        width: noteButtons.cell
                        enabled: app.can("clear_warning")
                        text: qsTr("Done")
                        onClicked: app.run("clear_warning")
                    }
                }
                Label {
                    // apart from the error: both can be there, and it blocks nothing
                    visible: !!s.detergent_low
                    width: parent.width
                    wrapMode: Text.Wrap
                    text: qsTr("Note: %1").arg(qsTr("Detergent is almost empty"))
                }
                Label {
                    visible: app.missed.length > 0
                    width: parent.width
                    wrapMode: Text.Wrap
                    text: Names.missedRooms(app.missed, app.map.rooms)
                }
                BatteryBar {
                    width: parent.width
                    soc: s.battery
                }
                Item {
                    width: parent.width
                    height: batteryLabel.height
                    Label {
                        id: batteryLabel
                        font.pixelSize: Theme.fontSizeSmall
                        color: Theme.highlightColor
                        text: qsTr("Battery %1").arg(app.amount(s.battery, "%"))
                    }
                    Label {
                        anchors.right: parent.right
                        font.pixelSize: Theme.fontSizeSmall
                        color: Theme.secondaryHighlightColor
                        // not twice if the state says the same
                        text: page.known && s.charging !== s.state ? app.readable(s.charging) : ""
                    }
                }
            }

            MapCard {
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
            }

            Grid {
                id: buttons
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                columns: 4
                spacing: Theme.paddingMedium
                readonly property real cell: (width - 3 * spacing) / 4

                CommandButton {
                    // pause while cleaning, otherwise start
                    readonly property bool offersPause: app.pendingCommand
                        ? app.pendingCommand === "pause"
                        : (s.actions || []).indexOf("pause") >= 0
                    width: buttons.cell
                    command: offersPause ? "pause" : "start"
                    iconSource: offersPause ? "image://theme/icon-m-pause" : "image://theme/icon-m-play"
                    text: offersPause ? qsTr("Pause") : s.continues ? qsTr("Continue") : qsTr("Start")
                }
                CommandButton {
                    width: buttons.cell
                    command: "stop"
                    iconSource: "image://theme/icon-m-stop"
                    text: qsTr("Stop")
                }
                CommandButton {
                    width: buttons.cell
                    command: "dock"
                    iconSource: "image://theme/icon-m-home"
                    text: qsTr("To station")
                }
                CommandButton {
                    width: buttons.cell
                    command: "locate"
                    iconSource: "image://theme/icon-m-speaker-on"
                    text: qsTr("Locate")
                }
            }

            Grid {
                id: tiles
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                columns: 2
                spacing: Theme.paddingMedium
                readonly property real cell: (width - spacing) / 2

                ValueTile {
                    width: tiles.cell
                    label: qsTr("Area")
                    value: app.amount(s.cleaned_area, "m²")
                }
                ValueTile {
                    width: tiles.cell
                    label: qsTr("Duration")
                    value: app.amount(s.cleaning_time, "min")
                }
                ValueTile {
                    width: tiles.cell
                    label: qsTr("Mode")
                    value: page.modeText(s.cleaning_mode)
                    changeable: app.choices("mode").length > 0
                    pending: app.pendingCommand === "mode"
                    onClicked: page.choose("mode", label, s.cleaning_mode, page.modeText)
                }
                ValueTile {
                    width: tiles.cell
                    label: qsTr("Suction")
                    value: app.readable(s.suction)
                    changeable: app.choices("suction").length > 0
                    pending: app.pendingCommand === "suction"
                    onClicked: page.choose("suction", label, s.suction, app.readable)
                }
                ValueTile {
                    // without meaning if the robot does not mop
                    visible: !!s.humidity && s.cleaning_mode !== "sweeping"
                    width: tiles.cell
                    label: qsTr("Mop humidity")
                    // the exact value if it was set in the Dreamehome app
                    value: app.readable(s.humidity) + (s.wetness ? " (" + s.wetness + ")" : "")
                    changeable: app.choices("humidity").length > 0
                    pending: app.pendingCommand === "humidity"
                    onClicked: page.choose("humidity", label, s.humidity, app.readable)
                }
            }

            Label {
                visible: !!s.overridden
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                wrapMode: Text.Wrap
                font.pixelSize: Theme.fontSizeExtraSmall
                color: Theme.secondaryHighlightColor
                text: s.overridden === "cleangenius"
                      ? qsTr("CleanGenius is on in the Dreamehome app. The robot then chooses mode, " +
                             "suction and mop humidity itself.")
                      : qsTr("Settings per room are on in the Dreamehome app. The robot uses them " +
                             "instead of mode, suction and mop humidity.")
            }

            Column {
                width: parent.width
                DetailItem {
                    visible: !!s.station
                    label: qsTr("Mop station")
                    value: app.readable(s.station)
                }
                LinkItem {
                    visible: page.worn !== "" || !!s.can_clean_station
                    warning: page.wornPercent <= 10
                    text: page.worn === "" ? qsTr("Maintenance")
                          : qsTr("Maintenance: %1 %2 %").arg(app.readable(page.worn)).arg(page.wornPercent)
                    onClicked: pageStack.push(Qt.resolvedUrl("MaintenancePage.qml"))
                }
            }
        }
        VerticalScrollDecorator { }
    }
}
