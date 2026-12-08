pragma Singleton
import QtQuick
// Sizes are design pixels of the 1620 px short side; pages multiply them with u. No text is smaller than `small`.
QtObject {
    readonly property color ink: "#000000"
    readonly property color paper: "#ffffff"
    readonly property color grey: "#606060"  // text of a row that is not there yet; 6:1 on white
    readonly property color frame: "#a0a0a0" // the frame of a button that does nothing

    readonly property int small: 30   // links, the source line at the foot
    readonly property int body: 36    // notes, the sources page
    readonly property int text: 40    // steps and warnings
    readonly property int big: 44     // headings, rows
    readonly property int title: 56   // page titles, phone numbers
    readonly property int huge: 112   // 112 on the first page
    readonly property int touch: 96   // a finger needs about 9 mm: 80 px at 229 ppi
    readonly property int row: 120    // a row that opens a chapter or a topic
    readonly property int listRow: 100  // a topic row in a chapter list (still above the 96 px finger target)
    readonly property int listGap: 16   // the gap between two of them
    readonly property int outline: 4
    readonly property int margin: 56
    readonly property int gap: 28

    readonly property string sans: inter.name
    property FontLoader inter: FontLoader { source: "fonts/Inter-Regular.ttf" }
    property FontLoader interBold: FontLoader { source: "fonts/Inter-Bold.ttf" }
}
