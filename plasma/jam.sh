#!/usr/bin/env bash
# Atur ukuran jam di bar. Contoh: bash jam.sh 10        (jam + tanggal)
#                                 bash jam.sh 10 polos  (jam saja)
U="${1:-10}"; T=true; [ "${2:-}" = "polos" ] && T=false
[[ "$U" =~ ^[0-9]+$ ]] && [ "$U" -ge 7 ] && [ "$U" -le 24 ] || { echo "Ukuran harus angka 7 sampai 24."; exit 1; }
JS="var u = $U, tgl = $T;"'
var p = panels();
for (var i = 0; i < p.length; i++) {
  var w = p[i].widgets("org.kde.plasma.digitalclock");
  for (var j = 0; j < w.length; j++) {
    w[j].currentConfigGroup = ["Appearance"];
    w[j].writeConfig("autoFontAndSize", false);
    w[j].writeConfig("fontFamily", "Inter");
    w[j].writeConfig("fontSize", u);
    w[j].writeConfig("fontWeight", 500);
    w[j].writeConfig("showDate", tgl);
    w[j].reloadConfig();
  }
}'
busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell evaluateScript s "$JS" >/dev/null || { echo "Gagal. Pastikan lagi di Plasma."; exit 1; }
echo "Jam sekarang ukuran $U."
