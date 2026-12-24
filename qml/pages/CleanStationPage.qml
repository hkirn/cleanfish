import QtQuick 2.6
import Sailfish.Silica 1.0

/* Explains the cleaning of the washboard before the robot leaves its station. */
Dialog {
    id: dialog
    allowedOrientations: Orientation.All
    canAccept: app.can("clean_station")
    // the main page shows the state and errors, also if the maintenance page is in between
    acceptDestination: pageStack.find(function(p) { return p.objectName === "status" })
    acceptDestinationAction: PageStackAction.Pop
    onAccepted: app.run("clean_station")

    Column {
        width: parent.width
        spacing: Theme.paddingLarge

        DialogHeader { title: qsTr("Clean the washboard"); acceptText: qsTr("Start") }
        Label {
            x: Theme.horizontalPageMargin
            width: parent.width - 2 * x
            wrapMode: Text.Wrap
            color: Theme.highlightColor
            text: qsTr("The robot leaves its station, so that you can reach the washboard. Keep " +
                       "the space in front of the station free.")
        }
        Label {
            x: Theme.horizontalPageMargin
            width: parent.width - 2 * x
            wrapMode: Text.Wrap
            color: Theme.secondaryHighlightColor
            text: qsTr("When you have finished, send it back with 'To station' or with the button " +
                       "on the robot.")
        }
    }
}
