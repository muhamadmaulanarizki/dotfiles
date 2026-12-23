#!/usr/bin/env python3
"""tema: ganti seluruh tema desktop dari satu wallpaper.

  tema ~/gambar.jpg    tema dari wallpaper apa saja
  tema zenitsu         cari gambar berawalan "zenitsu" di ~/Pictures/wallpapers,
                       ~/Pictures atau ~/Downloads
  tema login           pasang tema yang sekarang ke layar login (butuh password)
"""
import colorsys
import glob
import gzip
import json
import os
import re
import shutil
import subprocess
import sys

HOME = os.path.expanduser("~")
C = os.environ.get("XDG_CONFIG_HOME", HOME + "/.config")
DATA = os.environ.get("XDG_DATA_HOME", HOME + "/.local/share")
D = C + "/plasma-rapi/tema"
BACKUP = C + "/plasma-rapi/backup"
STATE = D + "/sekarang.json"
FOLDER_GAMBAR = (HOME + "/Pictures/wallpapers", HOME + "/Pictures", HOME + "/Downloads")


def cari_gambar(arg):
    p = os.path.abspath(os.path.expanduser(arg))
    if os.path.isfile(p) or "/" in arg:
        return p
    for d in FOLDER_GAMBAR:
        for f in sorted(glob.glob(os.path.join(glob.escape(d), glob.escape(arg.lower()) + "*"))):
            if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                return f
    return p
MAGICK = shutil.which("magick") or shutil.which("convert")
gagal = []


def jalan(nama, cmd):
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except (OSError, subprocess.CalledProcessError):
        gagal.append(nama)
        return False


