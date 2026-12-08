pragma Singleton
import QtQuick
import "Content.js" as C
// The content (Content.js, made at build from content/ by tools/content.py) and the chosen language.
QtObject {
    readonly property var data: C.guide
    readonly property string lang: Prefs.lang === "en" ? "en" : "de"
    readonly property var sourceById: {
        const m = {}
        for (const s of data.sources) m[s.id] = s
        return m
    }
    // The text of a {de, en} pair in the chosen language.
    function t(o) { return o ? (o[lang] !== undefined ? o[lang] : o.de) : "" }
    function ui(key) { return t(data.ui[key]) }
    // Text made safe for a StyledText label: no "<" or "&" of the content becomes markup.
    function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;") }
    function topic(id) { return data.topics[id] || null }
    function chapter(id) {
        for (const c of data.chapters) if (c.id === id) return c
        return null
    }
    // The short names of the sources of these blocks, each once, in order.
    function shortNames(blocks) {
        const seen = [], out = []
        for (const b of blocks) for (const id of (b.sources || [])) {
            const s = sourceById[id]
            const name = s ? s.short : id
            if (seen.indexOf(name) < 0) { seen.push(name); out.push(name) }
        }
        return out.join(", ")
    }
}
