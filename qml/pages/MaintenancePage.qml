import QtQuick 2.6
import Sailfish.Silica 1.0
import "Names.js" as Names

/* Parts that have to be replaced or cleaned, tasks of the station and settings for them. */
Page {
    id: page
    allowedOrientations: Orientation.All

    readonly property var s: app.status
    readonly property var parts: s.consumables || ({})
    // a new list only when the names change, not with every status
    readonly property string names: Object.keys(parts).join(",")
    readonly property bool hasStation: !!s.station

    /** Read what the station can do, as long as the page is shown. */
    function readStation() {
        if (status === PageStatus.Active && hasStation) app.readStation()
    }

    onStatusChanged: readStation()
    Connections {
        target: app
        onStatusTimeChanged: page.readStation()
    }

    SilicaFlickable {
        anchors.fill: parent
        contentHeight: column.height + Theme.paddingLarge

        Column {
            id: column
            width: parent.width
            spacing: Theme.paddingLarge

            PageHeader { title: qsTr("Maintenance") }

            ErrorBanner { }

            SectionHeader {
                visible: page.names !== ""
                text: qsTr("Parts")
            }

            Repeater {
                model: page.names ? page.names.split(",") : []

                Card {
                    id: card
                    readonly property var part: page.parts[modelData] || ({})
                    readonly property bool low: part.percent !== undefined && part.percent !== null
                                                && part.percent <= 10
                    title: app.readable(modelData)
                    value: app.amount(part.percent, "%")
                    BatteryBar {
                        width: parent.width
                        soc: part.percent
                        low: card.low
                    }
                    Item {
                        width: parent.width
                        height: resetTile.height
                        Label {
                            anchors {
                                left: parent.left
                                right: resetTile.left; rightMargin: Theme.paddingMedium
                                verticalCenter: parent.verticalCenter
                            }
                            wrapMode: Text.Wrap
                            font.pixelSize: Theme.fontSizeExtraSmall
                            color: Theme.secondaryHighlightColor
                            text: qsTr("%1 of operation left").arg(app.amount(part.hours, "h"))
                        }
                        ActionTile {
                            id: resetTile
                            readonly property bool pending: app.pendingCommand === "reset_" + modelData
                            anchors.right: parent.right
                            width: parent.width * 0.4
                            height: Theme.itemSizeExtraSmall
                            enabled: app.pendingCommand === "" && !!s.can_reset && part.percent !== 100
                            text: pending ? "" : qsTr("Reset")
                            onClicked: pageStack.push(Qt.resolvedUrl("ResetDialog.qml"), { part: modelData })
                            BusyIndicator {
                                anchors.centerIn: parent
                                size: BusyIndicatorSize.ExtraSmall
                                running: resetTile.pending
                            }
                        }
                    }
                }
            }

            SectionHeader {
                visible: page.hasStation || !!s.can_clean_station
                text: qsTr("Station")
            }

            Label {
                visible: page.hasStation
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                wrapMode: Text.Wrap
                font.pixelSize: Theme.fontSizeSmall
                color: Theme.highlightColor
                text: qsTr("Mop station: %1").arg(app.readable(s.station))
            }

            Row {
                id: buttons
                visible: page.hasStation
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                spacing: Theme.paddingMedium
                readonly property real cell: (width - 2 * spacing) / 3

                /**
                 * Tell whether the station can do something now.
                 * @param {string} task  see core.models.STATION_TASKS
                 * @returns {bool} true if it can be sent
                 */
                function can(task) {
                    return app.pendingCommand === "" && app.stationTasks.indexOf(task) >= 0
                }

                CommandButton {
                    width: buttons.cell
                    command: "station_empty"
                    enabled: buttons.can("empty")
                    action: function() { app.runStationTask("empty") }
                    iconSource: "image://theme/icon-m-delete"
                    text: qsTr("Empty dust box")
                }
                CommandButton {
                    width: buttons.cell
                    command: "station_wash"
                    enabled: buttons.can("wash")
                    action: function() { app.runStationTask("wash") }
                    iconSource: "image://theme/icon-m-refresh"
                    text: qsTr("Wash mops")
                }
                CommandButton {
                    // stop while drying, otherwise start
                    readonly property string task: app.pendingCommand === "station_dry" ? "dry"
                        : app.pendingCommand === "station_stop_drying" || s.station === "drying"
                        ? "stop_drying" : "dry"
                    width: buttons.cell
                    command: "station_" + task
                    enabled: buttons.can(task)
                    action: function() { app.runStationTask(task) }
                    iconSource: task === "dry" ? "image://theme/icon-m-play" : "image://theme/icon-m-stop"
                    text: task === "dry" ? qsTr("Dry mops") : qsTr("Stop drying")
                }
            }

            Label {
                visible: page.hasStation
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                wrapMode: Text.Wrap
                font.pixelSize: Theme.fontSizeExtraSmall
                color: Theme.secondaryHighlightColor
                text: qsTr("Possible while the robot is in its station and has nothing to do. " +
                           "Emptying the dust box is loud.")
            }

            Column {
                visible: !!s.can_clean_station
                width: parent.width
                ActionTile {
                    x: Theme.horizontalPageMargin
                    width: parent.width - 2 * x
                    opensPage: true
                    enabled: app.washboardReady
                    text: qsTr("Clean the washboard")
                    onClicked: pageStack.push(Qt.resolvedUrl("CleanStationPage.qml"))
                }
                Label {
                    visible: !app.washboardReady && !page.hasStation
                    x: Theme.horizontalPageMargin
                    width: parent.width - 2 * x
                    topPadding: Theme.paddingSmall
                    wrapMode: Text.Wrap
                    font.pixelSize: Theme.fontSizeExtraSmall
                    color: Theme.secondaryHighlightColor
                    text: qsTr("Possible while the robot is in its station and has nothing to do.")
                }
            }

            SectionHeader {
                visible: washingTile.visible
                text: qsTr("Settings")
            }

            ValueTile {
                id: washingTile
                visible: !!s.washing
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                label: qsTr("Wash the mops during a cleaning")
                value: Names.washing(s.washing)
                changeable: app.choices("washing").length > 0
                pending: app.pendingCommand === "washing"
                onClicked: pageStack.push(Qt.resolvedUrl("ChoicePage.qml"), {
                    setting: "washing", title: qsTr("Wash the mops"), current: s.washing,
                    values: app.choices("washing"), label: Names.washing
                })
            }

            Label {
                visible: washingTile.visible
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                wrapMode: Text.Wrap
                font.pixelSize: Theme.fontSizeExtraSmall
                color: Theme.secondaryHighlightColor
                text: s.overridden === "cleangenius"
                      ? qsTr("CleanGenius is on in the Dreamehome app. The robot then decides itself " +
                             "when it washes the mops.")
                      : qsTr("Cannot be changed during a cleaning. Wet mops have to be washed more often.")
            }
        }
        VerticalScrollDecorator { }
    }
}
