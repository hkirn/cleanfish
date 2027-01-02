import QtQuick 2.6

/* The pictures of one map in MapDrawing. Its id is not "layer": every Item has such a property. */
Item {
    id: sheet

    property Item drawing
    property var content: ({})          // see core.models.RobotMap

    /** Make this layer the visible one if its pictures are loaded, also after an error. */
    function showIfReady() {
        if (!content.image || drawing.map !== content || drawing.shown === content) return
        if (rooms.status === Image.Loading || way.status === Image.Loading
                || hatching.status === Image.Loading) return
        for (var i = 0; i < marks.count; i++)
            if (!marks.itemAt(i) || marks.itemAt(i).status === Image.Loading) return
        drawing.shown = content
        drawing.front = sheet
    }

    anchors.fill: parent
    // not "visible", so that the graphics memory is already filled when it appears
    opacity: drawing.front === sheet ? 1 : 0

    Image {
        id: rooms
        anchors.fill: parent
        smooth: false
        cache: false
        source: sheet.content.image || ""
        onStatusChanged: sheet.showIfReady()
    }
    Image {
        id: hatching    // rooms that were not reached
        anchors.fill: parent
        visible: sheet.drawing.missed.length > 0
        cache: false
        source: sheet.content.hatching || ""
        onStatusChanged: sheet.showIfReady()
    }
    Repeater {
        id: marks       // highlighted rooms, above the hatching, below the way
        model: sheet.content.grid ? sheet.content.rooms : []
        Image {
            anchors.fill: parent
            visible: sheet.drawing.chosen.indexOf(modelData.id) >= 0
            smooth: false
            cache: false
            source: modelData.mark
            onStatusChanged: sheet.showIfReady()
        }
    }
    Image {
        id: way
        anchors.fill: parent
        cache: false
        source: sheet.content.way || ""
        onStatusChanged: sheet.showIfReady()
    }
}
