import QtQuick 2.6
import Sailfish.Silica 1.0

/* Small rounded tile with a label and a value, e.g. "Area" / "37 m²". */
Rectangle {
    id: tile

    property bool changeable: false     // tapping it opens a choice
    property bool pending: false        // a new value was sent, but is not confirmed yet
    signal clicked()

    property alias label: labelText.text
    property alias value: valueText.text

    height: labelText.height + valueText.height + 2 * Theme.paddingMedium
    radius: Theme.paddingLarge
    color: Theme.rgba(Theme.highlightBackgroundColor, area.pressed && area.containsMouse ? 0.4 : 0.15)

    Label {
        id: labelText
        x: Theme.paddingLarge
        y: Theme.paddingMedium
        width: parent.width - 2 * x
        truncationMode: TruncationMode.Fade
        font.pixelSize: Theme.fontSizeExtraSmall
        color: Theme.secondaryHighlightColor
    }
    FontMetrics {
        id: metrics
        font.family: valueText.font.family
        font.pixelSize: Theme.fontSizeLarge
    }

    Label {
        id: valueText
        anchors.top: labelText.bottom
        x: Theme.paddingLarge
        width: parent.width - 2 * x
        height: metrics.height      // the same for all tiles
        opacity: tile.pending ? Theme.opacityLow : 1.0
        verticalAlignment: Text.AlignVCenter
        // long texts get smaller instead of being cut off
        fontSizeMode: Text.HorizontalFit
        minimumPixelSize: Theme.fontSizeTiny
        font.pixelSize: Theme.fontSizeLarge
        // as everywhere in Sailfish OS: the primary color marks what can be tapped
        color: tile.changeable && !area.pressed ? Theme.primaryColor : Theme.highlightColor
    }
    BusyIndicator {
        anchors { right: parent.right; rightMargin: Theme.paddingMedium; verticalCenter: parent.verticalCenter }
        size: BusyIndicatorSize.ExtraSmall
        running: tile.pending
    }
    MouseArea {
        id: area
        anchors.fill: parent
        enabled: tile.changeable
        onClicked: tile.clicked()
    }
}
