import QtQuick 2.6
import Sailfish.Silica 1.0

/* Settings of the app; every change is stored at once. */
Page {
    id: page
    allowedOrientations: Orientation.All

    readonly property var intervals: [15, 30, 60]

    SilicaFlickable {
        anchors.fill: parent
        contentHeight: column.height + Theme.paddingLarge

        Column {
            id: column
            width: parent.width

            PageHeader { title: qsTr("Settings") }

            ComboBox {
                label: qsTr("Refresh automatically")
                description: qsTr("Only while the app is visible")
                currentIndex: Math.max(0, page.intervals.indexOf(app.settings.interval))
                menu: ContextMenu {
                    Repeater {
                        model: page.intervals
                        MenuItem {
                            text: qsTr("every %1 seconds").arg(modelData)
                            onClicked: app.setSetting("interval", modelData)
                        }
                    }
                }
            }

            TextSwitch {
                automaticCheck: false
                checked: app.settings.confirm_start === true
                text: qsTr("Time to cancel before starting")
                description: qsTr("A new cleaning of the whole home only starts after a few " +
                                  "seconds. Continuing a paused one is not delayed.")
                onClicked: app.setSetting("confirm_start", !checked)
            }

            SectionHeader { text: qsTr("Troubleshooting") }

            TextSwitch {
                automaticCheck: false
                checked: app.settings.request_log === true
                text: qsTr("Record requests")
                description: qsTr("Writes duration and result of every request and the state of " +
                                  "the robot to a file in the private folder of the app. It " +
                                  "contains no login data and no names.")
                onClicked: app.setSetting("request_log", !checked)
            }
            Button {
                anchors.horizontalCenter: parent.horizontalCenter
                text: qsTr("Show log")
                onClicked: pageStack.push(Qt.resolvedUrl("LogPage.qml"))
            }
        }
        VerticalScrollDecorator { }
    }
}
