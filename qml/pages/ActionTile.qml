import QtQuick 2.6
import Sailfish.Silica 1.0

/* Rounded button with a text, in the style of CommandButton. */
BackgroundItem {
    id: tile

    property alias text: label.text
    property bool opensPage: false      // shows an arrow

    height: Theme.itemSizeSmall
    opacity: enabled ? 1.0 : Theme.opacityLow
    _backgroundColor: "transparent"

    Rectangle {
        anchors.fill: parent
        radius: Theme.paddingLarge
        color: Theme.rgba(Theme.highlightBackgroundColor, tile.highlighted ? 0.5 : 0.25)
    }
    Label {
        id: label
        anchors {
            left: parent.left; leftMargin: Theme.paddingLarge
            right: tile.opensPage ? arrow.left : parent.right
            rightMargin: tile.opensPage ? Theme.paddingSmall : Theme.paddingLarge
            verticalCenter: parent.verticalCenter
        }
        horizontalAlignment: tile.opensPage ? Text.AlignLeft : Text.AlignHCenter
        fontSizeMode: Text.HorizontalFit
        minimumPixelSize: Theme.fontSizeTiny
        font.pixelSize: Theme.fontSizeSmall
        highlighted: tile.highlighted
    }
    Icon {
        id: arrow
        visible: tile.opensPage
        anchors { right: parent.right; rightMargin: Theme.paddingMedium; verticalCenter: parent.verticalCenter }
        source: "image://theme/icon-m-right"
        highlighted: tile.highlighted
    }
}
