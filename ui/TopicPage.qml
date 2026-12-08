import QtQuick
// A topic: its title, then numbered steps, "do not" lines, notes and the other authority's line, page by page (a
// plant: its names, its drawing, the facts, each look-alike with its mark and how bad, the warnings); the short
// names of the sources of the page in view at the foot.
Item {
    id: page
    property real u: 1
    property bool landscape: false
    property string topicId: ""
    signal back
    signal home
    readonly property real m: Math.round(Theme.margin * u)
    readonly property var topic: Guide.topic(topicId)
    // Steps are numbered from 1 under each heading.
    readonly property var blocks: {
        const lang = Guide.lang, out = []
        if (!topic) return out
        let n = 0
        for (const it of topic.items) {
            if (it.head) { n = 0; out.push({ kind: "head", text: Guide.t(it.head) }); continue }
            if (it.drawing) {
                const d = Guide.data.drawings[it.drawing]
                out.push({ kind: "drawing", file: it.drawing, w: d.w, h: d.h, short: d.short, plant: Guide.t(d.plant) })
                continue
            }
            const b = { kind: it.kind, id: it.id, text: Guide.t(it), sources: it.sources, tel: it.tel || "", picture: it.picture || "",
                        label: it.label || "" }
            if (it.kind === "step") b.n = ++n
            if (it.kind === "number") b.wide = true
            out.push(b)
        }
        return out
    }
    Bar {
        id: bar
        x: page.m; y: Math.round(40 * page.u)
        width: page.width - 2 * page.m
        u: page.u
        title: page.topic ? Guide.t(page.topic.title) : ""
        onBack: page.back()
        onHome: page.home()
    }
    Pager {
        id: pager
        objectName: "pager"
        x: page.m; y: bar.y + bar.height + page.m
        width: page.width - 2 * page.m
        height: foot.y - y - page.m
        u: page.u
        columns: page.landscape ? 2 : 1
        blocks: page.blocks
    }
    // Room for two lines of source names; the test checks that they never need a third.
    Item {
        id: foot
        x: page.m
        width: page.width - 2 * page.m
        height: Math.ceil(2 * footLabel.fontInfo.pixelSize * 1.25)
        y: pageBar.y - height - Math.round(20 * page.u)
        Rectangle { width: parent.width; height: Math.max(1, Math.round(2 * page.u)); color: Theme.ink }
        Label {
            id: footLabel
            objectName: "foot"
            y: Math.round(10 * page.u)
            width: parent.width
            // a page that holds only a drawing has no source of its own (its caption names the plate)
            readonly property string names: Guide.shortNames(pager.shown)
            text: names ? Guide.ui("sourcesLine") + " " + names : ""
            font.pixelSize: Math.round(Theme.small * page.u)
            lineHeight: 1.0
        }
    }
    PageBar {
        id: pageBar
        x: page.m; y: page.height - height - Math.round(40 * page.u)
        width: page.width - 2 * page.m
        u: page.u
        pager: pager
    }
}
