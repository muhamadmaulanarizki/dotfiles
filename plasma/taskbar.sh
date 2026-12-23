#!/usr/bin/env bash
# Ganti bentuk taskbar: 1 = satu bar di atas, 2 = bar bawah gaya Windows 11, 3 = dock tegak di kiri
G="${1:-}"
case "$G" in 1|2|3) ;; *) echo "Pakai: bash taskbar.sh 1   (atau 2, 3)"; exit 1 ;; esac
case "${XDG_CURRENT_DESKTOP:-}" in *KDE*) ;; *) echo "Jalankan dari dalam Plasma."; exit 1 ;; esac
JS="var gaya = $G;"'
var lama = panels(), pin = "";
for (var i = 0; i < lama.length; i++) {
  var t = lama[i].widgets("org.kde.plasma.icontasks");
  if (t.length) { t[0].currentConfigGroup = ["General"]; pin = String(t[0].readConfig("launchers", "")); }
}
if (!pin) pin = "preferred://filemanager,preferred://browser";
if (pin.indexOf("kitty") < 0) pin += ",applications:kitty.desktop";

function bar(lokasi, tebal, mode) {
  var p = new Panel;
  p.location = lokasi; p.height = tebal; p.lengthMode = mode;
  p.alignment = "center"; p.floating = true;
  try { p.opacity = "translucent"; } catch (e) {}
  return p;
}
function tugas(p) {
  var w = p.addWidget("org.kde.plasma.icontasks");
  w.currentConfigGroup = ["General"];
  w.writeConfig("launchers", pin.split(","));
}
function jam(p) {
  var w = p.addWidget("org.kde.plasma.digitalclock");
  w.currentConfigGroup = ["Appearance"];
  w.writeConfig("dateFormat", "custom");
  w.writeConfig("customDateFormat", "ddd, d MMM");
  w.writeConfig("dateDisplayFormat", 1);
  w.writeConfig("use24hFormat", 2);
  w.writeConfig("autoFontAndSize", false);
  w.writeConfig("fontFamily", "Inter");
  w.writeConfig("fontSize", 10);
  w.writeConfig("fontWeight", 500);
}
function spasi(p) { p.addWidget("org.kde.plasma.panelspacer"); }

if (gaya == 1) {
  var a = bar("top", 40, "fill");
  a.addWidget("org.kde.plasma.kickoff"); tugas(a); spasi(a); jam(a); spasi(a);
  a.addWidget("org.kde.plasma.systemtray");
} else if (gaya == 2) {
  var b = bar("bottom", 50, "fill");
  spasi(b); b.addWidget("org.kde.plasma.kickoff"); tugas(b); spasi(b);
  b.addWidget("org.kde.plasma.systemtray"); jam(b);
} else {
  var c = bar("top", 34, "fill");
  c.addWidget("org.kde.plasma.kickoff"); spasi(c); jam(c); spasi(c);
  c.addWidget("org.kde.plasma.systemtray");
  tugas(bar("left", 56, "fit"));
}
for (var i = 0; i < lama.length; i++) lama[i].remove();

var d = desktops();
for (var i = 0; i < d.length; i++) {
  var w = d[i].widgets("org.kde.plasma.clearclock");
  for (var j = 0; j < w.length; j++) w[j].remove();
}'
busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell evaluateScript s "$JS" >/dev/null || { echo "Taskbar gagal diganti."; exit 1; }
echo "Taskbar gaya $G terpasang."
