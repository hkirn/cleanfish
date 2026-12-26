import QtQuick 2.6
import Sailfish.Silica 1.0

/* Login with the account of the manufacturer's app or with the saved login. */
Page {
    id: page
    allowedOrientations: Orientation.All

    readonly property var regions: ["eu", "us", "sg", "ru", "cn"]
    readonly property bool complete: app.ready && !app.busy
                                     && user.text.length > 0 && password.text.length > 0

    /** Start the login if the form is complete. */
    function submit() {
        if (!complete) return
        Qt.inputMethod.hide()
        app.login("dreame", { username: user.text, password: password.text,
                              region: regions[region.currentIndex] }, keep.checked)
    }

    SilicaFlickable {
        anchors.fill: parent
        contentHeight: column.height + Theme.paddingLarge

        PullDownMenu {
            MenuItem {
                enabled: app.ready && !app.busy
                text: qsTr("Try with a demo robot")
                onClicked: app.login("demo", {}, false)
            }
        }

        Column {
            id: column
            width: parent.width
            visible: !app.restoring
            spacing: Theme.paddingMedium

            PageHeader { title: qsTr("Log in") }

            // the saved login could not be used: explain it and offer to try again
            Label {
                visible: app.savedLogin && text.length > 0
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                wrapMode: Text.Wrap
                color: Theme.highlightColor
                text: app.errorMessage
            }
            Button {
                visible: app.savedLogin
                enabled: app.ready && !app.busy
                anchors.horizontalCenter: parent.horizontalCenter
                text: qsTr("Use saved login")
                onClicked: app.restore(true)
            }

            Label {
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                wrapMode: Text.Wrap
                font.pixelSize: Theme.fontSizeSmall
                color: Theme.highlightColor
                text: qsTr("Use the account of the Dreamehome app. The robot has to be set up " +
                           "there first.")
            }
            Label {
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                wrapMode: Text.Wrap
                font.pixelSize: Theme.fontSizeSmall
                color: Theme.highlightColor
                text: qsTr("Unofficial app, not affiliated with Dreame. Use at your own risk.")
            }

            TextField {
                id: user
                text: app.account.username || ""
                label: qsTr("E-mail address or phone number")
                placeholderText: label
                inputMethodHints: Qt.ImhEmailCharactersOnly | Qt.ImhNoAutoUppercase
                                  | Qt.ImhNoPredictiveText
                EnterKey.iconSource: "image://theme/icon-m-enter-next"
                EnterKey.onClicked: password.focus = true
            }

            PasswordField {
                id: password
                EnterKey.enabled: page.complete
                EnterKey.iconSource: "image://theme/icon-m-enter-accept"
                EnterKey.onClicked: page.submit()
            }

            ComboBox {
                id: region
                label: qsTr("Region")
                currentIndex: Math.max(0, page.regions.indexOf(app.account.region))
                menu: ContextMenu {
                    MenuItem { text: qsTr("Europe") }
                    MenuItem { text: qsTr("USA") }
                    MenuItem { text: qsTr("Singapore") }
                    MenuItem { text: qsTr("Russia") }
                    MenuItem { text: qsTr("China") }
                }
            }

            TextSwitch {
                id: keep
                checked: true
                text: qsTr("Stay logged in")
                description: qsTr("Stores the login encrypted in Sailfish Secrets, but never " +
                                  "your password.")
            }

            Label {
                visible: !app.savedLogin && text.length > 0
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                wrapMode: Text.Wrap
                color: Theme.errorColor
                text: app.errorMessage
            }

            Button {
                anchors.horizontalCenter: parent.horizontalCenter
                enabled: page.complete
                text: qsTr("Log in")
                onClicked: page.submit()
            }

            BusyIndicator {
                anchors.horizontalCenter: parent.horizontalCenter
                size: BusyIndicatorSize.Medium
                running: app.busy
            }
        }
        VerticalScrollDecorator { }
    }

    BusyLabel {
        running: app.restoring
        text: qsTr("Logging in…")
    }
}
