import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.kirigami as Kirigami
import org.kde.taskmanager as TaskManager
import org.kde.plasma.workspace.dbus as DBus

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation

    TaskManager.VirtualDesktopInfo { id: vdi }
    readonly property int aktif: Math.max(0, vdi.desktopIds.indexOf(vdi.currentDesktop))

    function pindah(i) {
        const n = vdi.numberOfDesktops
        i = ((i % n) + n) % n
        DBus.SessionBus.asyncCall({
            service: "org.kde.KWin", path: "/KWin", iface: "org.kde.KWin",
            member: "setCurrentDesktop", arguments: [new DBus.int32(i + 1)]
        })
    }

    fullRepresentation: MouseArea {
        Layout.preferredWidth: baris.implicitWidth + Kirigami.Units.largeSpacing
        Layout.minimumWidth: Layout.preferredWidth
        Layout.fillHeight: true
        hoverEnabled: true
        property int sisa: 0
        onWheel: wheel => {
            sisa += wheel.angleDelta.y
            if (Math.abs(sisa) >= 120) { root.pindah(root.aktif + (sisa > 0 ? -1 : 1)); sisa = 0 }
        }

        Row {
            id: baris
            anchors.centerIn: parent
            spacing: 6
            Repeater {
                model: vdi.numberOfDesktops
                delegate: Rectangle {
                    required property int index
                    readonly property bool nyala: index === root.aktif
                    width: nyala ? 26 : 9
                    height: 9
                    radius: 4.5
                    anchors.verticalCenter: parent.verticalCenter
                    color: nyala ? Kirigami.Theme.highlightColor
                                 : Qt.alpha(Kirigami.Theme.textColor, sentuh.containsMouse ? 0.7 : 0.32)
                    Behavior on width { NumberAnimation { duration: 260; easing.type: Easing.OutCubic } }
                    Behavior on color { ColorAnimation { duration: 200 } }
                    MouseArea {
                        id: sentuh
                        anchors.fill: parent
                        anchors.margins: -5
                        hoverEnabled: true
                        onClicked: root.pindah(parent.index)
                    }
                }
            }
        }
    }
}
