#!/usr/bin/env bash
# Pasang dotfiles ini ke KDE Plasma 6.
#   bash install.sh                  pasang tanpa ganti wallpaper
#   bash install.sh ~/gambar.jpg     pasang sekaligus bikin tema dari gambar itu
set -u
R="$(cd "$(dirname "$0")" && pwd)"
C="${XDG_CONFIG_HOME:-$HOME/.config}"

case "${XDG_CURRENT_DESKTOP:-}" in
  *KDE*) ;;
  *) echo "Jalankan dari dalam KDE Plasma 6. Tidak ada yang diubah."; exit 1 ;;
esac
kurang=""
for c in python3 kitty fish fastfetch kwriteconfig6 plasma-apply-colorscheme busctl; do
  command -v "$c" >/dev/null || kurang="$kurang $c"
done
command -v magick >/dev/null || command -v convert >/dev/null || kurang="$kurang imagemagick"
if [ -n "$kurang" ]; then
  echo "Belum terpasang:$kurang"
  echo "Di Arch: sudo pacman -S python imagemagick kitty fish fastfetch cava inter-font papirus-icon-theme ttf-jetbrains-mono-nerd"
  exit 1
fi

# Cadangkan setelan lama yang akan ditimpa
B="$C/plasma-rapi/cadangan-$(date +%Y%m%d-%H%M%S)"
for f in kitty/kitty.conf starship.toml fish/functions/musik.fish fish/functions/tema.fish; do
  if [ -f "$C/$f" ]; then mkdir -p "$B/$(dirname "$f")" && cp -a "$C/$f" "$B/$f"; fi
done
[ -d "$B" ] && echo "Setelan lama dicadangkan di $B"

mkdir -p "$C/plasma-rapi" "$C/fish/functions" "$C/kitty"
cp -r "$R/plasma/." "$C/plasma-rapi/"
cp "$R/fish/functions/"*.fish "$C/fish/functions/"
cp "$R/kitty/kitty.conf" "$C/kitty/kitty.conf"

bash "$C/plasma-rapi/petir/petir.sh"
bash "$C/plasma-rapi/petir/penuh.sh"
bash "$C/plasma-rapi/hyprrasa/pasang.sh"
bash "$C/plasma-rapi/jam.sh" 10 >/dev/null

if [ -n "${1:-}" ]; then
  python3 "$C/plasma-rapi/tema/tema.py" "$1"
else
  echo
  echo "Tinggal satu langkah: buka kitty, lalu jalankan  tema ~/path/ke/wallpaper.jpg"
fi
