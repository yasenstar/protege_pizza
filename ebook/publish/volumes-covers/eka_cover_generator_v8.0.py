"""
EKA Cover Generator v8.0

Cumulative clockwise 45-degree pizza slices across the 8 volumes:
- Volume 1: 1 slice  (45 deg)
- Volume 2: 2 slices (90 deg)
- Volume 3: 3 slices (135 deg)
- Volume 4a: 4 slices (180 deg)
- Volume 4b: 5 slices (225 deg)
- Volume 5: 6 slices (270 deg)
- Volume 6: 7 slices (315 deg)
- Volume 7: 8 slices (360 deg complete pizza)

Each slice preserves its own volume's original color palette.

Requires: Pillow
Run: python eka_cover_generator_v7.0.py
"""
from __future__ import annotations
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------- Feature switches ----------------
USE_3D_SHADOW = True
USE_GRADIENT_BACKGROUND = True
USE_HD_PRINT_VERSION = True
USE_GUMROAD_THUMBNAIL = True

# ---------------- Brand configuration ----------------
VERSION = "7.0"
SERIES_1 = "EXECUTABLE KNOWLEDGE"
SERIES_2 = "ARCHITECTURE (EKA)"
DISCIPLINE = "Mastering Ontology Engineering"
HERITAGE = "with Protégé and Pizza.owl"
JOURNEY = "From Pizza.owl to Executable Intelligence"
AUTHOR = "XIAOQI ZHAO"
OUT = Path("eka_generated_covers")
PRINT_DPI = 300

PRESETS = {
    "amazon":   {"label": "Amazon版本", "w": 1600, "h": 2560, "dpi": 72, "suffix": "amazon"},
    "leanpub":  {"label": "Leanpub版本", "w": 1600, "h": 2560, "dpi": 144, "suffix": "leanpub"},
    "print":    {"label": "高清印刷版(300 DPI)", "w": 1800, "h": 2700, "dpi": 300, "suffix": "print_300dpi"},
    "website":  {"label": "网站宣传横幅版", "w": 2800, "h": 1000, "dpi": 72, "suffix": "website"},
    "linkedin": {"label": "LinkedIn推广图版", "w": 1200, "h": 627, "dpi": 72, "suffix": "linkedin"},
    "gumroad":  {"label": "Gumroad Thumbnail (Square ≥600x600)", "w": 1200, "h": 1200, "dpi": 72, "suffix": "gumroad_thumbnail"},
}

VOLUMES = [
    {
        "volume": "1",
        "chapters": "Chapters 00-08",
        "theme": "SEMANTIC FOUNDATIONS",
        "description": "Learning Ontology Engineering through Protégé and Pizza.owl",
        "background": "#0B2E28",
        "accent": "#1D9E75",
        "light": "#9FE1CB",
    },
    {
        "volume": "2",
        "chapters": "Chapters 09-13",
        "theme": "SEMANTIC RELATIONSHIPS",
        "description": "Mastering Object Properties and Ontology Structures",
        "background": "#0A2138",
        "accent": "#378ADD",
        "light": "#B5D4F4",
    },
    {
        "volume": "3",
        "chapters": "Chapters 14-16",
        "theme": "SEMANTIC LOGIC",
        "description": "OWL Restrictions, Reasoning and Governance",
        "background": "#211A3D",
        "accent": "#7F77DD",
        "light": "#CECBF6",
    },
    {
        "volume": "4a",
        "chapters": "Chapters 17-22",
        "theme": "SEMANTIC KNOWLEDGE ENGINEERING — PART 1",
        "subtheme": "Foundations & Governance (Stages 1–5)",
        "description": "Conceptual Modeling, Semantic Description, Knowledge Reuse, Semantic Governance, Semantic Validation",
        "background": "#2D1F0B",
        "accent": "#E8913A",
        "light": "#F5D0A0",
    },
    {
        "volume": "4b",
        "chapters": "Chapters 23-27",
        "theme": "SEMANTIC KNOWLEDGE ENGINEERING — PART 2",
        "subtheme": "Reasoning & Executable Knowledge (Stages 6–7 + Synthesis)",
        "description": "Semantic Reasoning, Executable Knowledge, and the SKDL Synthesis",
        "background": "#2B140A",
        "accent": "#D9672B",
        "light": "#F0BE9A",
    },
    {
        "volume": "5",
        "chapters": "Chapters 28-30",
        "theme": "KNOWLEDGE GRAPH ENGINEERING",
        "description": "Transforming Ontologies into Connected Intelligence",
        "background": "#1E293B",
        "accent": "#38BDF8",
        "light": "#BAE6FD",
    },
    {
        "volume": "6",
        "chapters": "Chapters 31-36",
        "theme": "AI-READY SEMANTIC SYSTEMS",
        "description": "Knowledge Graphs, Agents and Intelligent Retrieval",
        "background": "#18222A",
        "accent": "#64748B",
        "light": "#CBD5E1",
    },
    {
        "volume": "7",
        "chapters": "Chapters 37-42",
        "theme": "EXECUTABLE INTELLIGENCE",
        "description": "Realizing the Vision of Executable Knowledge Architecture",
        "background": "#1C0A0A",
        "accent": "#E11D48",
        "light": "#FDA4AF",
    },
]

