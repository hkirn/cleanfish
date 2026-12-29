import QtQuick 2.6
import Sailfish.Silica 1.0

/* Asks before the counter of a part is set back, because that cannot be undone. */
Dialog {
    id: dialog
    allowedOrientations: Orientation.All

    property string part        // name from app.status.consumables

    onAccepted: app.resetPart(part)

    Column {
        width: parent.width
        spacing: Theme.paddingLarge

        DialogHeader {
            title: app.readable(dialog.part)
            acceptText: qsTr("Reset")
        }
        Label {
            x: Theme.horizontalPageMargin
            width: parent.width - 2 * x
            wrapMode: Text.Wrap
            color: Theme.highlightColor
            text: dialog.part === "sensors"
                  ? qsTr("Have you cleaned the sensors? Then the counter can start again at 100 %.")
                  : qsTr("Have you replaced this part? Then the counter can start again at 100 %.")
        }
        Label {
            x: Theme.horizontalPageMargin
            width: parent.width - 2 * x
            wrapMode: Text.Wrap
            font.pixelSize: Theme.fontSizeSmall
            color: Theme.secondaryHighlightColor
            text: qsTr("This cannot be undone.")
        }
    }
}
