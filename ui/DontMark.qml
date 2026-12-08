import QtQuick
// The mark of a "do not" line: a black square with a white cross.
Rectangle {
    id: m
    property real u: 1
    width: Math.round(60 * u); height: width
    color: Theme.ink
    Repeater {
        model: [45, -45]
        Rectangle {
            anchors.centerIn: parent
            width: Math.round(44 * m.u); height: Math.round(9 * m.u)
            color: Theme.paper
            rotation: modelData
            antialiasing: true
        }
    }
}
