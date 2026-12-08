import QtQuick

// Guide: first aid and the basics, in German and English, for the reMarkable Paper Pro. An AppLoad app in QML
// only: no helper, no network, no timer; nothing runs after it closes. Its content is Content.js, made at build
// from content/ by tools/content.py. Pages never scroll: Back and Next turn them.
Rectangle {
    id: root
    anchors.fill: parent
    color: Theme.paper

    // AppLoad calls these.
    signal close
    function unloading() {}

    // The stage, turned by the app's own rotation (Prefs.turn): AppLoad does not turn a QML app with the tablet.
    Item {
        id: app
        objectName: "app"
        readonly property int turn: Prefs.turn
        readonly property bool sideways: turn % 180 !== 0
        width: sideways ? root.height : root.width
        height: sideways ? root.width : root.height
        anchors.centerIn: parent
        rotation: turn
        // Design pixels: 1 at the tablet's 1620 px short side.
        readonly property real u: Math.min(width, height) / 1620
        readonly property bool landscape: width > height

        property string view: "home" // home | chapter | topic | sources
        property string ref: ""      // the chapter's or the topic's id
        property var trail: []       // the views before this one, for Back
        function go(v, r) { trail = trail.concat([[view, ref]]); view = v; ref = r }
        function back() {
            if (trail.length === 0) { home(); return }
            const last = trail[trail.length - 1]
            trail = trail.slice(0, -1); view = last[0]; ref = last[1]
        }
        function home() { trail = []; view = "home"; ref = "" }

        Loader {
            id: pages
            objectName: "pages"
            anchors.fill: parent
            sourceComponent: app.view === "chapter" ? chapterPage : app.view === "topic" ? topicPage
                           : app.view === "sources" ? sourcesPage : homePage
        }
        Component {
            id: homePage
            HomePage {
                u: app.u; landscape: app.landscape
                onOpen: (v, r) => app.go(v, r)
                onTurn: Prefs.turn = (Prefs.turn + 90) % 360
                onLanguage: Prefs.lang = Prefs.lang === "en" ? "de" : "en"
                onCloseApp: root.close()
            }
        }
        Component {
            id: chapterPage
            ChapterPage {
                u: app.u; landscape: app.landscape; chapterId: app.ref
                onOpen: (v, r) => app.go(v, r)
                onBack: app.back()
                onHome: app.home()
            }
        }
        Component {
            id: topicPage
            TopicPage {
                u: app.u; landscape: app.landscape; topicId: app.ref
                onBack: app.back()
                onHome: app.home()
            }
        }
        Component {
            id: sourcesPage
            SourcesPage {
                u: app.u; landscape: app.landscape
                onBack: app.back()
                onHome: app.home()
            }
        }
    }
}
