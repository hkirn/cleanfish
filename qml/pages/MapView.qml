import QtQuick 2.6
import Sailfish.Silica 1.0

/* A map to look at closely. Two fingers or a double tap zoom, one finger moves. */
SilicaFlickable {
    id: view

    property alias map: drawing.map         // see core.models.RobotMap
    property alias chosen: drawing.chosen   // ids of highlighted rooms
    property alias missed: drawing.missed   // rooms that were not reached
    property bool loading: false            // shows an indicator while there is no map
    readonly property bool known: drawing.known
    readonly property bool pinching: pinchArea.pinch.active

    signal roomTapped(int room)             // only for maps with a grid

    clip: true
    contentWidth: Math.max(width, drawing.width)
    contentHeight: Math.max(height, drawing.height)

    property real zoom: 1.0
    readonly property real maxZoom: 6.0
    // screen pixels per map pixel; the whole map is visible with zoom 1
    readonly property real fit: known
        ? Math.min((width - 2 * Theme.paddingMedium) / drawing.shown.width,
                   height / drawing.shown.height) : 1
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

    /**
     * Report the room under the finger.
     * @param {real} x  place in the content
     * @param {real} y  place in the content
     */
    function tap(x, y) {
        var column = Math.floor((x - drawing.x) / factor), row = Math.floor((y - drawing.y) / factor)
        var shown = drawing.shown
        if (!shown.grid || column < 0 || row < 0 || column >= shown.width || row >= shown.height) return
        var room = shown.grid.charCodeAt(row * shown.width + column) - 256
        if (room > 0) roomTapped(room)
    }

    PinchArea {
        id: pinchArea
        property real startZoom: 1.0
        width: view.contentWidth
        height: view.contentHeight
        enabled: view.known
        onPinchStarted: startZoom = view.zoom
        onPinchUpdated: view.zoomTo(startZoom * pinch.scale, pinch.center.x, pinch.center.y)

        MouseArea {
            anchors.fill: parent
            onClicked: view.tap(mouse.x, mouse.y)
            onDoubleClicked: {
                view.tap(mouse.x, mouse.y)      // takes back the first tap
                view.zoomTo(view.zoom > 1.0 ? 1.0 : 3.0, mouse.x, mouse.y)
            }
        }

        MapDrawing {
            id: drawing
            factor: view.factor
            x: Math.max(0, (view.contentWidth - width) / 2)
            y: Math.max(0, (view.contentHeight - height) / 2)
        }
    }

    BusyIndicator {
        parent: view        // not in the content that moves
        anchors.centerIn: parent
        size: BusyIndicatorSize.Large
        running: view.loading && !view.known
    }
}
