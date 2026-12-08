import QtQuick
// A chapter: its topics as large rows, in groups under small headings where the chapter has them.
Item {
    id: page
    property real u: 1
    property bool landscape: false
    property string chapterId: ""
    signal open(string view, string ref)
    signal back
    signal home
    readonly property real m: Math.round(Theme.margin * u)
    readonly property var chapter: Guide.chapter(chapterId)
    readonly property var blocks: {
        const lang = Guide.lang
        if (!chapter) return []
        if (chapter.soon) return [{ kind: "text", text: Guide.t(chapter.soon), big: true }]
        const out = []
        for (const id of chapter.topics) {
            // a group heading before its first topic ("To eat", "Poisonous: know these")
            for (const h of (chapter.heads || [])) if (h.before === id) out.push({ kind: "head", text: Guide.t(h), small: true })
            out.push({ kind: "row", view: "topic", ref: id, text: Guide.t(Guide.topic(id).title), compact: true })
        }
        return out
    }
    Bar {
        id: bar
        x: page.m; y: Math.round(40 * page.u)
        width: page.width - 2 * page.m
        u: page.u
        title: page.chapter ? Guide.t(page.chapter.title) : ""
        onBack: page.back()
        onHome: page.home()
    }
    Pager {
        id: pager
        objectName: "pager"
        x: page.m; y: bar.y + bar.height + page.m
        width: page.width - 2 * page.m
        height: pageBar.y - y - page.m
        u: page.u
        columns: page.landscape ? 2 : 1
        gapSize: Theme.listGap  // a chapter of 15 topics fits one page
        blocks: page.blocks
        onOpen: (blk) => page.open(blk.view, blk.ref)
    }
    PageBar {
        id: pageBar
        x: page.m; y: page.height - height - Math.round(40 * page.u)
        width: page.width - 2 * page.m
        u: page.u
        pager: pager
    }
}
