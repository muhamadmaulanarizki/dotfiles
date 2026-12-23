#!/usr/bin/env bash
# Rasa Hyprland: titik workspace, lagu yang diputar di bar, dan Super+1..4 untuk pindah workspace.
# Batalin: bash ~/.config/plasma-rapi/hyprrasa/pasang.sh balik
D="$(cd "$(dirname "$0")" && pwd)"
P="${XDG_DATA_HOME:-$HOME/.local/share}/plasma/plasmoids"
JUMLAH=4
case "${XDG_CURRENT_DESKTOP:-}" in *KDE*) ;; *) echo "Jalankan dari dalam Plasma."; exit 1 ;; esac
G=(org.kde.kglobalaccel /kglobalaccel org.kde.KGlobalAccel)
ps() { busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell evaluateScript s "$1" >/dev/null; }
kunci() { busctl --user call "${G[@]}" setForeignShortcutKeys "asa(ai)" 4 "$1" "$2" "$3" "$2" "${@:4}" >/dev/null; }

if [ "${1:-}" = "balik" ]; then
  ps 'var p = panels(); for (var i = 0; i < p.length; i++) { var w = p[i].widgets("org.kde.plasma.titik").concat(p[i].widgets("org.kde.plasma.lagu")); for (var j = 0; j < w.length; j++) w[j].remove(); }'
  for n in 1 2 3 4; do
    kunci kwin "Switch to Desktop $n" KWin 1 4 $((83886127 + n)) 0 0 0
    kunci plasmashell "activate task manager entry $n" plasmashell 1 4 $((268435504 + n)) 0 0 0
  done
  echo "Sudah dibalikin. Workspace tambahan bisa dihapus di System Settings > Virtual Desktops."
  exit
fi

gagal=""
# 1. Widget
for w in titik lagu; do
  [ -d "$D/$w" ] || { echo "File widget $w hilang. Berhenti."; exit 1; }
  mkdir -p "$P/org.kde.plasma.$w" && cp -r "$D/$w/." "$P/org.kde.plasma.$w/"
done

# 2. Empat workspace
VD=(org.kde.KWin /VirtualDesktopManager org.kde.KWin.VirtualDesktopManager)
ada="$(busctl --user get-property "${VD[@]}" count 2>/dev/null | awk '{print $2}')"
for ((n = ${ada:-1}; n < JUMLAH; n++)); do
  busctl --user call "${VD[@]}" createDesktop us "$n" "$((n + 1))" >/dev/null || gagal="$gagal\n  - bikin workspace"
done

# 3. Taruh di bar: titik di sebelah menu, lagu di sebelah jam
ps '
var p = panels();
for (var i = 0; i < p.length; i++) {
  if (p[i].widgets("org.kde.plasma.kickoff").length && !p[i].widgets("org.kde.plasma.titik").length)
    p[i].addWidget("org.kde.plasma.titik");
  if (p[i].widgets("org.kde.plasma.digitalclock").length && !p[i].widgets("org.kde.plasma.lagu").length)
    p[i].addWidget("org.kde.plasma.lagu");
}' || gagal="$gagal\n  - widget di bar"

# 4. Super+1..4 pindah workspace (dulu dipakai buat ikon dock)
for n in 1 2 3 4; do
  kunci plasmashell "activate task manager entry $n" plasmashell 0 || gagal="$gagal\n  - lepas Super+$n dari dock"
  kunci kwin "Switch to Desktop $n" KWin 2 4 $((268435504 + n)) 0 0 0 4 $((83886127 + n)) 0 0 0 \
    || gagal="$gagal\n  - shortcut Super+$n"
done

if [ -n "$gagal" ]; then printf "Selesai, tapi bagian ini gagal:$gagal\n"; else echo "Selesai."; fi
echo "Super+1 sampai Super+4: pindah workspace. Klik atau scroll di titik juga bisa."
