import QtQuick 2.6
import Sailfish.Silica 1.0
import "Names.js" as Names

/* Main page: status of the robot and commands. */
Page {
    id: page
    allowedOrientations: Orientation.All

    readonly property var s: app.status
    readonly property bool known: s.state !== undefined
    readonly property string worn: known ? app.mostWorn() : ""
    readonly property int wornPercent: worn ? s.consumables[worn].percent : 100
    // "start" continues a paused cleaning
    readonly property bool paused: s.state === "paused"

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
                    color: Theme.errorColor
                    text: qsTr("Error %1: %2").arg(s.error_code).arg(app.readable(s.error))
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
                    text: offersPause ? qsTr("Pause") : page.paused ? qsTr("Continue") : qsTr("Start")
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
                    value: Names.mode(s.cleaning_mode) || app.readable(s.cleaning_mode)
                }
                ValueTile {
                    width: tiles.cell
                    label: qsTr("Suction")
                    value: app.readable(s.suction)
                }
            }

            Column {
                width: parent.width
                DetailItem {
                    visible: !!s.station
                    label: qsTr("Mop station")
                    value: app.readable(s.station)
                }
                BackgroundItem {
                    visible: page.worn !== ""
                    onClicked: pageStack.push(Qt.resolvedUrl("ConsumablesPage.qml"))
                    Label {
                        anchors {
                            left: parent.left; leftMargin: Theme.horizontalPageMargin
                            right: arrow.left; verticalCenter: parent.verticalCenter
                        }
                        truncationMode: TruncationMode.Fade
                        color: page.wornPercent <= 10 ? Theme.errorColor
                               : parent.highlighted ? Theme.highlightColor : Theme.primaryColor
                        text: qsTr("Consumables: %1 %2 %").arg(app.readable(page.worn)).arg(page.wornPercent)
                    }
                    Icon {
                        id: arrow
                        anchors {
                            right: parent.right; rightMargin: Theme.horizontalPageMargin
                            verticalCenter: parent.verticalCenter
                        }
                        source: "image://theme/icon-m-right"
                    }
                }
            }
        }
        VerticalScrollDecorator { }
    }
}
