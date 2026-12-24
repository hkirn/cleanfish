import QtQuick 2.6
import Sailfish.Silica 1.0

/* Row with a text and an arrow that opens a page. */
BackgroundItem {
    id: item

    property alias text: label.text
    property bool warning: false        // shows the text in the error color

    Label {
        id: label
        anchors {
            left: parent.left; leftMargin: Theme.horizontalPageMargin
            right: arrow.left; verticalCenter: parent.verticalCenter
        }
        truncationMode: TruncationMode.Fade
        color: item.warning ? Theme.errorColor
               : item.highlighted ? Theme.highlightColor : Theme.primaryColor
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
