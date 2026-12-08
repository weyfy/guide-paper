import QtQuick
// Sources and licences: how the text was made, the licences, then every source with its link and the date read.
Item {
    id: page
    property real u: 1
    property bool landscape: false
    signal back
    signal home
    readonly property real m: Math.round(Theme.margin * u)
    readonly property var blocks: {
        const lang = Guide.lang
        const out = [
            { kind: "text", text: Guide.ui("rules"), bold: true },
            { kind: "text", text: Guide.ui("course"), bold: true },
            { kind: "text", text: Guide.ui("howMade") },
            { kind: "text", text: Guide.ui("licenceText") },
            { kind: "text", text: Guide.ui("licenceCode") + " " + Guide.ui("drawings") }
        ]
        for (const kind of ["copy", "check"]) {
            out.push({ kind: "head", text: Guide.ui(kind === "copy" ? "copyHead" : "checkHead") })
            for (const s of Guide.data.sources) {
                if (s.kind !== kind) continue
                const licence = Guide.data.ui["lic." + s.licence] ? Guide.ui("lic." + s.licence) : s.licence
                const sub = [s.publisher, s.section, licence, Guide.ui("read") + " " + s.date].filter(x => x).join(" · ")
                out.push({ kind: "source", text: s.short + ": " + s.title, sub: sub, link: s.link })
            }
        }
        // each plant drawing: the plant, the author and work, the year, public domain, the file page
        out.push({ kind: "head", text: Guide.ui("plantDrawingsHead") })
        for (const f in Guide.data.drawings) {
            const d = Guide.data.drawings[f]
            out.push({ kind: "source", text: Guide.t(d.plant) + ": " + d.author + ", " + d.work,
                       sub: [d.year, Guide.ui("publicDomain")].join(" · "), link: d.page })
        }
        return out
    }
    Bar {
        id: bar
        x: page.m; y: Math.round(40 * page.u)
        width: page.width - 2 * page.m
        u: page.u
        title: Guide.ui("sources")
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
        blocks: page.blocks
    }
    PageBar {
        id: pageBar
        x: page.m; y: page.height - height - Math.round(40 * page.u)
        width: page.width - 2 * page.m
        u: page.u
        pager: pager
    }
}
