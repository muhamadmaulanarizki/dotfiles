# dotfiles · KDE Plasma 6

Satu wallpaper, satu perintah, seluruh desktop ikut berubah warna.

![Demo perintah tema](screenshots/demo.gif)

<sub>Perubahan desktop di atas direkam langsung dari Plasma 6. Kotak terminalnya ditambahkan saat menyunting video.</sub>

![Desktop](screenshots/desktop.jpg)

## Isinya

- **`tema`**: ambil warna utama dari wallpaper, lalu terapkan ke window, menu, bar, dock, ikon menu, layar kunci, kitty, prompt, fastfetch, dan visualizer musik.
- **Tema Petir**: bar atas berupa tiga "pulau" melayang dan dock kiri, semuanya bergaris warna tema. Bar dan dock menyingkir saat window di-maximize.
- **Rasa Hyprland**: titik workspace beranimasi, `Super + 1–4` untuk pindah workspace, dan judul lagu yang sedang diputar di sebelah jam.
- **Kitty**: latar kaca, jejak kursor, dan gambar wallpaper + info laptop setiap terminal dibuka.

![Satu perintah, dua tema](screenshots/tema.jpg)

| Menu | Bar atas | Layar login |
|---|---|---|
| ![Menu](screenshots/menu.jpg) | ![Bar](screenshots/bar.jpg) | ![Login](screenshots/login.jpg) |

## Pasang

Butuh KDE Plasma 6 (Wayland). Di Arch:

```bash
sudo pacman -S python imagemagick kitty fish fastfetch cava inter-font papirus-icon-theme ttf-jetbrains-mono-nerd
git clone https://github.com/muhamadmaulanarizki/dotfiles ~/Projects/dotfiles
bash ~/Projects/dotfiles/install.sh ~/Pictures/wallpapers/gambar.jpg
```

Setelan lama yang ditimpa dicadangkan dulu ke `~/.config/plasma-rapi/cadangan-*`.

## Pakai

| Perintah | Fungsi |
|---|---|
| `tema ~/gambar.jpg` | Tema baru dari gambar apa saja |
| `tema zenitsu` | Cari gambar berawalan "zenitsu" di `~/Pictures/wallpapers`, `~/Pictures`, atau `~/Downloads` |
| `tema login` | Terapkan tema ke layar login SDDM (butuh password, khusus tema `simple_sddm_2`) |
| `musik` | Visualizer musik sesuai warna tema |
| `Super + 1–4` | Pindah workspace |

Lepas bagian tertentu:

```bash
bash ~/.config/plasma-rapi/hyprrasa/pasang.sh balik   # titik workspace, lagu, Super+angka
bash ~/.config/plasma-rapi/petir/penuh.sh mati        # bar selalu tampil
bash ~/.config/plasma-rapi/taskbar.sh 2               # ganti ke bar bawah ala Windows 11
```

## Catatan

- Warna diambil dari bagian gambar yang paling berwarna. Wallpaper hitam-putih akan menghasilkan aksen abu-abu.
- Wallpaper tidak disertakan, lihat [wallpapers/README.md](wallpapers/README.md).
