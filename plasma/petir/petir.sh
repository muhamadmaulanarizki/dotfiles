#!/usr/bin/env bash
# Tema "Petir": bar jadi pulau bergaris emas, dock lebih besar, menu dan bingkai window senada.
# Balik ke tampilan sebelumnya: bash ~/.config/plasma-rapi/petir/petir.sh balik
C="${XDG_CONFIG_HOME:-$HOME/.config}"
D="$C/plasma-rapi/petir"
S="${XDG_DATA_HOME:-$HOME/.local/share}/plasma/desktoptheme/petir"
A=/usr/share/plasma/desktoptheme/default
case "${XDG_CURRENT_DESKTOP:-}" in *KDE*) ;; *) echo "Jalankan dari dalam Plasma."; exit 1 ;; esac
ol() { kwriteconfig6 --file klassy/klassyrc --group WindowOutlineStyle --key "$1" "$2"; }
muat() { busctl --user call org.kde.KWin /KWin org.kde.KWin reconfigure >/dev/null 2>&1; }

if [ "${1:-}" = "balik" ]; then
  plasma-apply-desktoptheme thunder-solid >/dev/null 2>&1 || plasma-apply-desktoptheme default >/dev/null 2>&1
  bash "$C/plasma-rapi/taskbar.sh" 3
  ol WindowOutlineStyleActive Contrast; muat
  exit
fi
[ -d "$D/tema" ] && [ -f "$D/petir.svg" ] && [ -d "$A" ] || { echo "File tema tidak lengkap. Tidak ada yang diubah."; exit 1; }

mkdir -p "$S" && cp -r "$A/." "$S/" && cp -r "$D/tema/." "$S/" || { echo "Gagal menyalin tema."; exit 1; }
sed -i -E 's/("Id": *)"default"/\1"petir"/; s/("Name": *)"[^"]*"/\1"Petir"/' "$S/metadata.json"
plasma-apply-desktoptheme petir >/dev/null 2>&1 || kwriteconfig6 --file plasmarc --group Theme --key name petir

# Dock: cuma aplikasi yang memang terpasang
app=""
for pilihan in "org.kde.dolphin" "google-chrome firefox" "kitty" "antigravity-ide antigravity code" "dbeaver" \
               "bruno" "spotify spotify-launcher com.spotify.Client" "systemsettings"; do
  for a in $pilihan; do
    for d in "$HOME/.local/share/applications" /usr/share/applications /usr/local/share/applications \
             /var/lib/flatpak/exports/share/applications "$HOME/.local/share/flatpak/exports/share/applications"; do
      [ -f "$d/$a.desktop" ] && { app="$app\"applications:$a.desktop\","; break 2; }
    done
  done
done
JS="var IKON = \"$D/petir.svg\", APP = [${app%,}];$(cat "$D/layout.js")"
busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell evaluateScript s "$JS" >/dev/null \
  || { echo "Plasma menolak perubahan bar."; exit 1; }

ol WindowOutlineStyleActive AccentColor
ol WindowOutlineAccentColorOpacityActive 80
muat
echo "Tema Petir terpasang."
