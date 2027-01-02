import QtQuick 2.6
import Sailfish.Silica 1.0
import "Names.js" as Names

/* The last cleanings, attached to the main page. Tapping one shows its details and map. */
Page {
    id: page
    allowedOrientations: Orientation.All

    // the page exists before it is visible; only then the list is worth a request
    onStatusChanged: if (status === PageStatus.Active) app.updateHistory(true)

    Connections {
        target: page.status === PageStatus.Active ? app : null
        onApplicationActiveChanged: app.updateHistory(true)
        onStatusChanged: app.updateHistory(false)
    }

    SilicaListView {
        id: list
        anchors.fill: parent
        model: app.history

        PullDownMenu {
            busy: app.historyLoading
            MenuItem {
                text: qsTr("Refresh")
                enabled: !app.historyLoading
                onClicked: app.loadHistory()
            }
        }

        header: Column {
            width: list.width
            PageHeader {
                title: qsTr("Cleanings")
                description: app.historyLoading ? qsTr("Loading…") : ""
            }
            Label {
                visible: app.historyError.length > 0
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                bottomPadding: Theme.paddingLarge
                wrapMode: Text.Wrap
                font.pixelSize: Theme.fontSizeSmall
                color: Theme.errorColor
                text: app.historyError
            }
        }

        delegate: BackgroundItem {
            id: item
            readonly property bool completed: modelData.result === "completed"

            width: list.width
            height: texts.height + 2 * Theme.paddingMedium
            onClicked: pageStack.push(Qt.resolvedUrl("CleaningPage.qml"), { cleaning: modelData })

            Column {
                id: texts
                anchors {
                    left: parent.left; leftMargin: Theme.horizontalPageMargin
                    right: arrow.left; rightMargin: Theme.paddingMedium
                    verticalCenter: parent.verticalCenter
                }
                Label {
                    width: parent.width
                    truncationMode: TruncationMode.Fade
                    color: item.highlighted ? Theme.highlightColor : Theme.primaryColor
                    text: Names.startTime(modelData.start)
                }
                Label {
                    width: parent.width
                    truncationMode: TruncationMode.Fade
                    font.pixelSize: Theme.fontSizeSmall
                    color: item.highlighted ? Theme.secondaryHighlightColor : Theme.secondaryColor
                    text: [Names.cleaningKind(modelData.kind), app.amount(modelData.area, "m²"),
                           app.amount(modelData.minutes, "min")].join(" · ")
                }
                Label {
                    visible: !item.completed && !!modelData.result
                    width: parent.width
                    truncationMode: TruncationMode.Fade
                    font.pixelSize: Theme.fontSizeSmall
                    color: modelData.result === "manually_ended" ? Theme.secondaryHighlightColor
                                                                 : Theme.errorColor
                    text: Names.cleaningResult(modelData.result)
                          + (modelData.reason ? ": " + Names.interruptReason(modelData.reason) : "")
                }
                Label {
                    // names would need the map of that time, they are on the next page
                    visible: text.length > 0
                    width: parent.width
                    truncationMode: TruncationMode.Fade
                    font.pixelSize: Theme.fontSizeSmall
                    color: item.highlighted ? Theme.secondaryHighlightColor : Theme.primaryColor
                    text: Names.missedRooms(modelData.missed)
                }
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

        BusyIndicator {
            parent: list
            anchors.centerIn: parent
            size: BusyIndicatorSize.Large
            running: app.historyLoading && list.count === 0
        }
        ViewPlaceholder {
            enabled: list.count === 0 && app.historyTime > 0 && !app.historyLoading
                     && app.historyError.length === 0
            text: qsTr("No cleanings recorded")
        }
        VerticalScrollDecorator { }
    }
}
