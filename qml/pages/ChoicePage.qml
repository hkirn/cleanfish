import QtQuick 2.6
import Sailfish.Silica 1.0

/* Choice of a value for a setting of the robot. */
Page {
    id: page
    allowedOrientations: Orientation.All

    property string setting     // key of status.choices
    property string title
    property string current     // value the robot has now
    property var values: []     // copied, a refresh must not change the open list
    property var label: function(value) { return value }    // value -> translated text

    SilicaListView {
        anchors.fill: parent
        header: PageHeader { title: page.title }
        model: page.values

        delegate: BackgroundItem {
            id: item
            onClicked: {
                if (modelData !== page.current) app.change(page.setting, modelData)
                pageStack.pop()
            }
            Label {
                x: Theme.horizontalPageMargin
                width: parent.width - 2 * x
                anchors.verticalCenter: parent.verticalCenter
                truncationMode: TruncationMode.Fade
                highlighted: modelData === page.current || item.highlighted
                text: page.label(modelData)
            }
        }
        VerticalScrollDecorator { }
    }
}
