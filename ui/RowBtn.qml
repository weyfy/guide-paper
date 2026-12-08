import QtQuick
// A large row that opens a chapter or a topic. A row that is not there yet is grey and does nothing.
Rectangle {
    id: r
    property string title: ""
    property string sub: ""
    property real u: 1
    property real rowSize: Theme.row  // the least height in design pixels
    signal clicked
    readonly property bool filled: area.pressed && enabled

    implicitHeight: Math.round(Math.max(rowSize * u, col.implicitHeight + 40 * u))
    radius: Math.round(10 * u)
    border.width: Math.round(Theme.outline * u)
    border.color: enabled ? Theme.ink : Theme.frame
    color: filled ? Theme.ink : Theme.paper

    Column {
        id: col
        x: Math.round(32 * r.u)
        width: r.width - x - arrow.width - 48 * r.u
        anchors.verticalCenter: parent.verticalCenter
        spacing: Math.round(4 * r.u)
        Label {
            width: parent.width
            text: r.title
            font.pixelSize: Math.round(Theme.big * r.u)
            font.bold: true
            color: !r.enabled ? Theme.grey : (r.filled ? Theme.paper : Theme.ink)
        }
        Label {
            width: parent.width
            visible: r.sub !== ""
            text: r.sub
            font.pixelSize: Math.round(Theme.body * r.u)
            color: !r.enabled ? Theme.grey : (r.filled ? Theme.paper : Theme.ink)
        }
    }
    Label {
        id: arrow
        visible: r.enabled
        anchors.right: parent.right; anchors.rightMargin: Math.round(32 * r.u)
        anchors.verticalCenter: parent.verticalCenter
        wrapMode: Text.NoWrap
        text: "›"
        font.pixelSize: Math.round(Theme.title * r.u)
        font.bold: true
        color: r.filled ? Theme.paper : Theme.ink
    }
    MouseArea {
        id: area
        anchors.fill: parent
        enabled: r.enabled
        onClicked: r.clicked()
    }
}