# ---------------------------------------------------------------- warna
def hx(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h % 1, max(0, min(1, s)), max(0, min(1, v)))
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def lum(c):
    v = [x / 255 for x in rgb(c)]
    v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def kontras(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def baca_piksel(path, w=96, h=54):
    raw = subprocess.run([MAGICK, path + "[0]", "-resize", f"{w}x{h}!", "-depth", "8", "rgb:-"],
                         capture_output=True, check=True).stdout
    return [tuple(raw[i:i + 3]) for i in range(0, w * h * 3, 3)], w, h


def palet(px):
    bins = [[0.0, 0, 0, 0] for _ in range(36)]
    for r, g, b in px:
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if s < 0.3 or v < 0.35:
            continue
        w = s * v * v
        k = int(h * 36) % 36
        bins[k][0] += w
        bins[k][1] += r * w
        bins[k][2] += g * w
        bins[k][3] += b * w
    halus = [bins[i - 1][0] + 2 * bins[i][0] + bins[(i + 1) % 36][0] for i in range(36)]
    k = max(range(36), key=lambda i: halus[i])
    if halus[k] == 0:  # wallpaper hitam-putih
        h, s = 0.0, 0.0
    else:
        tot = [sum(bins[j][n] for j in (k - 1, k, (k + 1) % 36)) for n in range(4)]
        h, s, _ = colorsys.rgb_to_hsv(*(tot[n] / tot[0] / 255 for n in (1, 2, 3)))
        s = max(0.62, min(0.85, s))
    p = {"bg": hx(h, 0.16 * (s > 0), 0.075)}
    a, v = s, 0.97
    while kontras(hx(h, a, v), p["bg"]) < 6 and a > 0.4:
        a -= 0.04
        v = 1.0
    p.update(
        aksen=hx(h, a, v), terang=hx(h, a * 0.45, 1.0), pucat=hx(h, 0.22, 0.95), krem=hx(h, 0.06, 0.98),
        fg=hx(h, 0.06, 0.95), redup=hx(h, 0.12, 0.66), sedang=hx(h, a, 0.6), gelap=hx(h, a, 0.42),
        pilih=hx(h, min(a, 0.85), 0.5), dalam=hx(h, a * 0.8, 0.29), dalam2=hx(h, a * 0.7, 0.2),
        dalam3=hx(h, a * 0.5, 0.13), teks_aksen=hx(h, 0.4, 0.1),
        w1=hx(h, 0.14, 0.085), w2=hx(h, 0.14, 0.11), v1=hx(h, 0.14, 0.07), v2=hx(h, 0.14, 0.095),
        b1=hx(h, 0.14, 0.15), b2=hx(h, 0.14, 0.18),
    )
    return p


def fokus(px, w, h):
    """Kolom awal kotak persegi yang paling 'ramai' (biasanya tokohnya)."""
    kol = [0.0] * w
    for i, (r, g, b) in enumerate(px):
        _, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        kol[i % w] += s * v
    lebar = min(h, w)
    return max(range(w - lebar + 1), key=lambda x: sum(kol[x:x + lebar])), lebar


# ---------------------------------------------------------------- berkas
def tulis(path, isi, mode="w"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, mode) as f:
        f.write(isi)


def cadangkan(path):
    if os.path.isfile(path):
        tujuan = BACKUP + "/tema/" + os.path.relpath(path, C)
        if not os.path.exists(tujuan):
            os.makedirs(os.path.dirname(tujuan), exist_ok=True)
            shutil.copy2(path, tujuan)


def set_kunci(teks, kunci, nilai):
    baris = "%s %s" % (kunci.ljust(23), nilai)
    teks, n = re.subn(r"(?m)^%s\s+.*$" % re.escape(kunci), lambda _: baris, teks)
    return teks if n else teks.rstrip("\n") + "\n" + baris + "\n"


def skema(p, nama):
    def blok(n, bg, alt, fg=p["fg"]):
        d = dict(BackgroundNormal=bg, BackgroundAlternate=alt, DecorationFocus=p["aksen"],
                 DecorationHover=p["terang"], ForegroundNormal=fg, ForegroundInactive=p["redup"],
                 ForegroundActive=p["terang"], ForegroundLink=p["terang"], ForegroundVisited=p["pucat"],
                 ForegroundNegative="#ff7a6b", ForegroundNeutral="#ffc48a", ForegroundPositive="#a9cf7a")
        return "[Colors:%s]\n" % n + "".join("%s=%d,%d,%d\n" % ((k,) + rgb(v)) for k, v in sorted(d.items())) + "\n"

    s = ("[ColorEffects:Disabled]\nColor=30,26,28\nColorAmount=0\nColorEffect=0\nContrastAmount=0.65\n"
         "ContrastEffect=1\nIntensityAmount=0.1\nIntensityEffect=2\n\n[ColorEffects:Inactive]\n"
         "ChangeSelectionColor=true\nColor=30,26,28\nColorAmount=0.025\nColorEffect=2\nContrastAmount=0.1\n"
         "ContrastEffect=2\nEnable=false\nIntensityAmount=0\nIntensityEffect=0\n\n")
    s += blok("Window", p["w1"], p["w2"]) + blok("View", p["v1"], p["v2"]) + blok("Button", p["b1"], p["b2"])
    s += blok("Tooltip", p["w2"], p["b1"]) + blok("Header", p["w1"], p["w2"]) + blok("Complementary", p["bg"], p["w1"])
    s += blok("Selection", p["pilih"], p["gelap"], p["krem"])
    s += "[General]\nColorScheme=%s\nName=%s\nshadeSortColumn=true\n\n[KDE]\ncontrast=4\n\n" % (nama, nama)
    s += "[WM]\nactiveBackground=%d,%d,%d\nactiveBlend=%d,%d,%d\nactiveForeground=%d,%d,%d\n" % (
        rgb(p["w1"]) + rgb(p["krem"]) + rgb(p["fg"]))
    s += "inactiveBackground=%d,%d,%d\ninactiveBlend=%d,%d,%d\ninactiveForeground=%d,%d,%d\n" % (
        rgb(p["w1"]) + rgb(p["redup"]) + rgb(p["redup"]))
    return s


def bingkai(r, b, isi, op, margin, garis, gop=0.75, W=60):
    """SVG latar panel/menu Plasma: sudut bulat dan garis tepi berwarna."""
    i = r - b
    o = []
    x0 = y0 = 10

    def sudut(nama, cx, cy, sx, sy, mask):
        sw = 1 if sx * sy > 0 else 0

        def q(R):
            return f"M{cx},{cy} L{cx + sx * R},{cy} A{R},{R} 0 0 {sw} {cx},{cy + sy * R} Z"
        if mask:
            return f'<path id="{nama}" d="{q(r)}" fill="#000"/>'
        cin = (f"M{cx + sx * r},{cy} A{r},{r} 0 0 {sw} {cx},{cy + sy * r} L{cx},{cy + sy * i} "
               f"A{i},{i} 0 0 {1 - sw} {cx + sx * i},{cy} Z")
        return (f'<g id="{nama}"><path d="{q(i)}" fill="{isi}" fill-opacity="{op}"/>'
                f'<path d="{cin}" fill="{garis}" fill-opacity="{gop}"/></g>')

    for pre, mask, dy in (("", 0, 0), ("mask-", 1, 120)):
        x, y, xx, yy = x0 + r, y0 + r + dy, x0 + r + W, y0 + r + W + dy
        o += [sudut(pre + "topleft", x, y, -1, -1, mask), sudut(pre + "topright", xx, y, 1, -1, mask),
              sudut(pre + "bottomleft", x, yy, -1, 1, mask), sudut(pre + "bottomright", xx, yy, 1, 1, mask)]
        if mask:
            o += [f'<rect id="mask-top" x="{x}" y="{y - r}" width="{W}" height="{r}"/>',
                  f'<rect id="mask-bottom" x="{x}" y="{yy}" width="{W}" height="{r}"/>',
                  f'<rect id="mask-left" x="{x - r}" y="{y}" width="{r}" height="{W}"/>',
                  f'<rect id="mask-right" x="{xx}" y="{y}" width="{r}" height="{W}"/>',
                  f'<rect id="mask-center" x="{x}" y="{y}" width="{W}" height="{W}"/>']
        else:
            F = f'fill="{isi}" fill-opacity="{op}"'
            G = f'fill="{garis}" fill-opacity="{gop}"'
            o += [f'<g id="top"><rect x="{x}" y="{y - i}" width="{W}" height="{i}" {F}/>'
                  f'<rect x="{x}" y="{y - r}" width="{W}" height="{b}" {G}/></g>',
                  f'<g id="bottom"><rect x="{x}" y="{yy}" width="{W}" height="{i}" {F}/>'
                  f'<rect x="{x}" y="{yy + i}" width="{W}" height="{b}" {G}/></g>',
                  f'<g id="left"><rect x="{x - i}" y="{y}" width="{i}" height="{W}" {F}/>'
                  f'<rect x="{x - r}" y="{y}" width="{b}" height="{W}" {G}/></g>',
                  f'<g id="right"><rect x="{xx}" y="{y}" width="{i}" height="{W}" {F}/>'
                  f'<rect x="{xx + i}" y="{y}" width="{b}" height="{W}" {G}/></g>',
                  f'<rect id="center" x="{x}" y="{y}" width="{W}" height="{W}" {F}/>']
    for n, k in enumerate(("left", "right", "top", "bottom")):
        w, h = (margin, 8) if k in ("left", "right") else (8, margin)
        o.append(f'<rect id="hint-{k}-margin" x="{200 + n * 20}" y="10" width="{w}" height="{h}" fill="#0f0"/>')
    o.append('<rect id="hint-stretch-borders" x="200" y="40" width="8" height="8" fill="#0f0"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="300" height="240" viewBox="0 0 300 240">'
            + "".join(o) + "</svg>")


# ---------------------------------------------------------------- bagian tema
def tema_plasma(p, slug):
    asal = "/usr/share/plasma/desktoptheme/default"
    nama = "tema-" + slug
    tujuan = DATA + "/plasma/desktoptheme/" + nama
    if not os.path.isdir(asal):
        gagal.append("tema panel (tema bawaan Plasma tidak ketemu)")
        return
    shutil.copytree(asal, tujuan, dirs_exist_ok=True)
    meta = tujuan + "/metadata.json"
    if os.path.isfile(meta):
        m = open(meta).read()
        m = re.sub(r'("Id":\s*)"[^"]*"', r'\1"%s"' % nama, m, count=1)
        m = re.sub(r'("Name":\s*)"[^"]*"', r'\1"Tema %s"' % slug.title(), m, count=1)
        tulis(meta, m)
    panel = bingkai(15, 1.5, p["bg"], 0.86, 7, p["aksen"])
    menu = bingkai(16, 1.5, p["w1"], 1, 8, p["aksen"])
    tip = bingkai(10, 1.2, p["w1"], 1, 6, p["aksen"], 0.6)
    for d in ("", "translucent/", "solid/", "opaque/"):
        for berkas, isi in (("widgets/panel-background", panel), ("dialogs/background", menu),
                            ("widgets/tooltip", tip), ("widgets/background", menu)):
            path = f"{tujuan}/{d}{berkas}.svgz"
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with gzip.open(path, "wt") as f:
                f.write(isi)
    jalan("tema panel", ["plasma-apply-desktoptheme", nama])


def tema_warna(p, slug):
    nama = "Tema" + slug.title().replace("-", "")
    tulis(f"{DATA}/color-schemes/{nama}.colors", skema(p, nama))
    sekarang = subprocess.run(["kreadconfig6", "--file", "kdeglobals", "--group", "General", "--key", "ColorScheme"],
                              capture_output=True, text=True).stdout.strip()
    if sekarang == nama:  # paksa muat ulang kalau namanya sama
        jalan("warna", ["plasma-apply-colorscheme", "BreezeDark"])
    jalan("warna", ["plasma-apply-colorscheme", nama])
    jalan("warna aksen", ["plasma-apply-colorscheme", "--accent-color", p["aksen"]])


def tema_ikon_menu(p, slug):
    ikon = f"{D}/{slug}/ikon.svg"
    tulis(ikon, f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><linearGradient id="g" '
                f'x1="0" y1="0" x2="0.4" y2="1"><stop offset="0" stop-color="{p["krem"]}"/><stop offset=".45" '
                f'stop-color="{p["aksen"]}"/><stop offset="1" stop-color="{p["sedang"]}"/></linearGradient></defs>'
                f'<path d="M37 3 12 36h16l-5 25 29-36H35z" fill="url(#g)"/></svg>')
    js = ('var p = panels(); for (var i = 0; i < p.length; i++) { var w = p[i].widgets("org.kde.plasma.kickoff");'
          ' for (var j = 0; j < w.length; j++) { w[j].currentConfigGroup = ["General"];'
          ' w[j].writeConfig("icon", "%s"); } }' % ikon)
    jalan("ikon menu", ["busctl", "--user", "call", "org.kde.plasmashell", "/PlasmaShell",
                        "org.kde.PlasmaShell", "evaluateScript", "s", js])


def tema_wallpaper(gambar):
    jalan("wallpaper", ["plasma-apply-wallpaperimage", gambar])
    jalan("layar kunci", ["kwriteconfig6", "--file", "kscreenlockerrc", "--group", "Greeter", "--group", "Wallpaper",
                          "--group", "org.kde.image", "--group", "General", "--key", "Image", "file://" + gambar])


def tema_kitty(p):
    path = C + "/kitty/kitty.conf"
    if not os.path.isfile(path):
        return
    cadangkan(path)
    t = open(path).read()
    for k, v in (("background", p["bg"]), ("foreground", p["fg"]), ("cursor", p["aksen"]),
                 ("selection_background", p["pilih"]), ("selection_foreground", p["krem"]),
                 ("color4", p["aksen"]), ("color12", p["terang"]),
                 ("active_tab_background", p["aksen"]), ("active_tab_foreground", p["teks_aksen"]),
                 ("inactive_tab_background", p["w2"]), ("inactive_tab_foreground", p["redup"])):
        t = set_kunci(t, k, v)
    tulis(path, t)
    subprocess.run(["pkill", "-USR1", "-x", "kitty"], stderr=subprocess.DEVNULL)


def tema_prompt(p):
    asal = BACKUP + "/starship.toml"
    if not os.path.isfile(asal):
        asal = D + "/starship-dasar.toml"
    if not os.path.isfile(asal):
        return
    t = open(asal).read()
    t = re.sub(r"\(fg:#769ff0 bg:#(394260|212736)\)\]\(\$style\)",
               lambda m: "(fg:%s bg:#%s)]($style)" % (p["terang"], m.group(1)), t)
    for a, b in (("#a3aed2", hx(*colorsys.rgb_to_hsv(*(x / 255 for x in rgb(p["terang"]))))),
                 ("#769ff0", p["sedang"]), ("#394260", p["dalam"]), ("#212736", p["dalam2"]),
                 ("#1d2230", p["dalam3"]), ("#a0a9cb", p["pucat"]), ("#e3e5e5", p["krem"])):
        t = t.replace(a, b)
    cadangkan(C + "/starship.toml")
    tulis(C + "/starship.toml", t)


def tema_sapa(p, gambar, px, w, h):
    logo = C + "/fastfetch/tema.png"
    os.makedirs(os.path.dirname(logo), exist_ok=True)
    ukuran = subprocess.run([MAGICK, gambar + "[0]", "-format", "%w %h", "info:"],
                            capture_output=True, text=True).stdout.split()
    if len(ukuran) == 2:
        W, H = int(ukuran[0]), int(ukuran[1])
        x0, _ = fokus(px, w, h)
        sisi = min(W, H)
        x = min(W - sisi, round(x0 / w * W)) if W >= H else 0
        y = 0 if W >= H else (H - sisi) // 2
        jalan("gambar terminal", [
            MAGICK, gambar + "[0]", "-crop", f"{sisi}x{sisi}+{x}+{y}", "+repage", "-resize", "640x640!",
            "(", "-size", "640x640", "xc:none", "-fill", "white", "-draw", "roundrectangle 0,0 639,639 44,44", ")",
            "-alpha", "set", "-compose", "DstIn", "-composite",
            "(", "-size", "640x640", "xc:none", "-fill", "none", "-stroke", p["aksen"], "-strokewidth", "5",
            "-draw", "roundrectangle 3,3 636,636 42,42", ")", "-compose", "Over", "-composite", logo])
    templat = D + "/fastfetch.jsonc"
    if os.path.isfile(templat):
        t = open(templat).read().replace("{LOGO}", logo).replace("{AKSEN}", p["aksen"]).replace("{GARIS}", p["gelap"])
        tulis(C + "/fastfetch/tema.jsonc", t)
    tulis(C + "/fish/conf.d/tema-sapa.fish",
          "# Gambar + info laptop tiap buka kitty. Matikan dengan menghapus file ini.\n"
          "if status is-interactive; and set -q KITTY_WINDOW_ID\n"
          "    function fish_greeting\n"
          "        type -q fastfetch; and test (tput cols) -ge 60\n"
          "        and fastfetch -c ~/.config/fastfetch/tema.jsonc\n"
          "    end\nend\n")
    lama = C + "/fish/conf.d/zenitsu.fish"
    if os.path.isfile(lama):
        os.makedirs(BACKUP + "/tema", exist_ok=True)
        shutil.move(lama, BACKUP + "/tema/zenitsu.fish")


def tema_musik(p):
    asal = next((f for f in (C + "/cava/emas", C + "/cava/config", D + "/cava-dasar") if os.path.isfile(f)), "")
    if not asal:
        return
    h, s, _ = colorsys.rgb_to_hsv(*(x / 255 for x in rgb(p["aksen"])))
    warna = [p["gelap"], p["sedang"], hx(h, s, 0.8), p["aksen"], hx(h, s * 0.75, 1), p["terang"], p["pucat"], p["krem"]]
    t = open(asal).read()
    for i, c in enumerate(warna, 1):
        t = re.sub(r"(?m)^gradient_color_%d = .*$" % i, "gradient_color_%d = '%s'" % (i, c), t)
    tulis(C + "/cava/tema", t)
    tulis(C + "/fish/functions/musik.fish",
          'function musik --description "Visualizer musik sesuai tema"\n    cava -p ~/.config/cava/tema $argv\nend\n')


# ---------------------------------------------------------------- layar login
def siapkan_login(p, gambar, px, w, h):
    x0, lebar = fokus(px, w, h)
    tokoh_kanan = (x0 + lebar / 2) / w >= 0.5
    sisi = "left" if tokoh_kanan else "right"
    r, g, b = rgb(p["bg"])
    gelap = f"rgba({r},{g},{b},0.86)"
    kosong = f"rgba({r},{g},{b},0)"
    lapisan = ["(", "-size", "460x1440", "xc:" + gelap, "(", "-size", "1440x870", f"gradient:{gelap}-{kosong}",
               "-rotate", "-90", ")", "-size", "1230x1440", "xc:none", "+append"] + ([] if tokoh_kanan else ["-flop"]) + [")"]
    keluar = D + "/login.jpg"
    if not jalan("gambar login", [MAGICK, gambar + "[0]", "-resize", "2560x1440^", "-gravity", "center",
                                  "-extent", "2560x1440"] + lapisan + ["-compose", "Over", "-composite",
                                                                      "-quality", "90", keluar]):
        return None
    conf = {
        "Background": '"tema.jpg"', "type": "image", "Font": '"Inter"', "FontSize": '"13"', "HourFormat": '"HH:mm"',
        "DateFormat": '"dddd, d MMMM"', "RoundCorners": '"24"', "DimBackground": '"0.08"', "PartialBlur": '"false"',
        "FormPosition": f'"{sisi}"', "DimBackgroundColor": p["bg"], "FormBackgroundColor": p["bg"],
        "BackgroundColor": p["bg"], "HeaderTextColor": p["terang"], "DateTextColor": p["terang"],
        "TimeTextColor": p["krem"], "LoginFieldBackgroundColor": p["b1"], "PasswordFieldBackgroundColor": p["b1"],
        "LoginFieldTextColor": p["krem"], "PasswordFieldTextColor": p["krem"], "UserIconColor": p["aksen"],
        "PasswordIconColor": p["aksen"], "PlaceholderTextColor": p["redup"], "WarningColor": "#ff7a6b",
        "LoginButtonTextColor": p["teks_aksen"], "LoginButtonBackgroundColor": p["aksen"],
        "SystemButtonsIconsColor": p["terang"], "SessionButtonTextColor": p["terang"],
        "VirtualKeyboardButtonTextColor": p["terang"], "DropdownTextColor": p["krem"],
        "DropdownSelectedBackgroundColor": p["pilih"], "DropdownBackgroundColor": p["b1"],
        "HighlightTextColor": p["teks_aksen"], "HighlightBackgroundColor": p["aksen"],
        "HighlightBorderColor": p["aksen"], "HoverUserIconColor": p["pucat"], "HoverPasswordIconColor": p["pucat"],
        "HoverSystemButtonsIconsColor": p["aksen"], "HoverSessionButtonTextColor": p["aksen"],
        "HoverVirtualKeyboardButtonTextColor": p["aksen"],
    }
    isi = "[General]\n" + "".join(f'{k}={v if v.startswith(chr(34)) or k == "type" else chr(34) + v + chr(34)}\n'
                                  for k, v in conf.items())
    tulis(D + "/login.conf", isi)
    return keluar


def pasang_login():
    if not os.path.isfile(D + "/login.conf") or not os.path.isfile(D + "/login.jpg"):
        sys.exit("Pasang tema dulu, misalnya: tema zenitsu")
    teks = ""
    for d in ("/usr/lib/sddm/sddm.conf.d", "/etc/sddm.conf.d"):
        if os.path.isdir(d):
            for f in sorted(os.listdir(d)):
                teks += open(os.path.join(d, f), errors="ignore").read() + "\n"
    if os.path.isfile("/etc/sddm.conf"):
        teks += open("/etc/sddm.conf", errors="ignore").read()
    m = re.findall(r"(?m)^Current\s*=\s*(\S+)", teks)
    if not m or m[-1] != "simple_sddm_2":
        sys.exit("Layar login lo pakai tema '%s', skrip ini cuma kenal simple_sddm_2. Kabari Claude."
                 % (m[-1] if m else "tidak diketahui"))
    T = "/usr/share/sddm/themes/simple_sddm_2"
    print("Butuh password laptop untuk mengganti layar login.")
    ok = subprocess.run(["sudo", "install", "-m", "644", D + "/login.jpg", T + "/tema.jpg"]).returncode == 0
    ok = ok and subprocess.run(["sudo", "install", "-m", "644", D + "/login.conf", T + "/theme.conf.user"]).returncode == 0
    print("Layar login sudah ikut tema. Logout untuk melihatnya." if ok else "Gagal, layar login tidak diubah.")


# ---------------------------------------------------------------- utama
def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "bantuan"):
        print(__doc__.strip())
        return
    if sys.argv[1] == "login":
        pasang_login()
        return
    if "KDE" not in os.environ.get("XDG_CURRENT_DESKTOP", ""):
        sys.exit("Jalankan dari dalam Plasma. Tidak ada yang diubah.")
    if not MAGICK:
        sys.exit("ImageMagick tidak ada. Pasang dulu: sudo pacman -S imagemagick")
    arg = sys.argv[1]
    gambar = cari_gambar(arg)
    if not os.path.isfile(gambar):
        sys.exit("Gambar tidak ketemu: %s" % gambar)
    slug = re.sub(r"[^a-z0-9]+", "-", os.path.basename(gambar).lower()).strip("-").split("-")[0] or "baru"
    try:
        px, w, h = baca_piksel(gambar)
    except (OSError, subprocess.CalledProcessError):
        sys.exit("Gambar tidak bisa dibaca. Coba file JPG atau PNG lain.")
    p = palet(px)
    print("Tema %s, warna utama %s" % (slug, p["aksen"]))
    tema_wallpaper(gambar)
    tema_warna(p, slug)
    tema_plasma(p, slug)
    tema_ikon_menu(p, slug)
    tema_kitty(p)
    tema_prompt(p)
    tema_sapa(p, gambar, px, w, h)
    tema_musik(p)
    siapkan_login(p, gambar, px, w, h)
    jalan("muat ulang window", ["busctl", "--user", "call", "org.kde.KWin", "/KWin", "org.kde.KWin", "reconfigure"])
    tulis(STATE, json.dumps({"slug": slug, "gambar": gambar, "palet": p}, indent=1))
    if gagal:
        print("Selesai, tapi bagian ini gagal: " + ", ".join(dict.fromkeys(gagal)))
    else:
        print("Selesai. Buka kitty baru untuk melihat terminalnya.")
    print("Layar login belum ikut. Kalau mau: tema login")


if __name__ == "__main__":
    main()
