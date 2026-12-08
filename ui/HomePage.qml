import QtQuick
// The first page: the emergency numbers always in view, the two notes, the chapters and the sources.
// Upright the parts stand one under the other; on its side the numbers stand left, the rows right.
Item {
    id: page
    property real u: 1
    property bool landscape: false
    signal open(string view, string ref)
    signal turn
    signal language
    signal closeApp
    readonly property real m: Math.round(Theme.margin * u)
    readonly property real colW: landscape ? Math.floor((width - 3 * m) / 2) : width - 2 * m
    readonly property var numbers: Guide.topic("numbers").items.filter(it => ["112", "110", "116117"].indexOf(it.tel) >= 0)
    readonly property var rows: {
        const lang = Guide.lang, out = []
        for (const id of ["numbers", "call"]) out.push({ kind: "row", view: "topic", ref: id, text: Guide.t(Guide.topic(id).title) })
        for (const c of Guide.data.chapters) {
            if (c.id === "start") continue
            out.push({ kind: "row", view: "chapter", ref: c.id, text: Guide.t(c.title), sub: c.soon ? Guide.t(c.soon) : "", off: !!c.soon })
        }
        out.push({ kind: "row", view: "sources", ref: "", text: Guide.ui("sources") })
        return out
    }

    Item {
        id: top
        x: page.m; y: Math.round(40 * page.u)
        width: page.width - 2 * page.m
        height: Math.max(head.implicitHeight, buttons.height)
        Column {
            id: head
            width: buttons.x - Math.round(28 * page.u)
            Label { width: parent.width; text: Guide.ui("app"); font.pixelSize: Math.round(Theme.title * page.u); font.bold: true }
            Label { width: parent.width; text: Guide.ui("subtitle"); font.pixelSize: Math.round(Theme.body * page.u) }
        }
        Row {
            id: buttons
            anchors.right: parent.right
            spacing: Math.round(20 * page.u)
            Btn { u: page.u; text: Guide.ui("language"); onClicked: page.language() }
            Btn { u: page.u; text: Guide.ui("turn"); onClicked: page.turn() }
            Btn { u: page.u; text: Guide.ui("close"); onClicked: page.closeApp() }
        }
    }

    Column {
        id: areaA
        x: page.m; y: top.y + top.height + page.m
        width: page.colW
        spacing: Math.round(Theme.gap * page.u)
        Rectangle {
            width: parent.width
            height: nums.implicitHeight + Math.round(56 * page.u)
            border.width: Math.round(Theme.outline * page.u)
            border.color: Theme.ink
            Column {
                id: nums
                x: Math.round(28 * page.u); y: Math.round(28 * page.u)
                width: parent.width - 2 * x
                spacing: Math.round(20 * page.u)
                Repeater {
                    model: page.numbers
                    Block {
                        width: nums.width
                        u: page.u
                        b: ({ kind: "number", tel: modelData.tel, text: Guide.t(modelData), huge: modelData.tel === "112", wide: true })
                    }
                }
            }
        }
        Label {
            width: parent.width
            text: Guide.ui("course")
            font.pixelSize: Math.round(Theme.text * page.u)
            font.bold: true
        }
        Label {
            width: parent.width
            text: Guide.ui("rules")
            font.pixelSize: Math.round(Theme.body * page.u)
        }
    }

    Column {
        id: areaB
        x: page.landscape ? 2 * page.m + page.colW : page.m
        y: page.landscape ? areaA.y : areaA.y + areaA.height + page.m
        width: page.colW
        spacing: Math.round(20 * page.u)
        Repeater {
            model: page.rows
            Block {
                width: areaB.width
                u: page.u
                b: modelData
                onOpen: (blk) => page.open(blk.view, blk.ref)
            }
        }
    }
}
