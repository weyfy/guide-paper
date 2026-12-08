import QtQuick
import QtTest
import "../ui"

// Loads ui/main.qml at the tablet's size and opens every page: the first page, each chapter, each topic page by
// page, the sources page by page; in German and English, upright and on its side. On every page: nothing lies
// outside the screen or outside its pager, no text is under 30 px, every button is a finger target, the foot
// of a topic needs at most two lines, and nothing can scroll. The step with 112 of each topic or heading marked
// "call" is drawn on the topic's first page, or on its heading's page. Every picture on a page has loaded. On the
// page of a plant to eat, its first look-alike line stands on the screen page of its drawing or the page right
// after it; a look-alike's drawing stands on the page of its look-alike line and first mark, and no page of a
// plant shows only drawings; a poisonous plant's title line says so.
Item {
    id: screen
    width: 1620; height: 2160

    Loader { id: main; anchors.fill: parent; source: "../ui/main.qml" }

    TestCase {
        name: "Pages"
        when: windowShown && main.status === Loader.Ready

        property var app: null

        function find(item, name) {
            if (item.objectName === name) return item
            for (let i = 0; i < item.children.length; i++) {
                const f = find(item.children[i], name)
                if (f) return f
            }
            return null
        }
        // Every visible item under `item`, the item itself first.
        function shown(item, out) {
            if (!item.visible || item.opacity === 0) return out
            out.push(item)
            for (let i = 0; i < item.children.length; i++) shown(item.children[i], out)
            return out
        }
        function settle() { wait(0); wait(0); wait(20) }
        function open(view, ref) { app.home(); if (view !== "home") app.go(view, ref); settle() }
        function where() { return Prefs.lang + " turn " + Prefs.turn + " " + app.view + " " + app.ref }

        // The checks on the page in view.
        function checkPage(label) {
            const page = find(app, "pages").item
            verify(page, label + ": a page is loaded")
            const W = app.width, H = app.height
            for (const it of shown(page, [])) {
                verify(!(it instanceof Flickable), label + ": a scroll area")
                if (it.width === 0 && it.height === 0) continue
                const p = it.mapToItem(app, 0, 0)
                verify(p.x >= -0.5 && p.y >= -0.5 && p.x + it.width <= W + 0.5 && p.y + it.height <= H + 0.5,
                       label + ": " + it + " " + (it.text || "") + " lies outside the screen at " + Math.round(p.x) + ","
                       + Math.round(p.y) + " " + Math.round(it.width) + "x" + Math.round(it.height))
                if (it instanceof Text) {
                    verify(it.font.pixelSize >= 30, label + ": text under 30 px: " + it.text)
                    if (it.wrapMode === Text.NoWrap && it.text !== "")
                        verify(it.implicitWidth <= it.width + 1 || it.width === 0 || it.parent.width >= it.implicitWidth,
                               label + ": text cut: " + it.text)
                    verify(it.contentHeight <= it.height + 1, label + ": text taller than its place: " + it.text)
                }
                if (it instanceof Image && it.source != "")
                    verify(it.status === Image.Ready && it.paintedWidth > 0,
                           label + ": picture not shown: " + it.source)
                if (it instanceof MouseArea && it.enabled)
                    verify(it.width >= 80 && it.height >= 80, label + ": button under 80 px: " + it.parent)
            }
            const pager = find(page, "pager")
            if (pager) {
                const top = pager.mapToItem(app, 0, 0).y
                for (const it of shown(pager, [])) {
                    if (it.height === 0) continue
                    const y = it.mapToItem(app, 0, 0).y
                    verify(y + it.height <= top + pager.height + 0.5,
                           label + ": " + (it.text || it) + " runs past the pager's foot")
                }
            }
            const foot = find(page, "foot")
            if (foot) verify(foot.lineCount <= 2, label + ": the foot needs " + foot.lineCount + " lines: " + foot.text)
            if (foot) verify(foot.text.trim() !== Guide.ui("sourcesLine").trim(), label + ": the foot names no source")
        }
        // Each page of a pager is filled greedily: the next block would not have fitted in a column that ends early,
        // or it starts a look-alike group taller than a column, which starts a screen page. No column ends with a
        // heading.
        function checkGreedy(pager, label) {
            const s = pager.slots
            for (let c = 0; c + 1 < s.length; c++) {
                let used = 0
                for (let i = s[c][0]; i < s[c][1]; i++) used += (i > s[c][0] ? pager.gap : 0) + pager.heightOf(i)
                verify(used <= pager.height, label + ": column " + c + " overflows")
                const next = s[c][1]
                if (pager.columns > 1 && pager.blocks[next].kind === "lookalike" && pager.needOf(next, true) > pager.height) {
                    const start = s.findIndex(r => r[0] === next && r[1] > next)
                    verify(start % pager.columns === 0, label + ": a tall look-alike group starts in column " + start)
                    continue
                }
                const need = pager.needOf(next)
                verify(used + pager.gap + need > pager.height, label + ": column " + c + " ends early")
                verify(pager.blocks[s[c][1] - 1].kind !== "head", label + ": column " + c + " ends with a heading")
            }
        }
        function eachPage(fn) {
            const pager = find(find(app, "pages").item, "pager")
            if (!pager) { fn(0); return 1 }
            checkGreedy(pager, where())
            for (let n = 0; n < pager.count; n++) { pager.page = n; settle(); fn(n) }
            pager.page = 0
            return pager.count
        }
        function everyPage(fn) {
            open("home", ""); fn(where())
            for (const c of Guide.data.chapters) {
                if (c.id === "start") continue
                open("chapter", c.id); eachPage(n => fn(where() + " page " + (n + 1)))
            }
            for (const id of Object.keys(Guide.data.topics)) {
                open("topic", id); eachPage(n => fn(where() + " page " + (n + 1)))
            }
            open("sources", ""); eachPage(n => fn(where() + " page " + (n + 1)))
        }

        function initTestCase() { app = find(main.item, "app"); verify(app) }
        function cleanup() { Prefs.lang = "de"; Prefs.turn = 0; app.home(); settle() }

        function test_firstStartIsGermanAndUpright() {
            compare(Prefs.lang, "de")
            compare(Prefs.turn, 0)
            compare(app.view, "home")
        }

        function test_everyPageInBothLanguagesAndBothWays_data() {
            return [{ tag: "de upright", lang: "de", turn: 0 }, { tag: "en upright", lang: "en", turn: 0 },
                    { tag: "de side", lang: "de", turn: 90 }, { tag: "en side", lang: "en", turn: 90 },
                    { tag: "de upside down", lang: "de", turn: 180 }, { tag: "en other side", lang: "en", turn: 270 }]
        }
        function test_everyPageInBothLanguagesAndBothWays(d) {
            Prefs.lang = d.lang; Prefs.turn = d.turn; settle()
            compare(app.landscape, d.turn % 180 !== 0)
            let pages = 0
            everyPage(label => { pages++; checkPage(label) })
            verify(pages > 30, "pages seen: " + pages)
        }

        // The screen page (0, 1, ...) that holds block i of a pager.
        function pageOf(pager, i) {
            for (let c = 0; c < pager.slots.length; c++)
                if (i >= pager.slots[c][0] && i < pager.slots[c][1]) return Math.floor(c / pager.columns)
            return -1
        }
        function calls(it) { return /(^|[^0-9])112([^0-9]|$)/.test(it.de) && /(^|[^0-9])112([^0-9]|$)/.test(it.en) }
        // The item index of the step with 112 among the first three steps of a topic (head -1) or below the heading
        // at items[head]; -1 when there is none.
        function callOf(items, head) {
            let k = 0
            for (let i = head + 1; i < items.length && k < 3; i++) {
                if (items[i].head) { if (head >= 0) break; continue }
                if (items[i].kind !== "step") continue
                k++
                if (calls(items[i])) return i
            }
            return -1
        }

        // In an emergency the call is the first thing a reader meets: in a topic marked "call", the step with 112
        // is drawn on the topic's first screen page; below a marked heading, on the page where the heading stands.
        // (The topic's blocks are its items, one to one.)
        function test_theCallStandsOnTheFirstPage_data() {
            return [{ tag: "de upright", lang: "de", turn: 0 }, { tag: "en upright", lang: "en", turn: 0 },
                    { tag: "de side", lang: "de", turn: 90 }, { tag: "en side", lang: "en", turn: 90 },
                    { tag: "de upside down", lang: "de", turn: 180 }, { tag: "en other side", lang: "en", turn: 270 }]
        }
        function test_theCallStandsOnTheFirstPage(d) {
            Prefs.lang = d.lang; Prefs.turn = d.turn; settle()
            let topicMarks = 0, headMarks = 0
            for (const id of Object.keys(Guide.data.topics)) {
                const items = Guide.data.topics[id].items
                const marks = Guide.data.topics[id].call === true ? [-1] : []
                for (let n = 0; n < items.length; n++) if (items[n].head && items[n].call === true) marks.push(n)
                if (!marks.length) continue
                open("topic", id)
                const pager = find(find(app, "pages").item, "pager")
                compare(pager.blocks.length, items.length, where() + ": a block for each item")
                for (const head of marks) {
                    const label = where() + (head < 0 ? " (topic)" : " heading " + JSON.stringify(items[head].head[Prefs.lang]))
                    const at = callOf(items, head)
                    verify(at >= 0, label + ": no step with 112 among the first three steps")
                    const want = head < 0 ? 0 : pageOf(pager, head)
                    compare(pageOf(pager, at), want, label + ": " + items[at].id + " is on screen page " + (pageOf(pager, at) + 1)
                            + ", not on page " + (want + 1))
                    pager.page = want; settle()
                    verify(pager.shown.some(b => b.id === items[at].id), label + ": " + items[at].id + " is not shown")
                    const text = Guide.t(items[at])
                    verify(shown(pager, []).some(it => it instanceof Text && it.text === text),
                           label + ": the text of " + items[at].id + " is not drawn")
                    checkPage(label + " page " + (want + 1))
                    if (head < 0) topicMarks++; else headMarks++
                }
                pager.page = 0
            }
            compare(topicMarks, 14, "topics marked for the call")
            compare(headMarks, 5, "headings marked for the call")
        }

        // The reader of child CPR checks the breathing before the first rescue breath: that step is drawn on the
        // topic's first screen page, after the call and before the breaths.
        function test_theBreathingCheckStandsOnTheFirstPage_data() { return test_theCallStandsOnTheFirstPage_data() }
        function test_theBreathingCheckStandsOnTheFirstPage(d) {
            Prefs.lang = d.lang; Prefs.turn = d.turn; settle()
            const items = Guide.data.topics["cpr-child"].items
            const ids = items.map(it => it.id)
            const check = ids.indexOf("cpr-child.check"), call = callOf(items, -1)
            const breaths = ids.indexOf("cpr-child.breaths")
            verify(check >= 0, "cpr-child.check is in the topic")
            verify(call >= 0 && call < check, "the call stands before the breathing check")
            verify(breaths > check, "the breathing check stands before the first step with rescue breaths")
            open("topic", "cpr-child")
            const pager = find(find(app, "pages").item, "pager")
            compare(pageOf(pager, check), 0, where() + ": cpr-child.check is on screen page " + (pageOf(pager, check) + 1))
            pager.page = 0; settle()
            const text = Guide.t(items[check])
            verify(shown(pager, []).some(it => it instanceof Text && it.text === text),
                   where() + ": the text of cpr-child.check is not drawn")
        }

        // A reader holding a plant meets its look-alikes no later than one page after its picture: the first
        // look-alike line of a plant to eat stands on the drawing's screen page or the page right after it, and is
        // drawn there.
        function test_lookAlikesStandNextToThePicture_data() { return test_theCallStandsOnTheFirstPage_data() }
        function test_lookAlikesStandNextToThePicture(d) {
            Prefs.lang = d.lang; Prefs.turn = d.turn; settle()
            let plants = 0
            for (const id of Object.keys(Guide.data.topics)) {
                const t = Guide.data.topics[id]
                if (!t.plant || t.plant.eat !== true) continue
                open("topic", id)
                const pager = find(find(app, "pages").item, "pager")
                compare(pager.blocks.length, t.items.length, where() + ": a block for each item")
                const pic = t.items.findIndex(it => it.drawing !== undefined)
                const look = t.items.findIndex(it => it.kind === "lookalike")
                verify(pic >= 0, where() + ": no drawing")
                verify(look > pic, where() + ": no look-alike after the drawing")
                const at = pageOf(pager, look), want = pageOf(pager, pic)
                verify(at >= 0 && at <= want + 1, where() + ": the first look-alike is on screen page " + (at + 1)
                       + ", the drawing on page " + (want + 1))
                pager.page = at; settle()
                verify(pager.shown.some(b => b.id === t.items[look].id), where() + ": the look-alike is not shown")
                pager.page = want; settle()
                verify(shown(pager, []).some(it => it instanceof Image && String(it.source).indexOf("plants/" + t.items[pic].drawing + ".png") >= 0),
                       where() + ": the drawing is not drawn on page " + (want + 1))
                // its caption starts with a capital, as a sentence does
                verify(shown(pager, []).some(it => it instanceof Text && /^[A-ZÄÖÜ][^.]*\. /.test(it.text)
                                                   && it.text.indexOf(Guide.ui("drawing")) > 0),
                       where() + ": no caption that starts with a capital")
                pager.page = 0
                plants++
            }
            compare(plants, 6, "plants to eat")
        }

        // A reader in a hurry must not take a look-alike's drawing for the food: the drawing of a look-alike stands
        // on the screen page of the look-alike's line ("Do not mistake for: …") and of its first mark, and no screen
        // page of a plant shows a drawing without a line of text. No line of a look-alike group (drawing, mark, how
        // bad) stands on a screen page without the look-alike's line.
        function test_aLookAlikesDrawingStandsWithItsName_data() { return test_theCallStandsOnTheFirstPage_data() }
        function test_aLookAlikesDrawingStandsWithItsName(d) {
            Prefs.lang = d.lang; Prefs.turn = d.turn; settle()
            let looks = 0, groups = 0
            for (const id of Object.keys(Guide.data.topics)) {
                const t = Guide.data.topics[id]
                if (!t.plant) continue
                open("topic", id)
                const pager = find(find(app, "pages").item, "pager")
                compare(pager.blocks.length, t.items.length, where() + ": a block for each item")
                for (let n = 2; n < t.items.length; n++) {
                    if (t.items[n].drawing === undefined) continue
                    verify(t.items[n - 1].kind === "lookalike", where() + ": drawing " + t.items[n].drawing
                           + " does not stand right below a look-alike line")
                    const at = pageOf(pager, n)
                    compare(pageOf(pager, n - 1), at, where() + ": the look-alike line of drawing " + t.items[n].drawing
                            + " is on another screen page")
                    verify(n + 1 < t.items.length && t.items[n + 1].kind === "mark", where() + ": no mark below drawing "
                           + t.items[n].drawing)
                    compare(pageOf(pager, n + 1), at, where() + ": the first mark below drawing " + t.items[n].drawing
                            + " is on another screen page")
                    pager.page = at; settle()
                    verify(shown(pager, []).some(it => it instanceof Text && it.text.indexOf(Guide.t(t.items[n - 1])) >= 0),
                           where() + ": the look-alike line of drawing " + t.items[n].drawing + " is not drawn")
                    looks++
                }
                // every line of a look-alike group (its drawing, marks and how bad) stands on its line's screen page
                for (let n = 0; n < t.items.length; n++) {
                    if (t.items[n].kind !== "lookalike") continue
                    for (let k = n + 1; k < t.items.length && (t.items[k].kind === "mark" || t.items[k].kind === "bad"
                                                               || t.items[k].drawing !== undefined); k++)
                        compare(pageOf(pager, k), pageOf(pager, n), where() + ": " + (t.items[k].id || t.items[k].drawing)
                                + " is not on the screen page of look-alike line " + t.items[n].id)
                    groups++
                }
                eachPage(p => verify(pager.shown.some(b => b.kind !== "drawing"),
                                     where() + " page " + (p + 1) + ": a drawing without a line of text"))
            }
            compare(looks, 1, "drawings of a look-alike")
            verify(groups >= 6, "look-alike groups: " + groups)
        }

        // A tablet passed on open must not show a poisonous plant as food: its title line, drawn on every page of
        // the topic, starts "Giftig:" / "Poisonous:".
        function test_aPoisonousPlantSaysSoInItsTitle() {
            let n = 0
            for (const lang of ["de", "en"]) for (const turn of [0, 90]) {
                Prefs.lang = lang; Prefs.turn = turn; settle()
                for (const id of Object.keys(Guide.data.topics)) {
                    const t = Guide.data.topics[id]
                    if (!t.plant || t.plant.eat !== false) continue
                    const title = Guide.t(t.title)
                    verify(title.indexOf(lang === "de" ? "Giftig: " : "Poisonous: ") === 0, id + " " + lang + ": " + title)
                    open("topic", id)
                    eachPage(p => verify(shown(find(app, "pages").item, []).some(it => it instanceof Text && it.text === title),
                                         where() + " page " + (p + 1) + ": the title line is not drawn"))
                    n++
                }
            }
            compare(n, 4 * 7, "poisonous plant pages in four views")
        }

        // In an emergency a chapter's list must not need a second page.
        function test_eachChapterFitsOnePage() {
            for (const turn of [0, 90]) for (const lang of ["de", "en"]) {
                Prefs.lang = lang; Prefs.turn = turn
                for (const c of Guide.data.chapters) {
                    if (c.id === "start") continue
                    open("chapter", c.id)
                    compare(find(find(app, "pages").item, "pager").count, 1, where())
                }
            }
        }

        function test_theFirstPageShowsTheNumbersAndTheTwoNotes() {
            for (const lang of ["de", "en"]) for (const turn of [0, 90]) {
                Prefs.lang = lang; Prefs.turn = turn; open("home", "")
                const texts = shown(find(app, "pages").item, []).filter(it => it instanceof Text).map(it => it.text)
                for (const tel of ["112", "110", "116117"]) verify(texts.indexOf(tel) >= 0, lang + " " + turn + ": no " + tel)
                verify(texts.indexOf(Guide.ui("course")) >= 0, "the course line")
                verify(texts.indexOf(Guide.ui("rules")) >= 0, "the rules line")
                verify(Guide.ui("rules").indexOf("2025") >= 0 && Guide.ui("rules").indexOf("2026-12") >= 0)
                verify(Guide.ui("course").indexOf("112") >= 0, "call 112 first")
            }
        }

        // The language button switches the guide and the choice is in the settings file for the next start.
        function test_theLanguageButtonIsKept() {
            open("home", "")
            const de = Guide.ui("language")
            const btn = shown(find(app, "pages").item, []).filter(it => it.text === de && it.clicked !== undefined)[0]
            verify(btn, "the language button")
            mouseClick(btn)
            settle()
            compare(Prefs.lang, "en")
            verify(Guide.ui("language") !== de, "the page did not change its language")
            Prefs.sync()
            const next = Qt.createQmlObject('import QtCore; Settings { location: "file:///home/root/.config/guidepaper/guide.ini" }', screen)
            compare(next.value("lang", "none"), "en")
            next.destroy()
        }
    }
}
