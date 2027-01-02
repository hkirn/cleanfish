import QtQuick 2.6
import Sailfish.Silica 1.0

/* Small map for the main page; opens the map page. */
BackgroundItem {
    id: card

    readonly property bool known: drawing.known
    readonly property real space: width - 2 * Theme.paddingLarge
    // wide homes fill the width, high ones are limited so that the buttons stay visible
    readonly property real factor: known
        ? Math.min(space / drawing.shown.width, 0.65 * space / drawing.shown.height) : 1

    height: known ? drawing.height + 2 * Theme.paddingLarge : Theme.itemSizeLarge
    _backgroundColor: "transparent"
    onClicked: pageStack.push(Qt.resolvedUrl("MapPage.qml"))

    Rectangle {
        anchors.fill: parent
        radius: Theme.paddingLarge
        color: Theme.rgba(Theme.highlightBackgroundColor, card.highlighted ? 0.3 : 0.15)
    }
    MapDrawing {
        id: drawing
        anchors.centerIn: parent
        map: app.map
        factor: card.factor
        labels: false
        chosen: app.status.task === "rooms" ? app.activeRooms : []
        missed: app.missed
    }
    Label {
        visible: !card.known
        anchors.centerIn: parent
        font.pixelSize: Theme.fontSizeSmall
        color: Theme.secondaryHighlightColor
        text: app.mapLoading ? qsTr("Loading the map…") : qsTr("Map")
    }
}
