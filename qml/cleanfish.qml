import QtQuick 2.6
import Sailfish.Silica 1.0
import io.thp.pyotherside 1.5
import "pages"

ApplicationWindow {
    id: app

    // ---- state shared by all pages (filled by Python events) -------------
    property bool ready: false          // Python backend is loaded
    property var versions: ({})         // app, library, python
    property var robots: []             // robots of the account, see core.models.Robot
    property var robot: ({})            // the selected one; empty = logged out
    property var status: ({})           // see core.models.RobotStatus
    property string statusTime: ""      // local time of the last status
    property bool busy: false
    property string errorMessage: ""
    property string errorOperation: ""  // operation errorMessage belongs to
    property string pendingCommand: ""  // sent, but its effect is not in the status yet
    property bool pendingConfirmed: false   // the robot has confirmed pendingCommand
    readonly property bool loggedIn: robot.id !== undefined

    signal commandDone(string command)  // the robot confirmed a command

    initialPage: Component { LoginPage { } }
    cover: Qt.resolvedUrl("cover/CoverPage.qml")
    allowedOrientations: Orientation.All

    /**
     * Log in; the backend answers with "loggedIn" or "error".
     * @param {string} provider  "dreame" or "demo"
     * @param {Object} settings  username, password and region; not kept here
     */
    function login(provider, settings) {
        errorMessage = ""
        py.call("cleanfish.backend.login", [provider, settings])
    }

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

    /**
     * Send a command to the robot. The backend checks it again and never repeats it.
     * @param {string} command  see core.models.Command
     */
    function run(command) {
        errorMessage = ""
        pendingConfirmed = false
        pendingCommand = command
        py.call("cleanfish.backend.run_command", [command])
    }

    /** Read the status unless something is running. */
    function refresh() {
        if (loggedIn && !busy) py.call("cleanfish.backend.refresh", [])
    }

    /** Forget the login. */
    function logout() { py.call("cleanfish.backend.logout", []) }

    /**
     * Make a name of the library readable. Translations follow later.
     * @param {string} name  e.g. "sweeping_and_mopping", may be missing
     * @returns {string} e.g. "Sweeping and mopping", "–" without a name
     */
    function readable(name) {
        if (!name) return "–"
        var text = String(name).replace(/_/g, " ")
        return text.charAt(0).toUpperCase() + text.slice(1)
    }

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
     * @returns {string} translated text
     */
    function errorText(code) {
        switch (code) {
        case "auth":          return qsTr("Login failed. Please check your credentials and the region. " +
                                          "Do not try too often, the server might lock the account.")
        case "no_robot":      return qsTr("There is no robot vacuum in this account.")
        case "no_connection": return qsTr("No connection to the server.")
        case "rate_limited":  return qsTr("Too many requests. Please wait a while.")
        case "unavailable":   return qsTr("The robot does not answer. Is it switched on and online?")
        case "not_allowed":   return qsTr("This is not possible in the current state of the robot.")
        case "refused":       return qsTr("The robot refused the command.")
        case "not_confirmed": return qsTr("It is unclear whether the robot received the command. " +
                                          "Please check the robot before you try again.")
        case "server":        return qsTr("The server reported an error.")
        default:              return qsTr("Internal error. See the system log for details.")
        }
    }

    /** Show the login page and forget all values of the robot. */
    function showLogin() {
        robots = []
        robot = ({})
        status = ({})
        statusTime = ""
        pendingCommand = ""
        pageStack.replaceAbove(null, Qt.resolvedUrl("pages/LoginPage.qml"))
    }

    // Only while the app is visible; a failed refresh stops it until the user refreshes
    Timer {
        interval: 15000
        repeat: true
        running: app.loggedIn && app.applicationActive
                 && !(app.errorMessage.length > 0 && app.errorOperation === "refresh")
        onTriggered: app.refresh()
    }

    onApplicationActiveChanged: if (applicationActive) refresh()

    Python {
        id: py

        Component.onCompleted: {
            addImportPath(Qt.resolvedUrl("../python/vendor"))
            addImportPath(Qt.resolvedUrl("../python"))

            setHandler("busy", function(running) { app.busy = running })
            setHandler("loggedIn", function(robots) {
                app.robots = robots
                pageStack.replaceAbove(null, Qt.resolvedUrl("pages/StatusPage.qml"))
                call("cleanfish.backend.refresh", [])
            })
            setHandler("robot", function(robot) {
                app.status = ({})       // never show the values of another robot
                app.pendingCommand = ""
                app.statusTime = ""
                app.robot = robot
            })
            setHandler("status", function(status) {
                app.status = status
                app.statusTime = Qt.formatTime(new Date(), "hh:mm:ss")
                if (app.pendingConfirmed) app.pendingCommand = ""
                // errors of a command stay visible until the next action
                if (app.errorOperation === "refresh" || app.errorOperation === "select")
                    app.errorMessage = ""
            })
            setHandler("commandDone", function(command) {
                app.pendingConfirmed = true
                if (command === "locate") app.pendingCommand = ""   // changes no status
                app.commandDone(command)
            })
            setHandler("loggedOut", function() {
                app.errorMessage = ""
                showLogin()
            })
            setHandler("error", function(code, operation) {
                if (operation === app.pendingCommand
                        || (operation === "refresh" && app.pendingConfirmed)) app.pendingCommand = ""
                // a failed refresh must not hide the error of a command
                if (operation === "refresh" && code !== "auth" && app.errorMessage.length > 0
                        && app.errorOperation !== "refresh") return
                app.errorOperation = operation
                app.errorMessage = errorText(code)
                // the session was refused: back to the login, the message stays
                if (code === "auth" && operation !== "login") showLogin()
            })

            importModule("cleanfish.backend", function() {
                call("cleanfish.backend.startup", [], function(versions) {
                    app.versions = versions
                    app.ready = true
                })
            })
        }

        onError: {
            console.error("python error: " + traceback)
            app.errorMessage = errorText("internal")
        }
    }

    Component.onDestruction: if (ready) py.call_sync("cleanfish.backend.shutdown", [])
}
