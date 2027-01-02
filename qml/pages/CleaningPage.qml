import QtQuick 2.6
import Sailfish.Silica 1.0
import "Names.js" as Names

/* Details and map of a finished cleaning. */
Page {
    id: page
    allowedOrientations: Orientation.All
    // two fingers must not leave the page
    backNavigation: !view.pinching

    property var cleaning: ({})         // see core.models.Cleaning
    // app.cleaningMap may still belong to another cleaning
    readonly property bool mine: app.cleaningMapId === cleaning.id

    Component.onCompleted: if (cleaning.has_map) app.loadCleaningMap(cleaning.id)

    PageHeader {
        id: header
        title: Names.startTime(cleaning.start)
        description: Names.cleaningKind(cleaning.kind)
    }

    Column {
        id: details
        anchors.top: header.bottom
        x: Theme.horizontalPageMargin
        width: parent.width - 2 * x

        Label {
            width: parent.width
            wrapMode: Text.Wrap
            color: Theme.highlightColor
            text: {
                var parts = [app.amount(cleaning.area, "m²"), app.amount(cleaning.minutes, "min")]
                if (cleaning.mop === true) parts.push(qsTr("with mops"))
                if (cleaning.mop === false) parts.push(qsTr("without mops"))
                if (cleaning.cleangenius) parts.push("CleanGenius")
                return parts.join(" · ")
            }
        }
        Label {
            visible: !!cleaning.result
            width: parent.width
            wrapMode: Text.Wrap
            font.pixelSize: Theme.fontSizeSmall
            color: cleaning.result === "interrupted" || cleaning.result === "failed"
                   ? Theme.errorColor : Theme.secondaryHighlightColor
            text: Names.cleaningResult(cleaning.result)
                  + (cleaning.reason ? ": " + Names.interruptReason(cleaning.reason) : "")
        }
        Label {
            visible: text.length > 0
            width: parent.width
            wrapMode: Text.Wrap
            font.pixelSize: Theme.fontSizeSmall
            text: Names.missedRooms(cleaning.missed, view.map.rooms)
        }
    }

    MapView {
        id: view
        anchors {
            top: details.bottom; topMargin: Theme.paddingLarge
            left: parent.left; right: parent.right
            bottom: footer.top; bottomMargin: Theme.paddingMedium
        }
        map: page.mine ? app.cleaningMap : ({})
        missed: map.missed || []
        loading: page.mine && app.cleaningMapLoading
    }

    Column {
        id: footer
        anchors { bottom: parent.bottom; bottomMargin: Theme.paddingLarge }
        x: Theme.horizontalPageMargin
        width: parent.width - 2 * x
        spacing: Theme.paddingMedium

        Label {
            visible: text.length > 0
            width: parent.width
            wrapMode: Text.Wrap
            font.pixelSize: Theme.fontSizeSmall
            color: cleaning.has_map ? Theme.errorColor : Theme.secondaryHighlightColor
            text: !cleaning.has_map ? qsTr("No map was recorded for this cleaning.")
                  : page.mine ? app.cleaningMapError : ""
        }
        ActionTile {
            visible: page.mine && app.cleaningMapError.length > 0
            width: parent.width
            text: qsTr("Reload the map")
            onClicked: app.loadCleaningMap(cleaning.id)
        }
    }
}
