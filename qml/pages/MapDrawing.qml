import QtQuick 2.6
import Sailfish.Silica 1.0
import "Names.js" as Names

/* Rooms, walls, way, station and robot of a map. Its size follows from the factor. */
Item {
    id: drawing

    property var map: ({})              // see core.models.RobotMap
    property real factor: 1             // screen pixels per map pixel
    property bool labels: true          // show the names of the rooms
    property var chosen: []             // ids of the rooms to highlight
    readonly property bool known: shown.width !== undefined

    visible: known
    width: known ? shown.width * factor : 0
    height: known ? shown.height * factor : 0

    // Pictures load in the background and an Image is empty meanwhile. So a new map is loaded
    // into the hidden layer and shown when both of its pictures are complete.
    onMapChanged: {
        if (!map.image) { shown = ({}); front = null; return }
        var layer = front === first ? second : first
        layer.content = map
        layer.showIfReady()
    }
    Component.onCompleted: if (map.image) mapChanged()

    property var shown: ({})            // the visible map, perhaps still the one before
    property Item front: null           // its layer

    MapLayer { id: first; drawing: drawing }
    MapLayer { id: second; drawing: drawing }

    Repeater {
        model: drawing.shown.grid ? drawing.shown.rooms : []
        Image {
            anchors.fill: parent
            visible: drawing.chosen.indexOf(modelData.id) >= 0
            smooth: false
            cache: false
            source: modelData.mark
        }
    }

    Repeater {
        model: drawing.labels && drawing.shown.rooms || []
        Label {
            x: modelData.x * drawing.factor - width / 2
            y: modelData.y * drawing.factor - height / 2
            font.pixelSize: Theme.fontSizeExtraSmall
            font.bold: drawing.chosen.indexOf(modelData.id) >= 0
            style: Text.Outline
            styleColor: Theme.colorScheme === Theme.LightOnDark ? "#80000000" : "#80ffffff"
            text: (font.bold ? "✓ " : "") + Names.room(modelData)
        }
    }

    Rectangle {
        visible: !!drawing.shown.station
        x: visible ? drawing.shown.station.x * drawing.factor - width / 2 : 0
        y: visible ? drawing.shown.station.y * drawing.factor - height / 2 : 0
        width: Theme.iconSizeSmall * 1.3
        height: width
        radius: width / 4
        color: "#2b8a3e"
        Icon {
            anchors.centerIn: parent
            width: Theme.iconSizeSmall
            height: width
            sourceSize { width: width; height: height }
            source: "image://theme/icon-m-home"
            color: "white"
        }
    }
    Rectangle {
        visible: !!drawing.shown.robot
        x: visible ? drawing.shown.robot.x * drawing.factor - width / 2 : 0
        y: visible ? drawing.shown.robot.y * drawing.factor - height / 2 : 0
        width: Theme.iconSizeSmall * 0.6
        height: width
        radius: width / 2
        color: "#e03131"
        border { width: Math.max(2, Theme.paddingSmall / 3); color: "white" }
    }
}
