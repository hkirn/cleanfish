import QtQuick 2.6
import Sailfish.Silica 1.0

/* When parts have to be replaced or, like the sensors, cleaned; cleaning of the washboard. */
Page {
    id: page
    allowedOrientations: Orientation.All

    readonly property var parts: app.status.consumables || ({})

    SilicaListView {
        anchors.fill: parent
        header: PageHeader { title: qsTr("Maintenance") }
        spacing: Theme.paddingLarge
        // a new model only when the list of names changes, not with every status
        property string names: Object.keys(page.parts).join(",")
        model: names ? names.split(",") : []

        delegate: Card {
            id: card
            readonly property var part: page.parts[modelData] || ({})
            readonly property bool low: part.percent !== undefined && part.percent !== null
                                        && part.percent <= 10
            title: app.readable(modelData)
            value: app.amount(part.percent, "%")
            BatteryBar {
                width: parent.width
                soc: part.percent
                low: card.low
            }
            Label {
                font.pixelSize: Theme.fontSizeExtraSmall
                color: Theme.secondaryHighlightColor
                text: qsTr("%1 of operation left").arg(app.amount(part.hours, "h"))
            }
        }
        footer: Column {
            visible: !!app.status.can_clean_station
            width: parent.width
            height: visible ? implicitHeight : 0
            topPadding: Theme.paddingLarge
            bottomPadding: Theme.paddingLarge
            spacing: Theme.paddingMedium
            Button {
                anchors.horizontalCenter: parent.horizontalCenter
                preferredWidth: Theme.buttonWidthLarge
                enabled: app.can("clean_station")
                text: qsTr("Clean the washboard")
                onClicked: pageStack.push(Qt.resolvedUrl("CleanStationPage.qml"))
            }
            Label {
                visible: !app.can("clean_station")
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.Wrap
                font.pixelSize: Theme.fontSizeExtraSmall
                color: Theme.secondaryHighlightColor
                text: qsTr("Possible while the robot is in its station and has nothing to do.")
            }
        }
        VerticalScrollDecorator { }
    }
}
