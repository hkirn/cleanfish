import QtQuick 2.6
import Sailfish.Silica 1.0
import "../pages"

CoverBackground {
    id: cover

    readonly property bool continues: app.status.state === "paused" && app.can("start")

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
            text: app.robot.name || ""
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

    // only one list is enabled at a time
    CoverActionList {
        enabled: app.loggedIn && app.can("pause")
        CoverAction {
            iconSource: "image://theme/icon-cover-refresh"
            onTriggered: app.refresh()
        }
        CoverAction {
            iconSource: "image://theme/icon-cover-pause"
            onTriggered: app.run("pause")
        }
    }
    // starting from the cover only continues a paused cleaning: a new one would be too
    // easy to start by accident
    CoverActionList {
        enabled: app.loggedIn && cover.continues
        CoverAction {
            iconSource: "image://theme/icon-cover-refresh"
            onTriggered: app.refresh()
        }
        CoverAction {
            iconSource: "image://theme/icon-cover-play"
            onTriggered: app.run("start")
        }
    }
    CoverActionList {
        enabled: app.loggedIn && !app.can("pause") && !cover.continues
        CoverAction {
            iconSource: "image://theme/icon-cover-refresh"
            onTriggered: app.refresh()
        }
    }
}
