import QtQuick
import "../../"

Item {
    id: root

    function s(val) {
        return Scaler.s(val);
    }

    property color activeLineColor: ThemeBackend.mauve ? ThemeBackend.mauve : "#cba6f7"
    property color inactiveLineColor: ThemeBackend.text ? ThemeBackend.text : "#cdd6f4"
    property string fontFamily: ThemeBackend.fontFamily ? ThemeBackend.fontFamily : "sans-serif"

    readonly property bool expanded: panel.visible

    implicitWidth: chipRow.implicitWidth
    implicitHeight: chipRow.implicitHeight
    width: implicitWidth
    height: implicitHeight

    function open() {
        panel.visible = true;
    }

    function close() {
        panel.visible = false;
    }

    function toggle() {
        panel.visible = !panel.visible;
    }

    function tierLabel(tier) {
        if (tier === 0) return "syllable";
        if (tier === 1) return "word";
        if (tier === 2) return "line";
        if (tier === 3) return "plain";
        return "unknown";
    }

    function statusLabel(entry) {
        if (entry.status === "ok") return root.tierLabel(entry.tier);
        if (entry.status === "empty") return "no lyrics";
        return "error";
    }

    Connections {
        target: Lyrics
        function onProviderStatusChanged() {
            root.close();
        }
        function onProviderNameChanged() {
            root.close();
        }
    }

    Row {
        id: chipRow
        spacing: root.s(3)

        Item {
            id: chipButton
            width: chipText.implicitWidth + root.s(3) + chevron.implicitWidth
            height: Math.max(chipText.implicitHeight, chevron.implicitHeight)

            Text {
                id: chipText
                anchors.left: parent.left
                anchors.verticalCenter: parent.verticalCenter
                text: Lyrics.providerName !== "" ? "lyrics · " + Lyrics.providerName : "lyrics · none"
                font.family: root.fontFamily
                font.pixelSize: root.s(9)
                color: root.inactiveLineColor
                opacity: 0.45
                textFormat: Text.PlainText
            }

            Text {
                id: chevron
                anchors.right: parent.right
                anchors.verticalCenter: parent.verticalCenter
                text: "▾"
                font.family: root.fontFamily
                font.pixelSize: root.s(8)
                color: root.inactiveLineColor
                opacity: 0.45
                textFormat: Text.PlainText
            }

            MouseArea {
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: root.toggle()
            }
        }

        Item {
            id: linkButton
            visible: Lyrics.providerName === "lrc.red"
            width: visible ? linkGlyph.implicitWidth : 0
            height: chipButton.height

            Text {
                id: linkGlyph
                anchors.centerIn: parent
                text: "↗"
                font.family: root.fontFamily
                font.pixelSize: root.s(9)
                color: root.inactiveLineColor
                opacity: 0.45
                textFormat: Text.PlainText
            }

            MouseArea {
                anchors.fill: parent
                enabled: Lyrics.providerName === "lrc.red"
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: Qt.openUrlExternally("https://lrc.red")
            }
        }
    }

    Rectangle {
        id: panel
        visible: false
        anchors.right: parent.right
        anchors.bottom: parent.top
        anchors.bottomMargin: root.s(4)
        width: root.s(160)
        height: panelColumn.implicitHeight + root.s(8)
        radius: root.s(4)
        color: ThemeBackend.base ? ThemeBackend.base : "#1e1e2e"
        opacity: 0.96
        border.width: 1
        border.color: Qt.rgba(root.inactiveLineColor.r, root.inactiveLineColor.g, root.inactiveLineColor.b, 0.15)
        z: 1

        Column {
            id: panelColumn
            x: root.s(6)
            y: root.s(4)
            width: parent.width - root.s(12)
            spacing: root.s(2)

            Item {
                id: autoRow
                width: panelColumn.width
                height: root.s(16)
                readonly property bool active: Lyrics.providerOverride === ""

                Rectangle {
                    anchors.fill: parent
                    radius: root.s(3)
                    color: root.activeLineColor
                    opacity: autoRow.active ? 0.18 : 0
                }

                Text {
                    anchors.left: parent.left
                    anchors.leftMargin: root.s(4)
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Auto (priority order)"
                    font.family: root.fontFamily
                    font.pixelSize: root.s(8)
                    color: autoRow.active ? root.activeLineColor : root.inactiveLineColor
                    opacity: autoRow.active ? 1.0 : 0.7
                    textFormat: Text.PlainText
                }

                Text {
                    anchors.right: parent.right
                    anchors.rightMargin: root.s(4)
                    anchors.verticalCenter: parent.verticalCenter
                    text: (Lyrics.providerOverride === "" && Lyrics.providerName !== "") ? "Auto · " + Lyrics.providerName : "Auto"
                    font.family: root.fontFamily
                    font.pixelSize: root.s(8)
                    color: autoRow.active ? root.activeLineColor : root.inactiveLineColor
                    opacity: autoRow.active ? 0.9 : 0.5
                    textFormat: Text.PlainText
                }

                MouseArea {
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: {
                        Lyrics.useAutoProvider();
                        root.close();
                    }
                }
            }

            Repeater {
                model: Lyrics.providerStatus

                delegate: Item {
                    id: providerRow
                    width: panelColumn.width
                    height: root.s(16)
                    readonly property var entry: modelData
                    readonly property bool ok: entry.status === "ok"
                    readonly property bool active: Lyrics.providerName === entry.provider
                    readonly property bool manual: Lyrics.providerOverride === entry.provider

                    Rectangle {
                        anchors.fill: parent
                        radius: root.s(3)
                        color: root.activeLineColor
                        opacity: providerRow.active ? 0.18 : 0
                    }

                    Text {
                        id: providerText
                        anchors.left: parent.left
                        anchors.leftMargin: root.s(4)
                        anchors.verticalCenter: parent.verticalCenter
                        text: providerRow.entry.provider
                        font.family: root.fontFamily
                        font.pixelSize: root.s(8)
                        color: providerRow.active ? root.activeLineColor : root.inactiveLineColor
                        opacity: providerRow.ok ? (providerRow.active ? 1.0 : 0.75) : 0.35
                        textFormat: Text.PlainText
                    }

                    Text {
                        anchors.left: providerText.right
                        anchors.leftMargin: root.s(4)
                        anchors.verticalCenter: parent.verticalCenter
                        visible: providerRow.manual
                        text: "manual"
                        font.family: root.fontFamily
                        font.pixelSize: root.s(7)
                        color: root.activeLineColor
                        opacity: 0.8
                        textFormat: Text.PlainText
                    }

                    Text {
                        anchors.right: parent.right
                        anchors.rightMargin: root.s(4)
                        anchors.verticalCenter: parent.verticalCenter
                        text: root.statusLabel(providerRow.entry)
                        font.family: root.fontFamily
                        font.pixelSize: root.s(8)
                        color: providerRow.active ? root.activeLineColor : root.inactiveLineColor
                        opacity: providerRow.ok ? (providerRow.active ? 0.9 : 0.5) : 0.35
                        textFormat: Text.PlainText
                    }

                    MouseArea {
                        anchors.fill: parent
                        enabled: providerRow.ok
                        hoverEnabled: true
                        cursorShape: providerRow.ok ? Qt.PointingHandCursor : Qt.ArrowCursor
                        onClicked: {
                            Lyrics.useProvider(providerRow.entry.provider);
                            root.close();
                        }
                    }
                }
            }
        }
    }
}
