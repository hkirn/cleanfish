import QtQuick 2.6
import Sailfish.Silica 1.0
import "Names.js" as Names

/* Map with rooms, way, station and robot. Two fingers or a double tap zoom, one finger moves.
   A tap on a room chooses it for a cleaning. */
Page {
    id: page
    allowedOrientations: Orientation.All
    // two fingers must not leave the page
    backNavigation: !view.pinching

    property var chosen: []             // ids of rooms in the order of the taps
    readonly property bool ready: !!app.status.can_clean_rooms && app.pendingCommand === ""
    readonly property bool offered: !!app.map.grid && !!app.status.can_clean_rooms
    onOfferedChanged: if (!offered) chosen = []
    readonly property bool cleaning: !!app.status.task

    Component.onCompleted: app.loadMap()

    /**
     * Choose a room or take that back.
     * @param {int} room  id
     */
    function toggle(room) {
        if (!ready || remorse.active) return
        var rooms = chosen.filter(function(id) { return id !== room })
        if (rooms.length === chosen.length) rooms.push(room)
        chosen = rooms
    }

    /**
     * Describe rooms.
     * @param {Array} rooms  ids
     * @returns {string} names and area, "" if none is known
     */
    function summary(rooms) {
        var names = [], area = 0
        rooms.forEach(function(id) {
            (app.map.rooms || []).forEach(function(room) {
                if (room.id !== id) return
                names.push(Names.room(room))
                area += room.area
            })
        })
        return !names.length ? "" : names.join(", ") + " · " + app.amount(Math.round(area), "m²")
    }

    /** Start the cleaning, with time to cancel if the user wants it. */
    function start() {
        var rooms = chosen
        if (app.settings.confirm_start)
            remorse.execute(qsTr("Starting the cleaning"), function() { app.cleanRooms(rooms) })
        else app.cleanRooms(rooms)
    }

    RemorsePopup { id: remorse }

    Connections {
        target: app
        onCommandDone: if (command === "rooms") pageStack.pop(pageStack.previousPage(page))
        onMapChanged: {
            // a room can be missing in the new map
            var known = app.map.grid ? app.map.rooms.map(function(room) { return room.id }) : []
            page.chosen = page.chosen.filter(function(id) { return known.indexOf(id) >= 0 })
        }
    }

    PageHeader {
        id: header
        title: qsTr("Map")
        description: app.mapLoading ? qsTr("Loading the map…")
                     : app.mapTime ? qsTr("As of %1").arg(app.mapTime) : ""
    }

    MapView {
        id: view
        anchors {
            top: header.bottom
            left: parent.left; right: parent.right
            bottom: footer.top; bottomMargin: Theme.paddingMedium
        }
        map: app.map
        loading: app.mapLoading
        chosen: app.status.task === "rooms" ? app.activeRooms : page.chosen
        missed: app.missed
        onRoomTapped: page.toggle(room)
    }

    Column {
        id: footer
        anchors { bottom: parent.bottom; bottomMargin: Theme.paddingLarge }
        width: parent.width
        spacing: Theme.paddingMedium

        ErrorBanner { }
        Label {
            visible: page.cleaning
            x: Theme.horizontalPageMargin
            width: parent.width - 2 * x
            wrapMode: Text.Wrap
            color: Theme.highlightColor
            text: app.status.continues ? qsTr("The cleaning is paused") : qsTr("A cleaning is running")
        }
        Label {
            visible: page.cleaning && text.length > 0
            x: Theme.horizontalPageMargin
            width: parent.width - 2 * x
            wrapMode: Text.Wrap
            font.pixelSize: Theme.fontSizeSmall
            color: Theme.secondaryHighlightColor
            text: app.status.task === "rooms" ? page.summary(app.activeRooms)
                  : app.status.task === "complete" ? qsTr("The whole home") : ""
        }
        Label {
            visible: app.missed.length > 0
            x: Theme.horizontalPageMargin
            width: parent.width - 2 * x
            wrapMode: Text.Wrap
            font.pixelSize: Theme.fontSizeSmall
            text: Names.missedRooms(app.missed, app.map.rooms)
        }
        // both always have the same height: the map must not move while rooms are tapped
        Label {
            visible: page.offered
            x: Theme.horizontalPageMargin
            width: parent.width - 2 * x
            truncationMode: TruncationMode.Fade
            font.pixelSize: Theme.fontSizeSmall
            color: Theme.highlightColor
            text: page.chosen.length ? page.summary(page.chosen) : qsTr("Tap rooms to clean only these.")
        }
        ActionTile {
            visible: page.offered
            x: Theme.horizontalPageMargin
            width: parent.width - 2 * x
            // the rooms are only certain with a map that has just been read
            enabled: page.chosen.length > 0 && page.ready && !remorse.active && !app.mapLoading && app.mapError.length === 0
            text: page.chosen.length === 0 ? qsTr("Clean rooms")
                  : page.chosen.length === 1 ? qsTr("Clean this room")
                  : qsTr("Clean %1 rooms").arg(page.chosen.length)
            onClicked: page.start()
        }
        Label {
            visible: app.mapError.length > 0
            x: Theme.horizontalPageMargin
            width: parent.width - 2 * x
            wrapMode: Text.Wrap
            font.pixelSize: Theme.fontSizeSmall
            color: Theme.errorColor
            text: app.mapError
        }
        ActionTile {
            x: Theme.horizontalPageMargin
            width: parent.width - 2 * x
            enabled: !app.mapLoading
            text: qsTr("Reload the map")
            onClicked: app.loadMap()
        }
    }
}
