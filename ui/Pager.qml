import QtQuick
// Lays blocks out page by page in one column (upright) or two (on its side); it never scrolls. It measures each
// block at the column's width, then fills a column until the next block does not fit, and starts the next
// column or page there. A heading or a note stays with the block after it; a heading also with what that block
// keeps (a heading over a note and a step does not stay alone at a column's foot). A look-alike line stays with
// its mark and the mark with how bad a mix-up is (all its how-bad lines); a look-alike's drawing, right below its line, stays with both (with
// the first mark only when the whole group is taller than a column), so it never stands on a page without the
// words that name it. On its side, a look-alike group taller than a column starts a page, so that its two columns
// hold it whole. Back and Next turn the pages.
Item {
    id: pager
    property var blocks: []
    property real u: 1
    property int columns: 1
    property real gapSize: Theme.gap  // design pixels between two blocks
    readonly property real gap: Math.round(gapSize * u)
    readonly property real gutter: Math.round(Theme.margin * u)
    property int page: 0
    property var slots: [[0, 0]]  // [first, end) of each column, page after page
    readonly property int count: Math.max(1, Math.ceil(slots.length / columns))
    readonly property real colWidth: Math.floor((width - (columns - 1) * gutter) / columns)
    // The blocks on the page in view.
    readonly property var shown: {
        const out = []
        for (const r of slots.slice(page * columns, page * columns + columns))
            for (let i = r[0]; i < r[1]; i++) out.push(blocks[i])
        return out
    }
    signal open(var block)

    function next() { if (page < count - 1) page++ }
    function prev() { if (page > 0) page-- }
    function heightOf(i) { const it = mrep.count === blocks.length ? mrep.itemAt(i) : null; return it ? it.implicitHeight : 0 }
    // the drawing of a look-alike: right below the look-alike's line
    function lookDrawing(i) { return blocks[i].kind === "drawing" && i > 0 && blocks[i - 1].kind === "lookalike" }
    // a how-bad line with another one below it (a look-alike group with two or more)
    function moreBad(i) { return blocks[i].kind === "bad" && i + 1 < blocks.length && blocks[i + 1].kind === "bad" }
    function keepsNext(i) {
        const k = blocks[i].kind
        return (k === "head" || k === "note" || k === "lookalike" || k === "mark" || lookDrawing(i) || moreBad(i))
               && i + 1 < blocks.length
    }
    function chains(i) {
        const k = blocks[i].kind
        return k === "head" || k === "lookalike" || k === "mark" || lookDrawing(i) || moreBad(i)
    }
    // The height block i needs at the end of a column: its own, and what it keeps with it.
    // whole: the full chain, also when it is taller than a column.
    function needOf(i, whole) {
        const h = heightOf(i)
        if (!keepsNext(i)) return h
        if (!chains(i)) return h + gap + heightOf(i + 1)
        const all = h + gap + needOf(i + 1, whole)
        // a group taller than a column: the look-alike's drawing keeps at least its first mark
        return !whole && lookDrawing(i) && all > height ? h + gap + heightOf(i + 1) : all
    }
    function repage() {
        const n = blocks.length, avail = height, out = []
        let first = 0, used = 0
        for (let i = 0; i < n; i++) {
            const h = heightOf(i)
            // the first mark below a look-alike's drawing: the line above it made room for it
            const need = i > 1 && lookDrawing(i - 1) ? h : needOf(i)
            // a look-alike group taller than a column starts a screen page, so that its columns show it whole
            const tall = columns > 1 && blocks[i].kind === "lookalike" && needOf(i, true) > avail
            if (tall && (i > first || out.length % columns !== 0)) {
                out.push([first, i])
                while (out.length % columns !== 0) out.push([i, i])
                first = i; used = 0
            } else if (i > first && used + gap + need > avail) { out.push([first, i]); first = i; used = 0 }
            used = i > first ? used + gap + h : h
        }
        out.push([first, n])
        slots = out
        if (page > count - 1) page = count - 1
    }
    onColWidthChanged: Qt.callLater(repage)
    onHeightChanged: Qt.callLater(repage)
    onBlocksChanged: { page = 0; Qt.callLater(repage) }

    // The measuring copies: never shown.
    Column {
        id: measure
        visible: false
        width: pager.colWidth
        Repeater {
            id: mrep
            model: pager.blocks.length
            Block {
                width: pager.colWidth
                u: pager.u
                live: false
                b: pager.blocks[index]
                onImplicitHeightChanged: Qt.callLater(pager.repage)
            }
        }
    }

    Row {
        spacing: pager.gutter
        Repeater {
            model: pager.columns
            Column {
                id: col
                readonly property var range: pager.slots[pager.page * pager.columns + index] || [0, 0]
                width: pager.colWidth
                spacing: pager.gap
                Repeater {
                    model: col.range[1] - col.range[0]
                    Block {
                        width: pager.colWidth
                        u: pager.u
                        b: pager.blocks[col.range[0] + index]
                        onOpen: (blk) => pager.open(blk)
                    }
                }
            }
        }
    }
}
