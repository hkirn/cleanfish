import QtQuick 2.6
import Sailfish.Silica 1.0

/* Status of the robot, read only. */
Page {
    id: page
    allowedOrientations: Orientation.All

    readonly property var s: app.status
    readonly property var parts: s.consumables ? Object.keys(s.consumables) : []

    SilicaFlickable {
        anchors.fill: parent
        contentHeight: column.height + Theme.paddingLarge

        PullDownMenu {
            busy: app.busy
            MenuItem {
                text: qsTr("Log out")
                onClicked: app.logout()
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
                title: app.vacuum.name || ""
                description: app.vacuum.online === false ? qsTr("Offline")
                             : app.statusTime ? qsTr("As of %1").arg(app.statusTime)
                             : qsTr("Reading status…")
            }

            Label {
                visible: text.length > 0
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                wrapMode: Text.Wrap
                color: Theme.errorColor
                text: app.errorMessage
            }

            Card {
                title: app.readable(s.state)
                value: app.amount(s.battery, "%")
                BatteryBar {
                    width: parent.width
                    soc: s.battery
                }
                Label {
                    visible: !!s.error
                    width: parent.width
                    wrapMode: Text.Wrap
                    color: Theme.errorColor
                    text: qsTr("Error %1: %2").arg(s.error_code).arg(app.readable(s.error))
                }
            }

            Grid {
                id: grid
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                columns: 2
                spacing: Theme.paddingMedium
                readonly property real tileWidth: (width - spacing) / 2

                ValueTile {
                    width: grid.tileWidth
                    label: qsTr("Area")
                    value: app.amount(s.cleaned_area, "m²")
                }
                ValueTile {
                    width: grid.tileWidth
                    label: qsTr("Duration")
                    value: app.amount(s.cleaning_time, "min")
                }
                ValueTile {
                    width: grid.tileWidth
                    label: qsTr("Mode")
                    value: app.readable(s.cleaning_mode)
                }
                ValueTile {
                    width: grid.tileWidth
                    label: qsTr("Suction")
                    value: app.readable(s.suction)
                }
                ValueTile {
                    width: grid.tileWidth
                    label: qsTr("Mop station")
                    value: app.readable(s.station)
                }
                ValueTile {
                    width: grid.tileWidth
                    label: qsTr("Charging")
                    value: app.readable(s.charging)
                }
            }

            SectionHeader {
                visible: page.parts.length > 0
                text: qsTr("Consumables")
            }
            Column {
                width: parent.width
                Repeater {
                    model: page.parts
                    DetailItem {
                        label: app.readable(modelData)
                        value: app.amount(s.consumables[modelData].percent, "%") + " · "
                               + app.amount(s.consumables[modelData].hours, "h")
                    }
                }
            }

            SectionHeader { text: qsTr("Technical details") }
            Column {
                width: parent.width
                DetailItem { label: qsTr("Model"); value: app.vacuum.model || "–" }
                DetailItem { label: qsTr("Firmware"); value: app.vacuum.firmware || "–" }
                DetailItem { label: "Cleanfish"; value: app.versions.app || "–" }
                DetailItem { label: "dreame_client"; value: app.versions.library || "–" }
                DetailItem { label: "Python"; value: app.versions.python || "–" }
            }
        }
        VerticalScrollDecorator { }
    }
}
