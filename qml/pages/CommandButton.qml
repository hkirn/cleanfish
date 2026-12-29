import QtQuick 2.6
import Sailfish.Silica 1.0

/* Rounded button with icon and text that sends a command to the robot. */
BackgroundItem {
    id: button

    property string command         // see core.models.Command
    property alias text: label.text
    property alias iconSource: icon.source
    property var action: function() { app.request(command) }    // what a tap does
    readonly property bool pending: app.pendingCommand === command

    height: Theme.itemSizeLarge
    enabled: app.can(command)
    opacity: enabled || pending ? 1.0 : Theme.opacityLow
    _backgroundColor: "transparent"
    onClicked: action()

    Rectangle {
        anchors.fill: parent
        radius: Theme.paddingLarge
        color: Theme.rgba(Theme.highlightBackgroundColor, button.highlighted ? 0.5 : 0.25)
    }
    Column {
        anchors.centerIn: parent
        width: parent.width - 2 * Theme.paddingSmall
        Icon {
            id: icon
            anchors.horizontalCenter: parent.horizontalCenter
            visible: !button.pending
            highlighted: button.highlighted
        }
        Item {
            visible: button.pending
            width: parent.width
            height: icon.height
            BusyIndicator {
                anchors.centerIn: parent
                size: BusyIndicatorSize.Small
                running: button.pending
            }
        }
        Label {
            id: label
            width: parent.width
            horizontalAlignment: Text.AlignHCenter
            fontSizeMode: Text.HorizontalFit
            minimumPixelSize: Theme.fontSizeTiny
            font.pixelSize: Theme.fontSizeExtraSmall
            highlighted: button.highlighted
        }
    }
}
