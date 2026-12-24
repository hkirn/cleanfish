import QtQuick 2.6
import Sailfish.Silica 1.0

/* The last lines of the request log, see python/cleanfish/requestlog.py. */
Page {
    id: page
    allowedOrientations: Orientation.All

    property var log: ({ path: "", size: 0, text: "" })

    /**
     * Show the log from its end; callback of the backend calls.
     * @param {Object} result  see requestlog.content()
     */
    function show(result) {
        log = result
        view.scrollToBottom()
    }

    Component.onCompleted: app.requestLog(show)

    SilicaFlickable {
        id: view
        anchors.fill: parent
        contentHeight: column.height + Theme.paddingLarge

        PullDownMenu {
            MenuItem {
                text: qsTr("Delete")
                enabled: page.log.size > 0
                onClicked: Remorse.popupAction(page, qsTr("Deleting the log"),
                                               function() { app.clearRequestLog(page.show) })
            }
            MenuItem {
                text: qsTr("Update")
                onClicked: app.requestLog(page.show)
            }
            MenuItem {
                text: qsTr("Copy")
                enabled: page.log.text.length > 0
                onClicked: Clipboard.text = page.log.text
            }
        }

        Column {
            id: column
            width: parent.width

            PageHeader { title: qsTr("Request log") }

            Label {
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                wrapMode: Text.Wrap
                textFormat: Text.PlainText
                font.pixelSize: Theme.fontSizeExtraSmall
                color: Theme.highlightColor
                text: page.log.text
            }
        }

        ViewPlaceholder {
            enabled: page.log.text.length === 0
            text: qsTr("The log is empty")
        }
        VerticalScrollDecorator { }
    }
}
