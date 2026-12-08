import QtQuick
// A plain e-ink button: black frame, no animation; black while pressed.
Rectangle {
    id: b
    property alias text: label.text
    property real u: 1
    signal clicked
    readonly property bool filled: area.pressed && enabled

    implicitWidth: Math.round(Math.max(label.implicitWidth + 48 * u, Theme.touch * u))
    implicitHeight: Math.round(Theme.touch * u)
    radius: Math.round(10 * u)
    border.width: Math.round(Theme.outline * u)
    border.color: enabled ? Theme.ink : Theme.frame
    color: filled ? Theme.ink : Theme.paper

    Label {
        id: label
        anchors.centerIn: parent
        wrapMode: Text.NoWrap
        font.pixelSize: Math.round(Theme.body * b.u)
        font.bold: true
        color: !b.enabled ? Theme.grey : (b.filled ? Theme.paper : Theme.ink)
    }
    MouseArea {
        id: area
        anchors.fill: parent
        enabled: b.enabled
        onClicked: b.clicked()
    }
}
