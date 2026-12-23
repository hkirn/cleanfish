import QtQuick 2.6
import Sailfish.Silica 1.0

/* Choice between the robots of the account. */
Page {
    allowedOrientations: Orientation.All

    SilicaListView {
        anchors.fill: parent
        header: PageHeader { title: qsTr("Choose robot") }
        model: app.robots

        delegate: BackgroundItem {
            id: item
            readonly property bool current: modelData.id === app.robot.id
            height: Theme.itemSizeMedium
            onClicked: {
                if (!current) app.selectRobot(modelData.id)
                pageStack.pop()
            }
            Column {
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                anchors.verticalCenter: parent.verticalCenter
                Label {
                    width: parent.width
                    truncationMode: TruncationMode.Fade
                    highlighted: current || item.highlighted
                    text: modelData.name
                }
                Label {
                    width: parent.width
                    truncationMode: TruncationMode.Fade
                    font.pixelSize: Theme.fontSizeExtraSmall
                    color: Theme.secondaryColor
                    text: modelData.online === false ? qsTr("Offline") : modelData.model
                }
            }
        }
        VerticalScrollDecorator { }
    }
}
