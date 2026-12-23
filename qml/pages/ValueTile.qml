import QtQuick 2.6
import Sailfish.Silica 1.0

/* Small rounded tile with a label and a value, e.g. "Area" / "37 m²". */
Rectangle {
    property alias label: labelText.text
    property alias value: valueText.text

    height: labelText.height + valueText.height + 2 * Theme.paddingMedium
    radius: Theme.paddingLarge
    color: Theme.rgba(Theme.highlightBackgroundColor, 0.15)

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
        verticalAlignment: Text.AlignVCenter
        // long texts get smaller instead of being cut off
        fontSizeMode: Text.HorizontalFit
        minimumPixelSize: Theme.fontSizeTiny
        font.pixelSize: Theme.fontSizeLarge
        color: Theme.highlightColor
    }
}
