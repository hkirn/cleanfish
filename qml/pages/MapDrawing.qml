import QtQuick 2.6
import Sailfish.Silica 1.0
import "Names.js" as Names

/* Rooms, walls, way, station and robot of a map. Its size follows from the factor. */
Item {
    id: drawing

    property var map: ({})              // see core.models.RobotMap
    property real factor: 1             // screen pixels per map pixel
    property bool labels: true          // show the names of the rooms
    property int resolution: 2048       // of the way, in pixels of the longer side
    readonly property bool known: map.width !== undefined

    visible: known
    width: known ? map.width * factor : 0
    height: known ? map.height * factor : 0

    Image {
        anchors.fill: parent
        smooth: false
        source: drawing.map.image || ""
    }

    Canvas {
        id: way
        // drawn once with a fixed size, then scaled with the map
        readonly property real detail: drawing.known
            ? Math.min(12, drawing.resolution / Math.max(drawing.map.width, drawing.map.height)) : 1
        readonly property var tracks: drawing.map.tracks || []
        width: drawing.known ? drawing.map.width * detail : 0
        height: drawing.known ? drawing.map.height * detail : 0
        transformOrigin: Item.TopLeft
        scale: drawing.factor / detail
        onTracksChanged: requestPaint()
        onPaint: {
            var ctx = getContext("2d")
            ctx.reset()
            ctx.strokeStyle = Theme.rgba(Theme.primaryColor, 0.7)
            ctx.lineWidth = 0.5 * detail
            ctx.lineJoin = "round"
            ctx.beginPath()
            for (var i = 0; i < tracks.length; i++) {
                var points = tracks[i]
                ctx.moveTo(points[0] * detail, points[1] * detail)
                for (var j = 2; j < points.length; j += 2)
                    ctx.lineTo(points[j] * detail, points[j + 1] * detail)
            }
            ctx.stroke()
        }
    }

    Repeater {
        model: drawing.labels && drawing.map.rooms || []
        Label {
            x: modelData.x * drawing.factor - width / 2
            y: modelData.y * drawing.factor - height / 2
            font.pixelSize: Theme.fontSizeExtraSmall
            style: Text.Outline
            styleColor: Theme.colorScheme === Theme.LightOnDark ? "#80000000" : "#80ffffff"
            text: Names.room(modelData)
        }
    }

    Rectangle {
        visible: !!drawing.map.station
        x: visible ? drawing.map.station.x * drawing.factor - width / 2 : 0
        y: visible ? drawing.map.station.y * drawing.factor - height / 2 : 0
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
        visible: !!drawing.map.robot
        x: visible ? drawing.map.robot.x * drawing.factor - width / 2 : 0
        y: visible ? drawing.map.robot.y * drawing.factor - height / 2 : 0
        width: Theme.iconSizeSmall * 0.6
        height: width
        radius: width / 2
        color: "#e03131"
        border { width: Math.max(2, Theme.paddingSmall / 3); color: "white" }
    }
}
