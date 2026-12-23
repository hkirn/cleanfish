import QtQuick 2.6
import Sailfish.Silica 1.0
import io.thp.pyotherside 1.5
import "pages"

ApplicationWindow {
    id: app

    // ---- state shared by all pages (filled by Python events) -------------
    property bool ready: false          // Python backend is loaded
    property var versions: ({})         // app, library, python
    property var vacuum: ({})           // name, model, firmware, online; empty = logged out
    property var status: ({})           // see dreame_client.VacuumStatus
    property string statusTime: ""      // local time of the last status
    property bool busy: false
    property string errorMessage: ""
    readonly property bool loggedIn: vacuum.model !== undefined

    initialPage: Component { LoginPage { } }
    cover: Qt.resolvedUrl("cover/CoverPage.qml")
    allowedOrientations: Orientation.All

    /**
     * Log in; the backend answers with "loggedIn" or "error".
     * @param {string} user  e-mail address or phone number
     * @param {string} password  password of the account, not kept here
     * @param {string} region  server region, e.g. "eu"
     */
    function login(user, password, region) {
        errorMessage = ""
        py.call("cleanfish.backend.login", [user, password, region])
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
     * @returns {string} e.g. "sweeping and mopping", "–" without a name
     */
    function readable(name) { return name ? String(name).replace(/_/g, " ") : "–" }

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
     * @param {string} code  see ERROR_CODES in backend.py
     * @returns {string} translated text
     */
    function errorText(code) {
        switch (code) {
        case "auth":          return qsTr("Login failed. Please check your credentials and the region. " +
                                          "Do not try too often, the server might lock the account.")
        case "no_vacuum":     return qsTr("There is no robot vacuum in this account.")
        case "no_connection": return qsTr("No connection to the server.")
        case "rate_limited":  return qsTr("Too many requests. Please wait a while.")
        case "unavailable":   return qsTr("The robot does not answer. Is it switched on and online?")
        case "server":        return qsTr("The server reported an error.")
        default:              return qsTr("Internal error. See the system log for details.")
        }
    }

    /** Show the login page and forget all values of the robot. */
    function showLogin() {
        vacuum = ({})
        status = ({})
        statusTime = ""
        pageStack.replaceAbove(null, Qt.resolvedUrl("pages/LoginPage.qml"))
    }

    // Only while the app is visible; an error stops it until the user refreshes
    Timer {
        interval: 15000
        repeat: true
        running: app.loggedIn && app.applicationActive && app.errorMessage.length === 0
        onTriggered: app.refresh()
    }

    onApplicationActiveChanged: if (applicationActive) refresh()

    Python {
        id: py

        Component.onCompleted: {
            addImportPath(Qt.resolvedUrl("../python/vendor"))
            addImportPath(Qt.resolvedUrl("../python"))

            setHandler("busy", function(running) { app.busy = running })
            setHandler("loggedIn", function(vacuum) {
                app.vacuum = vacuum
                pageStack.replaceAbove(null, Qt.resolvedUrl("pages/StatusPage.qml"))
                call("cleanfish.backend.refresh", [])
            })
            setHandler("status", function(status) {
                app.status = status
                app.statusTime = Qt.formatTime(new Date(), "hh:mm:ss")
                app.errorMessage = ""
            })
            setHandler("loggedOut", function() {
                app.errorMessage = ""
                showLogin()
            })
            setHandler("error", function(code, operation) {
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
