import QtQuick
// The top of a page: Back, the title, Start.
Item {
    id: bar
    property string title: ""
    property real u: 1
    signal back
    signal home
    implicitHeight: Math.max(backBtn.height, label.implicitHeight)
    Btn {
        id: backBtn
        u: bar.u
        text: "‹ " + Guide.ui("back")
        onClicked: bar.back()
    }
    Label {
        id: label
        x: backBtn.width + Math.round(28 * bar.u)
        width: homeBtn.x - x - Math.round(28 * bar.u)
        anchors.verticalCenter: implicitHeight < backBtn.height ? backBtn.verticalCenter : undefined
        text: bar.title
        font.pixelSize: Math.round(Theme.title * bar.u)
        font.bold: true
    }
    Btn {
        id: homeBtn
        u: bar.u
        anchors.right: parent.right
        text: Guide.ui("home")
        onClicked: bar.home()
    }
}
