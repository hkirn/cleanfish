import QtQuick 2.6
import Sailfish.Silica 1.0
import io.thp.pyotherside 1.5
import "pages"
import "pages/Names.js" as Names

ApplicationWindow {
    id: app

    // ---- state shared by all pages (filled by Python events) -------------
    property bool ready: false          // Python backend is loaded
    property var versions: ({})         // app, library, python
    property var settings: ({})         // see config.py
    property bool savedLogin: false     // a login is stored in Sailfish Secrets
    property bool restoring: false      // logging in with it
    property var account: ({})          // username and region of an expired login
    property var robots: []             // robots of the account, see core.models.Robot
    property var robot: ({})            // the selected one; empty = logged out
    property var status: ({})           // see core.models.RobotStatus
    property string statusTime: ""      // local time of the last status
    property bool busy: false
    property string errorMessage: ""
    property string errorOperation: ""  // operation errorMessage belongs to
    property string pendingCommand: ""  // command or setting: sent, but its effect is not in the status yet
    property bool pendingSent: false        // pendingCommand only waits for the next status
    property var stationTasks: []       // what the station can do now, see readStation()
    property var map: ({})              // see core.models.RobotMap, only in memory
    property string mapTime: ""         // local time of the map
    property string mapError: ""
    property bool mapLoading: false
    property double mapRequested: 0     // time in ms of the last request, 0 = load it with the next status
    property string mapState: ""        // state of the robot at that time
    property string mapTask: ""         // its task at that time
    property var activeRooms: []        // ids of the rooms that are cleaned now, empty = unknown or all
    // rooms the last cleaning did not reach; the map may keep them when the next one begins
    readonly property var missed: !status.task && map.missed || []
    property var sentRooms: []          // ids of the last command "rooms"
    property var history: []            // the last cleanings, see core.models.Cleaning
    property bool historyLoading: false
    property string historyError: ""
    property double historyTime: 0      // time in ms of the last answer, 0 = none
    property string historyState: ""    // state of the robot at the last request
    property var cleaningMap: ({})      // map of the cleaning cleaningMapId, only in memory
    property string cleaningMapId: ""
    property bool cleaningMapLoading: false
    property string cleaningMapError: ""
    readonly property bool loggedIn: robot.id !== undefined

    signal commandDone(string command)  // the robot confirmed a command

    initialPage: Component { LoginPage { } }
    cover: Qt.resolvedUrl("cover/CoverPage.qml")
    allowedOrientations: Orientation.All

    /**
     * Log in; the backend answers with "loggedIn" or "error".
     * @param {string} provider  "dreame" or "demo"
     * @param {Object} settings  username, password and region; not kept here
     * @param {bool} keep  stay logged in after the app is closed
     */
    function login(provider, settings, keep) {
        errorMessage = ""
        py.call("cleanfish.backend.login", [provider, settings, keep])
    }

    /**
     * Log in with the saved login.
     * @param {bool} ask  the system may ask for the device lock
     */
    function restore(ask) {
        errorMessage = ""
        restoring = true
        py.call("cleanfish.backend.restore", [ask])
    }

    /**
     * Change and store a setting.
     * @param {string} name  see config.py
     * @param {var} value  new value
     */
    function setSetting(name, value) {
        var changed = {}
        for (var key in settings) changed[key] = settings[key]
        changed[name] = value
        settings = changed
        py.call("cleanfish.backend.set_setting", [name, value])
    }

    /**
     * Read the license texts.
     * @param {function} done  called with the list, see licenses.py
     */
    function licenses(done) { py.call("cleanfish.backend.all_licenses", [], done) }

    /**
     * Read the request log.
     * @param {function} done  called with the result, see requestlog.content()
     */
    function requestLog(done) { py.call("cleanfish.backend.request_log", [], done) }

    /**
     * Delete the request log.
     * @param {function} done  called like the one of requestLog()
     */
    function clearRequestLog(done) { py.call("cleanfish.backend.clear_request_log", [], done) }

    /**
     * Show another robot of the account.
     * @param {string} id  id from the list "robots"
     */
    function selectRobot(id) {
        errorMessage = ""
        py.call("cleanfish.backend.select_robot", [id])
    }

    /**
     * Tell whether a command makes sense now.
     * @param {string} command  see core.models.Command
     * @returns {bool} true if it can be sent
     */
    function can(command) {
        return pendingCommand === "" && status.actions !== undefined && status.actions.indexOf(command) >= 0
    }

    // The robot can leave its station for the cleaning of the washboard or has done so. Not
    // while it works or is paused: "dock" would then end the cleaning.
    readonly property bool washboardReady: {
        var actions = status.actions || []
        return actions.indexOf("clean_station") >= 0 || status.state === "station_cleaning"
               || (actions.indexOf("dock") >= 0 && actions.indexOf("pause") < 0 && !status.continues)
    }

    /**
     * Send a command to the robot. The backend checks it again and never repeats it.
     * @param {string} command  see core.models.Command
     */
    function run(command) {
        errorMessage = ""
        pendingSent = false
        pendingCommand = command
        py.call("cleanfish.backend.run_command", [command])
    }

    /**
     * Send a command, before a new cleaning with time to cancel if the user wants it.
     * @param {string} command  see core.models.Command
     */
    function request(command) {
        if (command === "start" && !status.continues && settings.confirm_start)
            Remorse.popupAction(pageStack.currentPage, qsTr("Starting the cleaning"),
                                function() { run(command) })
        else run(command)
    }

    /**
     * Clean single rooms with the current settings. The backend checks it again and never
     * repeats it.
     * @param {Array} rooms  ids from map.rooms
     */
    function cleanRooms(rooms) {
        errorMessage = ""
        pendingSent = false
        pendingCommand = "rooms"
        sentRooms = rooms
        py.call("cleanfish.backend.clean_rooms", [rooms])
    }

    /**
     * List the values that can be chosen for a setting of the robot now.
     * @param {string} setting  "mode", "suction", "humidity" or "washing"
     * @returns {Array} names of the library, empty if it cannot be changed
     */
    function choices(setting) {
        return pendingCommand === "" && status.choices && status.choices[setting] || []
    }

    /**
     * Change a setting of the robot. The backend checks it again and never repeats it.
     * @param {string} setting  "mode", "suction", "humidity" or "washing"
     * @param {string} value  one of choices(setting)
     */
    function change(setting, value) {
        errorMessage = ""
        pendingSent = false
        pendingCommand = setting
        py.call("cleanfish.backend.change_setting", [setting, value])
    }

    /**
     * Read what the station can do now into stationTasks. It needs a request of its own,
     * therefore only the page that shows it calls this.
     */
    function readStation() { if (loggedIn) py.call("cleanfish.backend.read_station", []) }

    /**
     * Let the station do something. The backend checks it again and never repeats it.
     * @param {string} task  one of stationTasks
     */
    function runStationTask(task) {
        errorMessage = ""
        pendingSent = false
        pendingCommand = "station_" + task
        stationTasks = []       // outdated from now on
        py.call("cleanfish.backend.run_station_task", [task])
    }

    /**
     * Set the counter of a part back to 100 %. This cannot be undone, so ask before.
     * @param {string} part  name from status.consumables
     */
    function resetPart(part) {
        errorMessage = ""
        pendingSent = false
        pendingCommand = "reset_" + part
        py.call("cleanfish.backend.reset_part", [part])
    }

    /** Read the status unless something is running. */
    function refresh() {
        if (loggedIn && !busy) py.call("cleanfish.backend.refresh", [])
    }

    /** Read the map; the backend answers with "map" or "error". */
    function loadMap() {
        if (!loggedIn || mapLoading) return
        mapError = ""
        mapLoading = true
        mapRequested = Date.now()
        mapState = status.state || ""
        mapTask = status.task || ""
        py.call("cleanfish.backend.read_map", [Theme.primaryColor.toString()])
    }

    /**
     * Load the map if the one on the main page may be outdated: at first, when the app becomes
     * visible again, during a cleaning every 30 seconds and after the state has changed. After a
     * failure not for ten minutes. Not more often, to limit the load on the cloud: each map
     * needs an upload by the robot and three requests.
     */
    function updateMap() {
        if (pendingCommand !== "" || !applicationActive) return
        var age = (Date.now() - mapRequested) / 1000
        var cleaning = (status.actions || []).indexOf("pause") >= 0
        if (mapRequested === 0 || (mapError !== "" ? age >= 600
                : age >= 29 && (cleaning || status.state !== mapState))) loadMap()
    }

    /** Read the last cleanings; the backend answers with "history" or "error". */
    function loadHistory() {
        if (!loggedIn || historyLoading) return
        historyError = ""
        historyLoading = true
        historyState = status.state || ""
        py.call("cleanfish.backend.read_history", [])
    }

    /**
     * Load the visible list of the cleanings again if it may be outdated: after a change of the
     * state, because the robot records a cleaning some time after its end.
     * @param {bool} opened  the page or the app has just become visible: also if the list is
     *                       older than a minute
     */
    function updateHistory(opened) {
        if (!applicationActive) return
        if ((opened && Date.now() - historyTime > 60000)
                || (status.state && status.state !== historyState)) loadHistory()
    }

    /**
     * Read the map of a finished cleaning; the backend answers with "cleaningMap" or "error".
     * @param {string} id  id from the list "history"
     */
    function loadCleaningMap(id) {
        if (cleaningMapId === id && (cleaningMapLoading || cleaningMap.image)) return
        cleaningMap = ({})
        cleaningMapId = id
        cleaningMapError = ""
        cleaningMapLoading = true
        py.call("cleanfish.backend.read_cleaning_map", [id, Theme.primaryColor.toString()])
    }

    /** Forget the cleanings, they belong to another robot. */
    function clearHistory() {
        history = []
        historyLoading = false
        historyError = ""
        historyTime = 0
        historyState = ""
        cleaningMap = ({})
        cleaningMapId = ""
        cleaningMapLoading = false
        cleaningMapError = ""
    }

    /** Forget the map, it belongs to another robot. */
    function clearMap() {
        map = ({})
        mapTime = ""
        mapError = ""
        mapLoading = false
        mapRequested = 0
        activeRooms = []
    }

    /** Forget the login. */
    function logout() { py.call("cleanfish.backend.logout", []) }

    /**
     * Translate a name of the library.
     * @param {string} name  e.g. "charging_completed", may be missing
     * @returns {string} e.g. "Fully charged", "–" without a name
     */
    function readable(name) { return Names.text(name) }

    /**
     * Find the part that has to be replaced or cleaned next.
     * @returns {string} name from status.consumables, "" without values
     */
    function mostWorn() {
        var worst = "", parts = status.consumables || {}
        for (var name in parts) {
            var percent = parts[name].percent
            if (percent === null || percent === undefined) continue
            if (worst === "" || percent < parts[worst].percent) worst = name
        }
        return worst
    }

    /**
     * Format a number.
     * @param {number} number  value, may be missing
     * @param {string} unit  unit
     * @returns {string} number and unit, "–" without a value
     */
    function amount(number, unit) {
        return number === undefined || number === null ? "–" : number + " " + unit
    }

    /**
     * Describe an error of the backend.
     * @param {string} code  see core/errors.py
     * @param {string} operation  what has failed, see backend.py
     * @returns {string} translated text
     */
    function errorText(code, operation) {
        switch (code) {
        case "auth":          return operation !== "login"
                                     ? qsTr("The login has expired. Please log in again.")
                                     : qsTr("Login failed. Please check your credentials and the region. " +
                                          "Do not try too often, the server might lock the account.")
        case "locked":        return qsTr("Your login is stored encrypted. After a restart of the " +
                                          "phone you have to release it once. Sailfish OS then asks " +
                                          "for the device lock.")
        case "not_released":  return qsTr("The saved login was not released. Try again or log in " +
                                          "with your password.")
        case "not_saved":     return operation === "save"
                                     ? qsTr("The login could not be saved. You have to log in again " +
                                            "after closing the app.")
                                     : qsTr("The saved login could not be deleted. The app does not " +
                                            "use it any more.")
        case "no_robot":      return qsTr("There is no robot vacuum in this account. Set it up in " +
                                            "the Dreamehome app first and check the region.")
        case "no_map":        return operation.indexOf("cleaning_map:") === 0
                                     ? qsTr("The map of this cleaning is not available.")
                                     : qsTr("The robot sent no map. Please try again in a moment.")
        case "no_connection": return qsTr("No connection to the server.")
        case "no_answer":     return qsTr("The Dreame server does not answer at the moment. Please " +
                                          "try again later.")
        case "rate_limited":  return qsTr("Too many requests. Please wait a while.")
        case "unavailable":   return qsTr("The robot does not answer. Is it switched on and online?")
        case "not_allowed":   return qsTr("This is not possible in the current state of the robot.")
        case "wash_interval": return qsTr("For wet mops the robot has to wash them more often. " +
                                          "Choose 20 or less on the page Maintenance.")
        case "refused":       return qsTr("The robot refused the command.")
        case "not_confirmed": return qsTr("It is unclear whether the robot received the command. " +
                                          "Please check the robot before you try again.")
        case "not_arrived":   return qsTr("The command did not reach the robot. Please try again.")
        case "not_started":   return qsTr("The station does not report that it has begun. Please " +
                                          "look at it before you try again.")
        case "server":        return qsTr("The server reported an error.")
        default:              return qsTr("Internal error. See the system log for details.")
        }
    }

    /** Show the login page and forget all values of the robot. */
    function showLogin() {
        restoring = false
        robots = []
        robot = ({})
        status = ({})
        statusTime = ""
        pendingCommand = ""
        stationTasks = []
        clearMap()
        clearHistory()
        pageStack.replaceAbove(null, Qt.resolvedUrl("pages/LoginPage.qml"))
    }

    // Only while the app is visible; less often after a failed refresh
    Timer {
        interval: (app.errorMessage.length > 0 && app.errorOperation === "refresh"
                   ? 60 : app.settings.interval || 15) * 1000
        repeat: true
        running: app.loggedIn && app.applicationActive
        onTriggered: app.refresh()
    }

    // The status can be read less often than the map
    Timer {
        interval: 5000
        repeat: true
        running: app.loggedIn && app.applicationActive && app.mapRequested > 0
        onTriggered: app.updateMap()
    }

    onApplicationActiveChanged: {
        if (!applicationActive) return
        // The map follows the status: if there is no connection yet, only the status fails and
        // is tried again soon
        mapRequested = 0
        refresh()
    }

    Python {
        id: py

        Component.onCompleted: {
            addImportPath(Qt.resolvedUrl("../python/vendor"))
            addImportPath(Qt.resolvedUrl("../python"))

            setHandler("busy", function(running) { app.busy = running })
            setHandler("loggedIn", function(robots) {
                app.robots = robots
                app.restoring = false
                pageStack.replaceAbove(null, Qt.resolvedUrl("pages/StatusPage.qml"))
                call("cleanfish.backend.refresh", [])
            })
            setHandler("robot", function(robot) {
                app.status = ({})       // never show the values of another robot
                app.pendingCommand = ""
                app.stationTasks = []
                app.statusTime = ""
                app.clearMap()
                app.clearHistory()
                app.robot = robot
            })
            setHandler("status", function(status) {
                // right after the start the robot still reports its old state for some seconds
                if (app.status.task === "rooms" && status.task !== "rooms") app.activeRooms = []
                app.status = status
                app.statusTime = Qt.formatTime(new Date(), "hh:mm:ss")
                if (app.pendingSent) app.pendingCommand = ""
                // errors of a command stay visible until the next action
                if (app.errorOperation === "refresh" || app.errorOperation === "select")
                    app.errorMessage = ""
                app.updateMap()
            })
            setHandler("station", function(tasks) { app.stationTasks = tasks })
            setHandler("map", function(map) {
                app.map = map
                // without such a task the map names the rooms of an earlier cleaning
                if (app.mapTask === "rooms" && app.status.task === "rooms") app.activeRooms = map.active
                app.mapTime = Qt.formatTime(new Date(), "hh:mm:ss")
                app.mapLoading = false
                // requested before the app was in the background
                if (app.mapRequested === 0) app.updateMap()
            })
            setHandler("history", function(cleanings) {
                app.history = cleanings
                app.historyTime = Date.now()
                app.historyLoading = false
            })
            setHandler("cleaningMap", function(id, map) {
                if (id !== app.cleaningMapId) return    // another one was opened meanwhile
                app.cleaningMap = map
                app.cleaningMapLoading = false
            })
            setHandler("commandDone", function(command) {
                app.pendingSent = true
                if (command === "rooms") app.activeRooms = app.sentRooms
                // its answer was missing, but the status shows that it was carried out
                if (app.errorOperation === command) app.errorMessage = ""
                // locate changes no status; the one with a new setting has already arrived
                if (["locate", "mode", "suction", "humidity", "washing"].indexOf(command) >= 0)
                    app.pendingCommand = ""
                app.commandDone(command)
            })
            setHandler("loggedOut", function() {
                app.errorMessage = ""
                showLogin()
            })
            setHandler("account", function(account) { app.account = account })
            setHandler("savedLogin", function(exists) { app.savedLogin = exists })
            setHandler("error", function(code, operation) {
                if (operation === "restore") app.restoring = false
                if (operation === "map" && code !== "auth") {
                    app.mapLoading = false
                    app.mapError = errorText(code, operation)
                    return
                }
                if (operation === "history" && code !== "auth") {
                    app.historyLoading = false
                    app.historyError = errorText(code, operation)
                    return
                }
                if (operation.indexOf("cleaning_map:") === 0 && code !== "auth") {
                    if (operation !== "cleaning_map:" + app.cleaningMapId) return
                    app.cleaningMapLoading = false
                    app.cleaningMapError = errorText(code, operation)
                    return
                }
                // perhaps it was carried out: the buttons stay blocked until the next status
                if (operation === app.pendingCommand && code === "not_confirmed") app.pendingSent = true
                else if (operation === app.pendingCommand
                         || (operation === "refresh" && app.pendingSent)) app.pendingCommand = ""
                // a failed refresh must not hide the error of a command
                if (operation === "refresh" && code !== "auth" && app.errorMessage.length > 0
                        && app.errorOperation !== "refresh") return
                app.errorOperation = operation
                app.errorMessage = errorText(code, operation)
                // the session was refused: back to the login, the message stays
                if (code === "auth" && operation !== "login") showLogin()
            })

            importModule("cleanfish.backend", function() {
                call("cleanfish.backend.startup", [], function(result) {
                    app.versions = result.versions
                    app.settings = result.settings
                    app.savedLogin = result.settings.saved_login
                    app.ready = true
                    if (app.savedLogin) app.restore(false)
                })
            })
        }

        onError: {
            console.error("python error: " + traceback)
            app.errorMessage = errorText("internal", "")
        }
    }

    Component.onDestruction: if (ready) py.call_sync("cleanfish.backend.shutdown", [])
}
