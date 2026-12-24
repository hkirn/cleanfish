import QtQuick 2.6

/* The pictures of one map in MapDrawing. */
Item {
    id: layer

    property Item drawing
    property var content: ({})          // see core.models.RobotMap

    /** Make this layer the visible one if its pictures are loaded, also after an error. */
    function showIfReady() {
        if (!content.image || drawing.map !== content || drawing.shown === content) return
        if (rooms.status === Image.Loading || way.status === Image.Loading) return
        drawing.shown = content
        drawing.front = layer
    }

    anchors.fill: parent
    // not "visible", so that the graphics memory is already filled when it appears
    opacity: drawing.front === layer ? 1 : 0

    Image {
        id: rooms
        anchors.fill: parent
        smooth: false
        cache: false
        source: layer.content.image || ""
        onStatusChanged: layer.showIfReady()
    }
    Image {
        id: way
        anchors.fill: parent
        cache: false
        source: layer.content.way || ""
        onStatusChanged: layer.showIfReady()
    }
}
