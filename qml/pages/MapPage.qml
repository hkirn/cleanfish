import QtQuick 2.6
import Sailfish.Silica 1.0

/* Map with rooms, way, station and robot. Two fingers or a double tap zoom, one finger moves. */
Page {
    id: page
    allowedOrientations: Orientation.All
    // two fingers must not leave the page
    backNavigation: !view.pinching

    Component.onCompleted: app.loadMap()

    PageHeader {
        id: header
        title: qsTr("Map")
        description: app.mapLoading ? qsTr("Loading the map…")
                     : app.mapTime ? qsTr("As of %1").arg(app.mapTime) : ""
    }

    MapView {
        id: view
        anchors {
            top: header.bottom
            left: parent.left; right: parent.right
            bottom: footer.top; bottomMargin: Theme.paddingMedium
        }
        map: app.map
        loading: app.mapLoading
    }

    Column {
        id: footer
        anchors { bottom: parent.bottom; bottomMargin: Theme.paddingLarge }
        width: parent.width
        spacing: Theme.paddingMedium

        Label {
            visible: app.mapError.length > 0
            x: Theme.horizontalPageMargin
            width: parent.width - 2 * x
            wrapMode: Text.Wrap
            font.pixelSize: Theme.fontSizeSmall
            color: Theme.errorColor
            text: app.mapError
        }
        ActionTile {
            x: Theme.horizontalPageMargin
            width: parent.width - 2 * x
            enabled: !app.mapLoading
            text: qsTr("Reload the map")
            onClicked: app.loadMap()
        }
    }
}
