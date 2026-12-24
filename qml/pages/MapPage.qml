import QtQuick 2.6
import Sailfish.Silica 1.0

/* Map with rooms, way, station and robot. Two fingers or a double tap zoom, one finger moves. */
Page {
    id: page
    allowedOrientations: Orientation.All
    // two fingers must not leave the page
    backNavigation: !pinchArea.pinch.active

    readonly property var map: app.map
    readonly property bool known: map.width !== undefined

    Component.onCompleted: app.loadMap()

    PageHeader {
        id: header
        title: qsTr("Map")
        description: app.mapLoading ? qsTr("Loading the map…")
                     : app.mapTime ? qsTr("As of %1").arg(app.mapTime) : ""
    }

    SilicaFlickable {
        id: view
        anchors {
            top: header.bottom
            left: parent.left; right: parent.right
            bottom: footer.top; bottomMargin: Theme.paddingMedium
        }
        clip: true
        contentWidth: Math.max(width, drawing.width)
        contentHeight: Math.max(height, drawing.height)

        property real zoom: 1.0
        readonly property real maxZoom: 6.0
        // screen pixels per map pixel; the whole map is visible with zoom 1
        readonly property real fit: page.known
            ? Math.min((width - 2 * Theme.paddingMedium) / page.map.width, height / page.map.height) : 1
        readonly property real factor: fit * zoom

        /**
         * Zoom so that the place under the finger stays there.
         * @param {real} value  new zoom, is limited
         * @param {real} x  place in the content
         * @param {real} y  place in the content
         */
        function zoomTo(value, x, y) {
            var place = Qt.point((x - drawing.x) / factor, (y - drawing.y) / factor)
            var finger = Qt.point(x - contentX, y - contentY)
            zoom = Math.max(1.0, Math.min(maxZoom, value))
            contentX = limit(drawing.x + place.x * factor - finger.x, contentWidth - width)
            contentY = limit(drawing.y + place.y * factor - finger.y, contentHeight - height)
        }

        /**
         * Keep a position inside the content.
         * @param {real} value  wanted position
         * @param {real} most  largest position
         * @returns {real} position from 0 to most
         */
        function limit(value, most) { return Math.max(0, Math.min(most, value)) }

        PinchArea {
            id: pinchArea
            property real startZoom: 1.0
            width: view.contentWidth
            height: view.contentHeight
            enabled: page.known
            onPinchStarted: startZoom = view.zoom
            onPinchUpdated: view.zoomTo(startZoom * pinch.scale, pinch.center.x, pinch.center.y)

            MouseArea {
                anchors.fill: parent
                onDoubleClicked: view.zoomTo(view.zoom > 1.0 ? 1.0 : 3.0, mouse.x, mouse.y)
            }

            MapDrawing {
                id: drawing
                map: page.map
                factor: view.factor
                x: Math.max(0, (view.contentWidth - width) / 2)
                y: Math.max(0, (view.contentHeight - height) / 2)

            }
        }
    }

    BusyIndicator {
        anchors.centerIn: view
        size: BusyIndicatorSize.Large
        running: app.mapLoading && !page.known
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
