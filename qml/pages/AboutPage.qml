import QtQuick 2.6
import Sailfish.Silica 1.0

/* Versions, details of the robot and licenses. */
Page {
    allowedOrientations: Orientation.All

    SilicaFlickable {
        anchors.fill: parent
        contentHeight: column.height + Theme.paddingLarge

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
            SectionHeader { text: qsTr("Use at your own risk") }
            Label {
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                wrapMode: Text.Wrap
                font.pixelSize: Theme.fontSizeSmall
                color: Theme.highlightColor
                text: qsTr("The app controls a real device. Make sure that nobody and nothing can " +
                           "be harmed before you start it from afar. Dreame can change or block " +
                           "the interface at any time. There is no warranty.")
            }

            SectionHeader { text: qsTr("Robot") }
            DetailItem { label: qsTr("Model"); value: app.robot.model || "–" }
            DetailItem { label: qsTr("Firmware"); value: app.robot.firmware || "–" }

            SectionHeader { text: qsTr("Software") }
            DetailItem { label: "Cleanfish"; value: app.versions.app || "–" }
            DetailItem { label: "python-dreame-client"; value: app.versions.library || "–" }
            DetailItem { label: "Python"; value: app.versions.python || "–" }

            SectionHeader { text: qsTr("Licenses") }
            Label {
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                wrapMode: Text.Wrap
                font.pixelSize: Theme.fontSizeSmall
                color: Theme.highlightColor
                text: qsTr("Cleanfish is free software under the MIT license. The access to the " +
                           "cloud is based on the project dreame-vacuum by Tasshack, also under " +
                           "the MIT license.")
            }
            LinkItem {
                text: qsTr("All licenses")
                onClicked: pageStack.push(Qt.resolvedUrl("LicensesPage.qml"))
            }
        }
        VerticalScrollDecorator { }
    }
}
