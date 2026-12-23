import QtQuick 2.6
import Sailfish.Silica 1.0

/* Versions and details of the robot. */
Page {
    allowedOrientations: Orientation.All

    SilicaFlickable {
        anchors.fill: parent
        contentHeight: column.height + Theme.paddingLarge

        PullDownMenu {
            MenuItem {
                text: qsTr("Licenses")
                onClicked: pageStack.push(Qt.resolvedUrl("LicensesPage.qml"))
            }
        }

        Column {
            id: column
            width: parent.width

            PageHeader { title: qsTr("About") }

            Label {
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                wrapMode: Text.Wrap
                font.pixelSize: Theme.fontSizeSmall
                color: Theme.highlightColor
                text: qsTr("Unofficial app for robot vacuums of the Dreamehome cloud, not " +
                           "affiliated with Dreame.")
            }

            SectionHeader { text: qsTr("Robot") }
            DetailItem { label: qsTr("Model"); value: app.robot.model || "–" }
            DetailItem { label: qsTr("Firmware"); value: app.robot.firmware || "–" }

            SectionHeader { text: qsTr("Software") }
            DetailItem { label: "Cleanfish"; value: app.versions.app || "–" }
            DetailItem { label: "python-dreame-client"; value: app.versions.library || "–" }
            DetailItem { label: "Python"; value: app.versions.python || "–" }
        }
        VerticalScrollDecorator { }
    }
}
