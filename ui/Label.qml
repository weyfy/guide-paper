import QtQuick
// Text on e-ink: black, wrapped at the width it is given, never rich text.
Text {
    renderType: Text.NativeRendering
    font.family: Theme.sans
    font.pixelSize: Theme.body
    color: Theme.ink
    wrapMode: Text.Wrap
    textFormat: Text.PlainText
}
