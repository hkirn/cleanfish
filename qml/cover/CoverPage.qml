import QtQuick 2.6
import Sailfish.Silica 1.0
import "../pages"

CoverBackground {
    CoverPlaceholder {
        visible: !app.loggedIn
        text: "Cleanfish"
        icon.source: "/usr/share/icons/hicolor/86x86/apps/cleanfish.png"
    }

    Column {
        visible: app.loggedIn
        x: Theme.paddingLarge
        y: Theme.paddingLarge
        width: parent.width - 2 * x
        spacing: Theme.paddingSmall

        Label {
            width: parent.width
            truncationMode: TruncationMode.Fade
            font.pixelSize: Theme.fontSizeSmall
            color: Theme.secondaryColor
            text: app.vacuum.name || ""
        }
        Label {
            font.pixelSize: Theme.fontSizeHuge
            font.family: Theme.fontFamilyHeading
            color: Theme.highlightColor
            text: app.amount(app.status.battery, "%")
        }
        BatteryBar {
            width: parent.width
            height: Theme.paddingSmall
            soc: app.status.battery
        }
        Label {
            width: parent.width
            wrapMode: Text.Wrap
            maximumLineCount: 2
            font.pixelSize: Theme.fontSizeSmall
            text: app.readable(app.status.state)
        }
    }

    CoverActionList {
        enabled: app.loggedIn
        CoverAction {
            iconSource: "image://theme/icon-cover-refresh"
            onTriggered: app.refresh()
        }
    }
}
