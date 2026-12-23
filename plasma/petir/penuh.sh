#!/usr/bin/env bash
# Bar dan dock menyingkir saat ada window di atasnya, jadi window bisa memenuhi layar.
# Balik ke bar yang selalu tampil: bash penuh.sh mati
M=dodgewindows; [ "${1:-}" = "mati" ] && M=none
busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell evaluateScript s \
  "var p = panels(); for (var i = 0; i < p.length; i++) p[i].hiding = \"$M\";" >/dev/null \
  || { echo "Gagal. Pastikan lagi di Plasma."; exit 1; }
[ "$M" = none ] && echo "Bar selalu tampil lagi." || echo "Selesai. Window sekarang bisa memenuhi layar."
