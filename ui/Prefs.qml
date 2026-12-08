pragma Singleton
import QtQuick
import QtCore
// The two choices the app keeps across starts, in its own file. The first start is German.
Settings {
    location: "file:///home/root/.config/guidepaper/guide.ini"
    property string lang: "de"  // "de" or "en"
    property int turn: 0         // the app's own rotation: 0, 90, 180 or 270 degrees, clockwise
}
