import QtQuick 2.6
import Sailfish.Silica 1.0

/* Rounded bar for a percentage: battery or wearing part. */
Rectangle {
    id: bar

    property var soc            // percentage, undefined or null = unknown
    property bool low: false    // show it as a warning
    readonly property real share: soc !== undefined && soc !== null
                                  ? Math.max(0, Math.min(100, soc)) / 100 : 0

    height: Theme.paddingMedium
    radius: height / 2
    color: Theme.rgba(Theme.highlightColor, 0.2)

    Rectangle {
        visible: bar.share > 0
        width: Math.max(height, parent.width * bar.share)
        height: parent.height
        radius: parent.radius
        color: bar.low ? Theme.errorColor : Theme.highlightColor
        Behavior on width { NumberAnimation { duration: 300 } }
    }
}
