import QtQuick 2.6
import Sailfish.Silica 1.0

/* Licenses of the app and the libraries in the package. */
Page {
    id: page
    allowedOrientations: Orientation.All

    property var items: []      // see licenses.py

    Component.onCompleted: app.licenses(function(result) { items = result })

    SilicaListView {
        anchors.fill: parent
        model: page.items
        header: PageHeader { title: qsTr("Licenses") }

        delegate: BackgroundItem {
            id: item
            height: Theme.itemSizeMedium
            onClicked: pageStack.push(Qt.resolvedUrl("LicenseTextPage.qml"), { item: modelData })

            Column {
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                anchors.verticalCenter: parent.verticalCenter
                Label {
                    width: parent.width
                    truncationMode: TruncationMode.Fade
                    highlighted: item.highlighted
                    text: modelData.name + "  " + modelData.version
                }
                Label {
                    width: parent.width
                    truncationMode: TruncationMode.Fade
                    font.pixelSize: Theme.fontSizeExtraSmall
                    color: item.highlighted ? Theme.secondaryHighlightColor : Theme.secondaryColor
                    text: modelData.license
                }
            }
        }
        VerticalScrollDecorator { }
    }
}
