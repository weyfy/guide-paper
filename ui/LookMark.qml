import QtQuick
// The mark of a "do not mistake for" line: a black square with a white "not equal" sign, as large as the mark of
// a "do not" line and plainly not the same.
Rectangle {
    id: m
    property real u: 1
    width: Math.round(60 * u); height: width
    color: Theme.ink
    Repeater {
        model: [-9, 9]
        Rectangle {
            anchors.centerIn: parent
            anchors.verticalCenterOffset: Math.round(modelData * m.u)
            width: Math.round(40 * m.u); height: Math.round(7 * m.u)
            color: Theme.paper
        }
    }
    Rectangle {
        anchors.centerIn: parent
        width: Math.round(46 * m.u); height: Math.round(7 * m.u)
        color: Theme.paper
        rotation: -60
        antialiasing: true
    }
}
