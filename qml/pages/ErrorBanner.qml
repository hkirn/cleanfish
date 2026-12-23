import QtQuick 2.6
import Sailfish.Silica 1.0

/* Shows app.errorMessage until it is closed or cleared. */
Item {
    anchors.horizontalCenter: parent ? parent.horizontalCenter : undefined
    width: parent ? parent.width - 2 * Theme.horizontalPageMargin : 0
    visible: app.errorMessage.length > 0
    height: visible ? Math.max(message.height, closeButton.height) + 2 * Theme.paddingMedium : 0

    Rectangle {
        anchors.fill: parent
        radius: Theme.paddingLarge
        color: Theme.rgba(Theme.errorColor, 0.15)
        border { width: 1; color: Theme.rgba(Theme.errorColor, 0.5) }
    }
    Label {
        id: message
        anchors {
            left: parent.left; leftMargin: Theme.paddingLarge
            right: closeButton.left
            verticalCenter: parent.verticalCenter
        }
        wrapMode: Text.Wrap
        font.pixelSize: Theme.fontSizeSmall
        color: Theme.errorColor
        text: app.errorMessage
    }
    IconButton {
        id: closeButton
        anchors { right: parent.right; verticalCenter: parent.verticalCenter }
        icon.source: "image://theme/icon-m-clear"
        onClicked: app.errorMessage = ""
    }
}
