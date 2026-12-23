import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.components as PC3
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.mpris as Mpris

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation

    Mpris.Mpris2Model { id: mpris }
    readonly property var pemutar: mpris.currentPlayer
    readonly property bool main: !!pemutar && pemutar.playbackStatus === Mpris.PlaybackStatus.Playing
    readonly property bool ada: !!pemutar && pemutar.track !== ""
                                && (main || pemutar.playbackStatus === Mpris.PlaybackStatus.Paused)
    readonly property string judul: !pemutar ? "" : (pemutar.artist ? pemutar.track + "  ·  " + pemutar.artist : pemutar.track)

    fullRepresentation: MouseArea {
        id: area
        Layout.preferredWidth: root.ada ? isi.implicitWidth + Kirigami.Units.largeSpacing * 2 : 0
        Layout.minimumWidth: Layout.preferredWidth
        Layout.maximumWidth: Layout.preferredWidth
        Layout.fillHeight: true
        Behavior on Layout.preferredWidth { NumberAnimation { duration: 280; easing.type: Easing.OutCubic } }
        clip: true
        opacity: root.ada ? 1 : 0
        Behavior on opacity { NumberAnimation { duration: 200 } }
        hoverEnabled: true
        acceptedButtons: Qt.LeftButton | Qt.MiddleButton
        onClicked: mouse => {
            if (!root.pemutar) return
            if (mouse.button === Qt.MiddleButton) root.pemutar.Next()
            else root.pemutar.PlayPause()
        }

        Row {
            id: isi
            anchors.centerIn: parent
            spacing: Kirigami.Units.smallSpacing * 2

            Row {
                id: gelombang
                anchors.verticalCenter: parent.verticalCenter
                spacing: 2
                Repeater {
                    model: 3
                    delegate: Rectangle {
                        required property int index
                        width: 3
                        radius: 1.5
                        anchors.bottom: parent.bottom
                        color: Kirigami.Theme.highlightColor
                        height: 5
                        SequentialAnimation on height {
                            running: root.main
                            loops: Animation.Infinite
                            PauseAnimation { duration: index * 140 }
                            NumberAnimation { to: 13; duration: 320; easing.type: Easing.InOutSine }
                            NumberAnimation { to: 5; duration: 320; easing.type: Easing.InOutSine }
                        }
                    }
                }
                height: 13
            }

            PC3.Label {
                anchors.verticalCenter: parent.verticalCenter
                text: root.judul
                width: Math.min(implicitWidth, Kirigami.Units.gridUnit * 16)
                elide: Text.ElideRight
                font.weight: Font.Medium
                color: area.containsMouse ? Kirigami.Theme.highlightColor : Kirigami.Theme.textColor
                opacity: root.main ? 1 : 0.6
            }
        }

        PC3.ToolTip {
            text: root.pemutar ? (root.main ? "Klik: jeda · klik tengah: lagu berikutnya" : "Klik: putar") : ""
        }
    }
}
