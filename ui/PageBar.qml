import QtQuick
// The foot of a page with more than one page: Previous page, "Page 1 of 3", Next page.
Item {
    id: pb
    property Item pager
    property real u: 1
    implicitHeight: Math.round(Theme.touch * u)
    visible: pager && pager.count > 1
    Btn {
        u: pb.u
        text: "‹ " + Guide.ui("prev")
        enabled: pb.pager && pb.pager.page > 0
        onClicked: pb.pager.prev()
    }
    Label {
        anchors.centerIn: parent
        wrapMode: Text.NoWrap
        text: pb.pager ? Guide.ui("page") + " " + (pb.pager.page + 1) + " " + Guide.ui("of") + " " + pb.pager.count : ""
        font.pixelSize: Math.round(Theme.body * pb.u)
    }
    Btn {
        u: pb.u
        anchors.right: parent.right
        text: Guide.ui("nextPage") + " ›"
        enabled: pb.pager && pb.pager.page < pb.pager.count - 1
        onClicked: pb.pager.next()
    }
}
