import QtQuick 2.6
import Sailfish.Silica 1.0

/* Guides through the cleaning of the washboard: send the robot out, clean, call it back. */
Page {
    id: page
    allowedOrientations: Orientation.All

    readonly property var actions: app.status.actions || []
    readonly property bool canLeave: actions.indexOf("clean_station") >= 0
    readonly property bool canReturn: actions.indexOf("dock") >= 0
    readonly property bool leaving: app.status.state === "station_cleaning"

    SilicaFlickable {
        anchors.fill: parent
        contentHeight: column.height + Theme.paddingLarge

        Column {
            id: column
            width: parent.width
            spacing: Theme.paddingLarge

            PageHeader { title: qsTr("Clean the washboard") }

            ErrorBanner { }

            Card {
                Label {
                    width: parent.width
                    wrapMode: Text.Wrap
                    font.pixelSize: Theme.fontSizeSmall
                    color: Theme.highlightColor
                    text: qsTr("The station washes the mops on the washboard. Dirt and dirty water " +
                               "remain there and begin to smell after a while.")
                }
                Label {
                    width: parent.width
                    wrapMode: Text.Wrap
                    font.pixelSize: Theme.fontSizeSmall
                    color: Theme.secondaryHighlightColor
                    text: qsTr("Robot: %1").arg(app.readable(app.status.state))
                }
            }

            Card {
                title: qsTr("1. Send the robot out")
                Label {
                    width: parent.width
                    wrapMode: Text.Wrap
                    font.pixelSize: Theme.fontSizeSmall
                    color: Theme.highlightColor
                    text: qsTr("The robot leaves its station, so that you can reach the washboard. " +
                               "Keep the space in front of the station free.")
                }
                CommandButton {
                    width: parent.width
                    command: "clean_station"
                    iconSource: "image://theme/icon-m-play"
                    text: qsTr("Send out")
                }
                Label {
                    visible: !page.canLeave && !page.canReturn && !page.leaving
                    width: parent.width
                    wrapMode: Text.Wrap
                    font.pixelSize: Theme.fontSizeExtraSmall
                    color: Theme.secondaryHighlightColor
                    text: qsTr("Possible while the robot is in its station and has nothing to do.")
                }
            }

            Card {
                title: qsTr("2. Clean")
                Label {
                    width: parent.width
                    wrapMode: Text.Wrap
                    font.pixelSize: Theme.fontSizeSmall
                    color: Theme.highlightColor
                    text: qsTr("Wait until the robot stands still. Then clean the washboard and the " +
                               "area below it as described in the manual of your robot. Put " +
                               "everything back in place.")
                }
            }

            Card {
                title: qsTr("3. Send the robot back")
                Label {
                    width: parent.width
                    wrapMode: Text.Wrap
                    font.pixelSize: Theme.fontSizeSmall
                    color: Theme.highlightColor
                    text: qsTr("Make sure that the way is free. The button on the robot works, too.")
                }
                CommandButton {
                    width: parent.width
                    command: "dock"
                    iconSource: "image://theme/icon-m-home"
                    text: qsTr("To station")
                }
                Label {
                    visible: page.leaving
                    width: parent.width
                    wrapMode: Text.Wrap
                    font.pixelSize: Theme.fontSizeExtraSmall
                    color: Theme.secondaryHighlightColor
                    text: qsTr("Possible as soon as the robot has finished driving out.")
                }
            }
        }
        VerticalScrollDecorator { }
    }
}
