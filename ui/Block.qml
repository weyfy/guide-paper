import QtQuick
// One block of a page: a heading, a numbered step, a "do not" line, a note, the other authority's line, a phone
// number, a knot drawing, a row that opens something, a paragraph or a source; on a plant page also the names,
// a labelled fact, a look-alike ("do not mistake for") with its mark and how bad a mix-up is, and the plant's
// drawing. The pager measures blocks and never splits one: a page ends between two blocks.
Item {
    id: block
    property var b: ({ kind: "text", text: "" })
    property real u: 1
    // false in the pager's measuring copies: they take a drawing's size from the content and never load it, so
    // each picture is decoded and drawn once, on the page in view
    property bool live: true
    signal open(var b)
    implicitHeight: loader.item ? Math.ceil(loader.item.implicitHeight) : 0
    height: implicitHeight

    readonly property var kinds: ({ head: headC, step: stepC, dont: dontC, note: noteC, other: otherC, number: numberC,
                                    knot: knotC, row: rowC, text: textC, source: sourceC, names: namesC, fact: factC,
                                    lookalike: lookC, mark: markC, bad: markC, drawing: drawingC })
    // a label in bold before plain text: the text is escaped, so it never becomes markup
    function labelled(label, text) { return "<b>" + Guide.esc(label) + "</b> " + Guide.esc(text) }
    Loader {
        id: loader
        width: block.width
        sourceComponent: block.kinds[block.b.kind] || textC
    }

    Component {
        id: headC
        Label {
            width: block.width
            topPadding: block.b.small ? 0 : Math.round(12 * block.u)
            text: block.b.text
            font.pixelSize: Math.round((block.b.small ? Theme.text : Theme.big) * block.u)
            font.bold: true
        }
    }
    Component {
        id: stepC
        Item {
            implicitHeight: Math.max(num.implicitHeight, txt.implicitHeight)
            Label {
                id: num
                width: Math.round(76 * block.u)
                wrapMode: Text.NoWrap
                text: block.b.n + "."
                font.pixelSize: Math.round(Theme.text * block.u)
                font.bold: true
            }
            Label {
                id: txt
                x: num.width
                width: block.width - x
                text: block.b.text
                font.pixelSize: Math.round(Theme.text * block.u)
            }
        }
    }
    Component {
        id: dontC
        Item {
            implicitHeight: Math.max(mark.height + mark.y, txt.implicitHeight)
            DontMark { id: mark; u: block.u; y: Math.round(2 * block.u) }
            Label {
                id: txt
                x: Math.round(84 * block.u)
                width: block.width - x
                text: block.b.text
                font.pixelSize: Math.round(Theme.text * block.u)
                font.bold: true
            }
        }
    }
    Component {
        id: noteC
        Item {
            implicitHeight: txt.implicitHeight
            Rectangle { width: Math.round(10 * block.u); height: parent.height; color: Theme.ink }
            Label {
                id: txt
                x: Math.round(30 * block.u)
                width: block.width - x
                text: block.b.text
                font.pixelSize: Math.round(Theme.text * block.u)
            }
        }
    }
    Component {
        id: otherC
        // "German Red Cross: …": the other authority's rule, in a frame, its name in bold on a line of its own.
        Rectangle {
            readonly property int cut: block.b.text.indexOf(": ")
            implicitHeight: col.implicitHeight + Math.round(40 * block.u)
            border.width: Math.round(3 * block.u)
            border.color: Theme.ink
            color: Theme.paper
            Column {
                id: col
                x: Math.round(24 * block.u); y: Math.round(20 * block.u)
                width: parent.width - 2 * x
                Label {
                    width: parent.width
                    text: parent.parent.cut > 0 ? block.b.text.slice(0, parent.parent.cut + 1) : ""
                    visible: text !== ""
                    font.pixelSize: Math.round(Theme.body * block.u)
                    font.bold: true
                }
                Label {
                    width: parent.width
                    // after the name the rule starts a line of its own, so with a capital letter
                    readonly property string rest: parent.parent.cut > 0 ? block.b.text.slice(parent.parent.cut + 2) : block.b.text
                    text: rest.charAt(0).toUpperCase() + rest.slice(1)
                    font.pixelSize: Math.round(Theme.body * block.u)
                }
            }
        }
    }
    Component {
        id: numberC
        Item {
            implicitHeight: Math.max(tel.implicitHeight, txt.implicitHeight)
            Label {
                id: tel
                width: Math.round((block.b.wide ? 420 : 300) * block.u)
                wrapMode: Text.NoWrap
                text: block.b.tel
                font.pixelSize: Math.round((block.b.huge ? Theme.huge : Theme.title) * block.u)
                font.bold: true
            }
            Label {
                id: txt
                x: tel.width
                width: block.width - x
                anchors.verticalCenter: block.b.huge ? tel.verticalCenter : undefined
                topPadding: block.b.huge ? 0 : Math.round(8 * block.u)
                text: block.b.text
                font.pixelSize: Math.round(Theme.body * block.u)
            }
        }
    }
    Component {
        id: knotC
        Column {
            spacing: Math.round(8 * block.u)
            Image {
                width: Math.round(Math.min(block.width, 700 * block.u))
                height: Math.round(width * 0.6)
                source: "pictures/" + block.b.picture + ".png"
                fillMode: Image.PreserveAspectFit
                smooth: true
            }
            Label {
                width: block.width
                text: block.b.text
                font.pixelSize: Math.round(Theme.text * block.u)
                font.bold: true
            }
            Label {
                width: block.width
                text: Guide.ui("knotNote")
                font.pixelSize: Math.round(Theme.small * block.u)
                color: Theme.grey
            }
        }
    }
    Component {
        id: rowC
        RowBtn {
            width: block.width
            u: block.u
            title: block.b.text
            sub: block.b.sub || ""
            rowSize: block.b.compact ? Theme.listRow : Theme.row
            enabled: !block.b.off
            onClicked: block.open(block.b)
        }
    }
    Component {
        id: textC
        Label {
            width: block.width
            text: block.b.text
            font.pixelSize: Math.round((block.b.big ? Theme.text : Theme.body) * block.u)
            font.bold: !!block.b.bold
        }
    }
    Component {
        id: sourceC
        Column {
            spacing: Math.round(2 * block.u)
            Label {
                width: block.width
                text: block.b.text
                font.pixelSize: Math.round(Theme.body * block.u)
                font.bold: true
            }
            Label {
                width: block.width
                text: block.b.sub
                font.pixelSize: Math.round(Theme.small * block.u)
            }
            Label {
                width: block.width
                wrapMode: Text.WrapAnywhere
                text: block.b.link
                font.pixelSize: Math.round(Theme.small * block.u)
            }
        }
    }
    Component {
        id: namesC
        Label {
            width: block.width
            text: block.b.text
            font.pixelSize: Math.round(Theme.body * block.u)
        }
    }
    Component {
        id: factC
        Label {
            width: block.width
            textFormat: Text.StyledText
            text: block.labelled(Guide.ui("lab." + block.b.label), block.b.text)
            font.pixelSize: Math.round(Theme.text * block.u)
        }
    }
    Component {
        id: lookC
        // "Do not mistake for: …", with its own mark, as plain to see as a "do not" line.
        Item {
            implicitHeight: Math.max(mark.height + mark.y, txt.implicitHeight)
            LookMark { id: mark; u: block.u; y: Math.round(2 * block.u) }
            Label {
                id: txt
                x: Math.round(84 * block.u)
                width: block.width - x
                text: Guide.ui("lookalike") + " " + block.b.text
                font.pixelSize: Math.round(Theme.text * block.u)
                font.bold: true
            }
        }
    }
    Component {
        id: markC
        // the mark that tells the two apart, and how bad a mix-up is: under the look-alike, behind a bar
        Item {
            implicitHeight: txt.implicitHeight
            Rectangle { x: Math.round(25 * block.u); width: Math.round(10 * block.u); height: parent.height; color: Theme.ink }
            Label {
                id: txt
                x: Math.round(84 * block.u)
                width: block.width - x
                textFormat: Text.StyledText
                text: block.labelled(Guide.ui(block.b.kind), block.b.text)
                font.pixelSize: Math.round(Theme.text * block.u)
            }
        }
    }
    Component {
        id: drawingC
        // A plant drawing at its own size (dot for dot at u = 1), smaller only when the column is narrower.
        Column {
            spacing: Math.round(6 * block.u)
            readonly property real k: Math.min(block.u, block.width / Math.max(1, block.b.w))
            Image {
                width: Math.round(block.b.w * parent.k)
                height: Math.round(block.b.h * parent.k)
                source: block.live ? "plants/" + block.b.file + ".png" : ""
                sourceSize.width: block.b.w
                sourceSize.height: block.b.h
                fillMode: Image.PreserveAspectFit
                asynchronous: false
                cache: false
                smooth: true
            }
            // which plant it shows (a page can hold the drawing of a look-alike too), then whose plate it is
            Label {
                width: block.width
                text: block.b.plant.charAt(0).toUpperCase() + block.b.plant.slice(1) + ". " + Guide.ui("drawing") + " " + block.b.short + ", " + Guide.ui("publicDomain")
                font.pixelSize: Math.round(Theme.small * block.u)
                color: Theme.grey
            }
        }
    }
}