FONT_CANDIDATES = {
    "serif_bold": ["DejaVuSerif-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "C:/Windows/Fonts/georgiab.ttf", "/Library/Fonts/Georgia Bold.ttf"],
    "sans": ["DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/arial.ttf", "/Library/Fonts/Arial.ttf"],
    "sans_bold": ["DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf", "/Library/Fonts/Arial Bold.ttf"],
    "sans_italic": ["DejaVuSans-Oblique.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf", "C:/Windows/Fonts/ariali.ttf", "/Library/Fonts/Arial Italic.ttf"],
}


def font_path(role):
    for p in FONT_CANDIDATES[role]:
        try:
            ImageFont.truetype(p, 20)
            return p
        except OSError:
            pass
    raise FileNotFoundError(f"No usable font for {role}")


F_SERIF = font_path("serif_bold")
F_SANS = font_path("sans")
F_BOLD = font_path("sans_bold")
F_ITALIC = font_path("sans_italic")


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def blend(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def lighten(h, t=.5):
    return blend(rgb(h), (255, 255, 255), t)


def background(w, h, bg, accent):
    if not USE_GRADIENT_BACKGROUND:
        return Image.new("RGB", (w, h), rgb(bg))
    top = blend(rgb(bg), rgb(accent), .16)
    bottom = blend(rgb(bg), (0, 0, 0), .22)
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        c = blend(top, bottom, y / max(1, h - 1))
        d.line((0, y, w, y), fill=c)
    return im


def wrap_pixels(draw, text, font, max_w):
    lines = []
    for paragraph in text.splitlines() or [text]:
        words = paragraph.split()
        current = ""
        for word in words:
            trial = word if not current else current + " " + word
            if draw.textbbox((0, 0), trial, font=font)[2] <= max_w:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
    return "\n".join(lines)


def fit(draw, text, path, max_w, max_h, max_size, min_size=16, max_lines=3):
    for size in range(max_size, min_size - 1, -2):
        f = ImageFont.truetype(path, size)
        wrapped = wrap_pixels(draw, text, f, max_w)
        spacing = max(4, size // 6)
        box = draw.multiline_textbbox((0, 0), wrapped, font=f, spacing=spacing, align="center")
        if box[2] - box[0] <= max_w and box[3] - box[1] <= max_h and wrapped.count("\n") + 1 <= max_lines:
            return wrapped, f, spacing
    f = ImageFont.truetype(path, min_size)
    return wrap_pixels(draw, text, f, max_w), f, max(4, min_size // 6)


def center(im, draw, x, y, text, font, fill, spacing=6, shadow=False):
    if shadow and USE_3D_SHADOW:
        layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(layer)
        off = max(3, im.width // 300)
        sd.multiline_text((x + off, y + off), text, font=font, fill=(0, 0, 0, 130), anchor="ma", align="center", spacing=spacing)
        layer = layer.filter(ImageFilter.GaussianBlur(max(2, off // 2)))
        im.paste(layer, (0, 0), layer)
    draw.multiline_text((x, y), text, font=font, fill=fill, anchor="ma", align="center", spacing=spacing)


def volume_index(v):
    for idx, item in enumerate(VOLUMES):
        if item["volume"] == v["volume"]:
            return idx
    return 0


def pizza(im, cx, cy, radius, v, bg):
    """
    Draw a cumulative clockwise 8-slice (45 deg each) pizza emblem centered at (cx, cy).
    Volume 1 gets 1 slice, Volume 2 gets 2 slices, ..., Volume 7 (8th item) gets all 8 slices.
    Each slice retains its own volume's accent color and crust highlight.
    """
    slice_count = min(len(VOLUMES), volume_index(v) + 1)
    scale = 4  # Supersampling factor for smooth anti-aliased wedges
    r_px = int(round(radius * scale))
    pad = max(12, int(r_px * 0.14))
    size_px = (r_px + pad) * 2
    center_px = size_px // 2

    layer = Image.new("RGBA", (size_px, size_px), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    crust_thickness = max(8, int(r_px * 0.13))
    outer_box = (center_px - r_px, center_px - r_px, center_px + r_px, center_px + r_px)
    inner_r = r_px - crust_thickness
    inner_box = (center_px - inner_r, center_px - inner_r, center_px + inner_r, center_px + inner_r)

    bg_rgb = rgb(bg)
    gap_width = max(3, int(r_px * 0.025))

    for s in range(slice_count):
        vol_cfg = VOLUMES[s]
        accent_rgb = rgb(vol_cfg["accent"])
        crust_rgb = lighten(vol_cfg["accent"], 0.45)

        start_deg = -90 + s * 45
        end_deg = start_deg + 45

        # Crust wedge
        d.pieslice(outer_box, start=start_deg, end=end_deg, fill=crust_rgb + (255,))
        # Cheese/topping wedge
        d.pieslice(inner_box, start=start_deg, end=end_deg, fill=accent_rgb + (255,))

        # Pepperoni / topping dots inside each 45-deg slice
        mid_rad = math.radians(start_deg + 22.5)
        for dist_frac, dot_frac in ((0.44, 0.075), (0.70, 0.065)):
            offset_rad = mid_rad + (0.14 if dist_frac < 0.5 else -0.14)
            px = center_px + inner_r * dist_frac * math.cos(offset_rad)
            py = center_px + inner_r * dist_frac * math.sin(offset_rad)
            pr = max(3, inner_r * dot_frac)
            d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=bg_rgb + (255,))

        # Radial cut line for clockwise slice separation
        edge_rad = math.radians(start_deg)
        ex = center_px + r_px * math.cos(edge_rad)
        ey = center_px + r_px * math.sin(edge_rad)
        d.line((center_px, center_px, ex, ey), fill=bg_rgb + (255,), width=gap_width)

    # Final closing cut line if partial pizza (< 8 slices)
    if slice_count < len(VOLUMES):
        end_rad = math.radians(-90 + slice_count * 45)
        ex = center_px + r_px * math.cos(end_rad)
        ey = center_px + r_px * math.sin(end_rad)
        d.line((center_px, center_px, ex, ey), fill=bg_rgb + (255,), width=gap_width)

    # Subtle center hub
    hub_r = max(4, int(r_px * 0.055))
    d.ellipse((center_px - hub_r, center_px - hub_r, center_px + hub_r, center_px + hub_r), fill=bg_rgb + (255,))

    target_size = max(1, size_px // scale)
    layer = layer.resize((target_size, target_size), Image.Resampling.LANCZOS)

    if USE_3D_SHADOW:
        shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
        mask = layer.split()[3]
        off = max(3, int(radius * 0.06))
        shadow.paste((0, 0, 0, 140), (int(cx - target_size / 2 + off), int(cy - target_size / 2 + off)), mask)
        shadow = shadow.filter(ImageFilter.GaussianBlur(max(2, off)))
        im.paste(shadow, (0, 0), shadow)

    im.paste(layer, (int(cx - target_size / 2), int(cy - target_size / 2)), layer)


def portrait(v, w, h, dpi, path):
    s = w / 1600
    im = background(w, h, v["background"], v["accent"]).convert("RGBA")
    d = ImageDraw.Draw(im)
    x = w // 2
    d.rectangle((int(w * .028), int(w * .028), w - int(w * .028), h - int(w * .028)), outline=rgb(v["accent"]), width=max(2, int(w * .0015)))

    def put(text, pathf, y, maxw, maxh, maxsize, minsize, lines, color, shadow=False):
        t, f, sp = fit(d, text, pathf, int(maxw * w), int(maxh * h), max(12, int(maxsize * s)), max(10, int(minsize * s)), lines)
        center(im, d, x, int(y * h), t, f, color, sp, shadow)

    put(JOURNEY, F_SANS, .04, .78, .045, 36, 22, 2, rgb(v["light"]))
    pizza(im, x, h * .19, w * .115, v, v["background"])
    put(SERIES_1, F_SERIF, .35, .86, .06, 82, 50, 1, (255, 255, 255), True)
    put(SERIES_2, F_SERIF, .395, .86, .06, 82, 50, 1, (255, 255, 255), True)
    put(DISCIPLINE, F_SANS, .452, .74, .034, 42, 25, 1, rgb(v["light"]))
    put(HERITAGE, F_ITALIC, .482, .74, .034, 44, 25, 1, rgb(v["accent"]))
    d.line((w * .375, h * .521, w * .625, h * .521), fill=rgb(v["accent"]), width=max(3, int(3 * s)))
    put(f"VOLUME {v['volume']}", F_BOLD, .54, .55, .055, 74, 42, 1, rgb(v["accent"]), True)
    put(v["chapters"], F_SANS, .585, .6, .04, 44, 28, 1, (255, 255, 255))
    put(v["theme"], F_BOLD, .675, .82, .075, 48, 26, 2, rgb(v["light"]))
    put(v["description"], F_SANS, .72, .78, .095, 42, 24, 3, rgb(v["light"]))
    put(AUTHOR, F_BOLD, .92, .55, .04, 50, 30, 1, (255, 255, 255))

    rgb_im = im.convert("RGB")
    path.parent.mkdir(parents=True, exist_ok=True)
    rgb_im.save(path, dpi=(dpi, dpi), optimize=True)
    return rgb_im


def gumroad_thumbnail(v, path):
    """Square 1200x1200 Gumroad thumbnail optimized for Library, Discover, and Profile cards."""
    p = PRESETS["gumroad"]
    w = h = p["w"]
    im = background(w, h, v["background"], v["accent"]).convert("RGBA")
    d = ImageDraw.Draw(im)
    x = w // 2
    d.rectangle((36, 36, w - 36, h - 36), outline=rgb(v["accent"]), width=4)
    pizza(im, x, h * .195, w * .115, v, v["background"])

    def put(text, fp, y, maxw, maxh, maxsize, minsize, lines, color, shadow=False):
        t, f, sp = fit(d, text, fp, int(maxw * w), int(maxh * h), maxsize, minsize, lines)
        center(im, d, x, int(y * h), t, f, color, sp, shadow)

    put(f"{SERIES_1}\n{SERIES_2}", F_SERIF, .37, .88, .15, 62, 38, 2, (255, 255, 255), True)
    put(f"VOLUME {v['volume']}  •  {v['chapters']}", F_BOLD, .53, .82, .07, 48, 28, 1, rgb(v["accent"]), True)
    put(v["theme"], F_BOLD, .61, .84, .11, 44, 26, 2, rgb(v["light"]))
    put(f"{DISCIPLINE} {HERITAGE}", F_SANS, .74, .86, .08, 30, 20, 2, rgb(v["light"]))
    d.line((w * .25, h * .845, w * .75, h * .845), fill=rgb(v["accent"]), width=3)
    put(AUTHOR, F_BOLD, .88, .65, .05, 32, 20, 1, (255, 255, 255))

    rgb_im = im.convert("RGB")
    path.parent.mkdir(parents=True, exist_ok=True)
    rgb_im.save(path, dpi=(p["dpi"], p["dpi"]), optimize=True)
    return rgb_im


def shadow_paste(canvas, cover, pos):
    x, y = pos
    if USE_3D_SHADOW:
        sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        off = max(5, cover.width // 22)
        sd.rectangle((x + off, y + off, x + cover.width + off, y + cover.height + off), fill=(0, 0, 0, 180))
        sh = sh.filter(ImageFilter.GaussianBlur(max(5, cover.width // 28)))
        canvas.paste(sh, (0, 0), sh)
    canvas.paste(cover, (x, y))


def promo(kind, path):
    p = PRESETS[kind]
    w, h = p["w"], p["h"]
    im = background(w, h, "#111827", "#378ADD")
    d = ImageDraw.Draw(im)
    title, f, sp = fit(d, "EXECUTABLE KNOWLEDGE ARCHITECTURE (EKA)", F_BOLD, int(w * .9), int(h * .11), 58 if kind == "website" else 38, 20, 2)
    center(im, d, w // 2, int(h * .045), title, f, (255, 255, 255), sp, True)
    sub, f, sp = fit(d, JOURNEY, F_SANS, int(w * .8), int(h * .07), 32 if kind == "website" else 23, 16, 2)
    center(im, d, w // 2, int(h * .12), sub, f, (170, 178, 190), sp)
    cols = 8 if kind == "website" else 4
    cw = int(w * (.105 if kind == "website" else .145))
    ch = int(cw * 1.6)
    gap = int(w * (.012 if kind == "website" else .022))
    top = int(h * (.20 if kind == "website" else .24))
    for i, v in enumerate(VOLUMES):
        row = i // cols
        col = i % cols
        count = min(cols, len(VOLUMES) - row * cols)
        roww = count * cw + (count - 1) * gap
        sx = (w - roww) // 2
        temp = portrait(v, 500, 800, 72, OUT / "_temporary" / f"v{v['volume']}.png").resize((cw, ch), Image.Resampling.LANCZOS)
        shadow_paste(im, temp, (sx + col * (cw + gap), top + row * (ch + int(h * .07))))
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, dpi=(p["dpi"], p["dpi"]), optimize=True)


def choose_volumes():
    print("\n请选择需要生成的卷：\n0. 全部 8 卷 (1, 2, 3, 4a, 4b, 5, 6, 7)\n指定卷号（支持逗号分隔，如 1, 4a, 4b）")
    raw = input("请输入卷号 [默认 0]：").strip() or "0"
    if raw == "0":
        return VOLUMES
    wanted = {part.strip().lower() for part in raw.split(",") if part.strip()}
    matched = [v for v in VOLUMES if v["volume"].lower() in wanted]
    if not matched:
        print("输入无效，改为生成全部。")
        return VOLUMES
    return matched


def covers(kind, vols):
    if kind == "gumroad" and not USE_GUMROAD_THUMBNAIL:
        print("Gumroad Thumbnail 开关已关闭。")
        return
    p = PRESETS[kind]
    folder = OUT / p["suffix"]
    print(f"\n正在生成：{p['label']} ({p['w']} x {p['h']}, {p['dpi']} DPI)")
    for v in vols:
        out = folder / f"EKA_Volume_{v['volume']}_{p['suffix']}.png"
        if kind == "gumroad":
            gumroad_thumbnail(v, out)
        else:
            portrait(v, p["w"], p["h"], p["dpi"], out)
        print("已生成：", out)


def menu():
    print(f"\n{'=' * 62}\nEKA Cover Generator v{VERSION}\n{'=' * 62}")
    print("自动生成：")
    print("1. Amazon版本")
    print("2. Leanpub版本")
    print("3. 高清印刷版（300 DPI）")
    print("4. 网站宣传横幅版")
    print("5. LinkedIn推广图版")
    print("6. Gumroad Thumbnail（正方形 1200x1200，满足 ≥600x600）")
    print("7. 一次生成全部版本")
    print("0. 退出")
    print(f"\nUSE_3D_SHADOW = {USE_3D_SHADOW}")
    print(f"USE_GRADIENT_BACKGROUND = {USE_GRADIENT_BACKGROUND}")
    print(f"USE_HD_PRINT_VERSION = {USE_HD_PRINT_VERSION}")
    print(f"USE_GUMROAD_THUMBNAIL = {USE_GUMROAD_THUMBNAIL}\n")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    menu()
    c = input("请选择输出类型 [0-7]：").strip()
    if c == "0":
        return
    if c in {"1", "2", "3", "6"}:
        kind = {"1": "amazon", "2": "leanpub", "3": "print", "6": "gumroad"}[c]
        if kind == "print" and not USE_HD_PRINT_VERSION:
            print("高清印刷版开关已关闭。")
            return
        covers(kind, choose_volumes())
        return
    if c == "4":
        promo("website", OUT / "website" / "EKA_7_Volumes_Website_Banner.png")
        return
    if c == "5":
        promo("linkedin", OUT / "linkedin" / "EKA_7_Volumes_LinkedIn.png")
        return
    if c == "7":
        for kind in ("amazon", "leanpub"):
            covers(kind, VOLUMES)
        if USE_GUMROAD_THUMBNAIL:
            covers("gumroad", VOLUMES)
        if USE_HD_PRINT_VERSION:
            covers("print", VOLUMES)
        promo("website", OUT / "website" / "EKA_7_Volumes_Website_Banner.png")
        promo("linkedin", OUT / "linkedin" / "EKA_7_Volumes_LinkedIn.png")
        print("全部版本生成完成：", OUT.resolve())
        return
    print("输入无效，请输入 0-7。")


if __name__ == "__main__":
    main()