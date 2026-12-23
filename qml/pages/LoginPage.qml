import QtQuick 2.6
import Sailfish.Silica 1.0

/* Login with the account of the manufacturer's app. Nothing is stored. */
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
                              region: regions[region.currentIndex] })
    }

    SilicaFlickable {
        anchors.fill: parent
        contentHeight: column.height + Theme.paddingLarge

        PullDownMenu {
            MenuItem {
                enabled: app.ready && !app.busy
                text: qsTr("Try with a demo robot")
                onClicked: app.login("demo", {})
            }
        }

        Column {
            id: column
            width: parent.width
            spacing: Theme.paddingMedium

            PageHeader { title: qsTr("Log in") }

            Label {
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                wrapMode: Text.Wrap
                font.pixelSize: Theme.fontSizeSmall
                color: Theme.highlightColor
                text: qsTr("Use the account of the Dreamehome app. This test version stores " +
                           "nothing: you have to log in again after closing it.")
            }

            TextField {
                id: user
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
                menu: ContextMenu {
                    MenuItem { text: qsTr("Europe") }
                    MenuItem { text: qsTr("USA") }
                    MenuItem { text: qsTr("Singapore") }
                    MenuItem { text: qsTr("Russia") }
                    MenuItem { text: qsTr("China") }
                }
            }

            Label {
                visible: text.length > 0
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
}
