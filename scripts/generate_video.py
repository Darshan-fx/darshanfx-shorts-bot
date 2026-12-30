"""Generate a realistic Software-Tutorial style 1080x1920 YouTube Short for Darshan Fx.

Style inspired by Darshan Fx's reference Short:
  - Dark Photoshop / Illustrator / CorelDRAW workspace window (real crisp UI, ZERO AI typos!)
  - Live canvas demo that visually transforms across Hook -> Step 1 -> Step 2 -> Step 3
  - Smooth animated mouse cursor gliding onto each active menu / panel step
  - High-contrast Hinglish/English step subtitle bar + top shortcut pill
  - Free Hindi/Hinglish voiceover via edge-tts (hi-IN-MadhurNeural)
  - Smooth transition into the official animated Darshan Fx pen-nib outro (assets/outro.mp4)
"""

from __future__ import annotations

import asyncio
import os
import subprocess
import textwrap
import time
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import edge_tts
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WIDTH = 1080
HEIGHT = 1920
FPS = 30

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FONTS_DIR = PROJECT_ROOT / ".fonts"
ASSETS_DIR = PROJECT_ROOT / "assets"

FONT_URLS = {
    "Poppins-ExtraBold.ttf": "https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-ExtraBold.ttf",
    "Poppins-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-Bold.ttf",
    "Poppins-SemiBold.ttf": "https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-SemiBold.ttf",
    "Poppins-Medium.ttf": "https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-Medium.ttf",
}

APP_THEMES: Dict[str, Dict[str, str]] = {
    "photoshop": {
        "app_code": "Ps",
        "app_name": "Adobe Photoshop",
        "panel_title": "Layers  |  Properties",
        "menus": "File   Edit   Image   Layer   Select   Filter   View",
        "accent": "#31A8FF",
        "accent2": "#00E0FF",
        "app_bg": "#001E36",
        "demo_word": "PHOTO",
    },
    "illustrator": {
        "app_code": "Ai",
        "app_name": "Adobe Illustrator",
        "panel_title": "Appearance  |  Properties",
        "menus": "File   Edit   Object   Type   Select   Effect   Window",
        "accent": "#FF9A00",
        "accent2": "#FFD166",
        "app_bg": "#331400",
        "demo_word": "DESIGN",
    },
    "coreldraw": {
        "app_code": "Cd",
        "app_name": "CorelDRAW",
        "panel_title": "Objects  |  Properties",
        "menus": "File   Edit   View   Layout   Object   Effects   Text",
        "accent": "#38D353",
        "accent2": "#9EF01A",
        "app_bg": "#082914",
        "demo_word": "PRINT",
    },
    "realestate": {
        "app_code": "RE",
        "app_name": "Poster Studio",
        "panel_title": "Layout  |  Brand Kit",
        "menus": "File   Edit   Layout   Grid   Assets   Export",
        "accent": "#E3B84B",
        "accent2": "#FBE399",
        "app_bg": "#0B1C2D",
        "demo_word": "LUXURY",
    },
    "typography": {
        "app_code": "Ty",
        "app_name": "Type Studio",
        "panel_title": "Character  |  Paragraph",
        "menus": "File   Edit   Type   Styles   Guides   Window",
        "accent": "#A855F7",
        "accent2": "#E879F9",
        "app_bg": "#1D0936",
        "demo_word": "TYPE",
    },
    "color": {
        "app_code": "Cl",
        "app_name": "Color Studio",
        "panel_title": "Swatches  |  Color Guide",
        "menus": "File   Edit   Color   Swatches   Harmony   View",
        "accent": "#FB4B74",
        "accent2": "#FF9E80",
        "app_bg": "#2B0815",
        "demo_word": "COLOR",
    },
    "freelance": {
        "app_code": "Fx",
        "app_name": "Client Workflow",
        "panel_title": "Brief  |  Deliverables",
        "menus": "File   Client   Brief   Draft   Invoice   Export",
        "accent": "#14B8A6",
        "accent2": "#5EEAD4",
        "app_bg": "#052626",
        "demo_word": "CLIENT",
    },
}

DEFAULT_THEME = APP_THEMES["illustrator"]

CHANNEL_NAME = os.getenv("CHANNEL_NAME", "DARSHAN FX")
CHANNEL_HANDLE = os.getenv("CHANNEL_HANDLE", "@DarshanFx01")
CHANNEL_TAGLINE = os.getenv("CHANNEL_TAGLINE", "DESIGNING YOUR IMAGINATION")
TTS_VOICE = os.getenv("TTS_VOICE", "hi-IN-MadhurNeural")
TTS_RATE = os.getenv("TTS_RATE", "+8%")
FALLBACK_VOICES = [TTS_VOICE, "hi-IN-SwaraNeural", "en-IN-PrabhatNeural"]

# Exact panel row center coordinates (used by animated mouse cursor!)
PANEL_X1 = 626
PANEL_X2 = 1044
ROW_Y_STARTS = [740, 896, 1052]
ROW_HEIGHT = 136
CURSOR_TARGETS = [
    (520, 560),                         # Slide 0 (Hook): center canvas
    (PANEL_X1 + 260, ROW_Y_STARTS[0] + 68),  # Slide 1: Step 1 panel row
    (PANEL_X1 + 260, ROW_Y_STARTS[1] + 68),  # Slide 2: Step 2 panel row
    (PANEL_X1 + 260, ROW_Y_STARTS[2] + 68),  # Slide 3: Step 3 panel row
]


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def ensure_fonts() -> Dict[str, Path]:
    """Download clean Poppins TTF fonts once; fall back safely to system fonts."""
    FONTS_DIR.mkdir(parents=True, exist_ok=True)
    paths: Dict[str, Path] = {}
    for fname, url in FONT_URLS.items():
        dest = FONTS_DIR / fname
        if not dest.exists() or dest.stat().st_size < 10_000:
            try:
                print(f"[font] Downloading {fname}...")
                urllib.request.urlretrieve(url, dest)
            except Exception as exc:
                print(f"[font] Warning: could not download {fname}: {exc}")
        if dest.exists() and dest.stat().st_size >= 10_000:
            paths[fname] = dest
    return paths


def load_font(fonts: Dict[str, Path], preferred: str, size: int) -> ImageFont.FreeTypeFont:
    candidates: List[str] = []
    if preferred in fonts:
        candidates.append(str(fonts[preferred]))
    candidates.extend(
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "C:/Windows/Fonts/segoeuib.ttf",
        ]
    )
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def create_cursor_png(out_path: Path) -> Path:
    """Create crisp white/black OS mouse cursor pointer sprite."""
    size = 86
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [
        (6, 4),
        (6, 62),
        (21, 48),
        (33, 74),
        (44, 69),
        (32, 43),
        (53, 43),
    ]
    # Subtle drop shadow
    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.polygon([(x + 3, y + 4) for x, y in pts], fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=3))
    img = Image.alpha_composite(img, shadow)
    d = ImageDraw.Draw(img)
    d.polygon(pts, fill=(255, 255, 255, 255), outline=(15, 18, 24, 255), width=3)
    img.save(out_path, format="PNG")
    return out_path


def draw_software_shell(
    canvas: Image.Image,
    fonts: Dict[str, Path],
    theme: Dict[str, str],
    tip: dict,
    tip_num: int,
    stage: int,
) -> None:
    """Draw realistic dark Adobe/Corel workspace window + caption bars."""
    d = ImageDraw.Draw(canvas)
    accent = hex_to_rgb(theme["accent"])
    accent2 = hex_to_rgb(theme["accent2"])
    app_bg = hex_to_rgb(theme["app_bg"])

    # Outer dark studio backdrop
    d.rectangle((0, 0, WIDTH, HEIGHT), fill=(16, 18, 23, 255))

    # --- TOP BRAND + HOOK HEADER (0..310) ---
    d.rectangle((0, 0, WIDTH, 318), fill=(10, 14, 22, 255))
    d.line([(0, 318), (WIDTH, 318)], fill=accent + (180,), width=3)

    # Darshan Fx logo badge top-left (always visible!)
    logo_path = ASSETS_DIR / "logo.png"
    brand_x = 46
    if logo_path.exists():
        try:
            logo = Image.open(logo_path).convert("RGBA").resize((76, 76), Image.Resampling.LANCZOS)
            mask = Image.new("L", (76, 76), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, 76, 76), fill=255)
            d.ellipse((36, 30, 120, 114), outline=accent + (210,), width=3)
            canvas.paste(logo, (40, 34), mask)
            brand_x = 132
        except Exception:
            pass
    d.text((brand_x, 54), CHANNEL_NAME, font=load_font(fonts, "Poppins-ExtraBold.ttf", 32), fill=(255, 255, 255, 250))

    # Tip pill top-right
    pill_txt = f"TIP #{tip_num:03d}  |  {tip['badge'].upper()}"
    pf = load_font(fonts, "Poppins-Bold.ttf", 22)
    pb = d.textbbox((0, 0), pill_txt, font=pf)
    pw = pb[2] - pb[0]
    px1 = WIDTH - 42 - pw - 40
    d.rounded_rectangle((px1, 46, WIDTH - 42, 96), radius=25, fill=accent + (45,), outline=accent + (200,), width=2)
    d.text((px1 + 20, 57), pill_txt, font=pf, fill=accent2 + (255,))

    # Big bold hook title
    hook = tip["hook"].upper()
    hf = load_font(fonts, "Poppins-ExtraBold.ttf", 62 if len(hook) <= 18 else 52)
    hb = d.textbbox((0, 0), hook, font=hf)
    d.text(((WIDTH - (hb[2] - hb[0])) // 2, 132), hook, font=hf, fill=(255, 255, 255, 255))

    # Glowing shortcut pill
    sc = tip.get("shortcut", "PRO SHORTCUT").upper()
    scf = load_font(fonts, "Poppins-Bold.ttf", 28)
    sb = d.textbbox((0, 0), sc, font=scf)
    sw = sb[2] - sb[0]
    sx1 = (WIDTH - sw) // 2 - 36
    d.rounded_rectangle((sx1, 224, sx1 + sw + 72, 286), radius=31, fill=accent + (255,))
    d.text(((WIDTH - sw) // 2, 237), sc, font=scf, fill=(8, 16, 26, 255))

    # --- SOFTWARE WINDOW (330..1470) ---
    # Menu Bar
    d.rectangle((0, 326, WIDTH, 392), fill=(37, 37, 40, 255))
    d.rounded_rectangle((22, 338, 72, 382), radius=8, fill=app_bg + (255,), outline=accent + (255,), width=2)
    d.text((31, 344), theme["app_code"], font=load_font(fonts, "Poppins-ExtraBold.ttf", 24), fill=accent + (255,))
    d.text((92, 346), theme["menus"], font=load_font(fonts, "Poppins-Medium.ttf", 22), fill=(215, 218, 224, 240))

    # Options Bar
    d.rectangle((0, 392, WIDTH, 456), fill=(48, 48, 52, 255))
    d.line([(0, 456), (WIDTH, 456)], fill=(25, 25, 28, 255), width=2)
    opt_font = load_font(fonts, "Poppins-Medium.ttf", 20)
    d.text((28, 412), f"Tool: Active   |   Opacity: 100%   |   Zoom: 125%   |   {theme['app_name']}", font=opt_font, fill=(195, 200, 210, 230))

    # Active tab bar
    d.rectangle((0, 456, WIDTH, 502), fill=(30, 30, 34, 255))
    tab_txt = f"  darshanfx_{tip['id']}.{'psd' if tip['category']=='photoshop' else 'ai' if tip['category']=='illustrator' else 'cdr' if tip['category']=='coreldraw' else 'studio'}  *"
    tf = load_font(fonts, "Poppins-SemiBold.ttf", 20)
    tb = d.textbbox((0, 0), tab_txt, font=tf)
    tw = tb[2] - tb[0] + 36
    d.rectangle((86, 460, 86 + tw, 502), fill=(54, 54, 58, 255))
    d.line([(86, 460), (86 + tw, 460)], fill=accent + (255,), width=3)
    d.text((98, 469), tab_txt, font=tf, fill=(245, 248, 255, 245))

    # Left Toolbox
    d.rectangle((0, 456, 84, 1470), fill=(40, 40, 44, 255))
    d.line([(84, 456), (84, 1470)], fill=(24, 24, 28, 255), width=2)
    tool_labels = ["V", "A", "P", "T", "M", "G", "B", "I", "Z"]
    tlf = load_font(fonts, "Poppins-Bold.ttf", 22)
    active_tool_idx = min(stage, 3)
    for i, tl in enumerate(tool_labels):
        ty = 486 + i * 74
        box = (14, ty, 70, ty + 56)
        if i == active_tool_idx:
            d.rounded_rectangle(box, radius=10, fill=accent + (55,), outline=accent + (255,), width=2)
            tc = accent2 + (255,)
        else:
            d.rounded_rectangle(box, radius=10, fill=(56, 56, 62, 160))
            tc = (190, 196, 205, 215)
        lbb = d.textbbox((0, 0), tl, font=tlf)
        d.text((42 - (lbb[2] - lbb[0]) // 2, ty + 14), tl, font=tlf, fill=tc)

    # Bottom Foreground/Background swatches inside toolbox
    d.rectangle((22, 1340, 52, 1370), fill=(255, 255, 255, 255), outline=(20, 20, 22, 255), width=2)
    d.rectangle((36, 1358, 66, 1388), fill=accent + (255,), outline=(20, 20, 22, 255), width=2)

    # Center Canvas Workspace Background
    d.rectangle((86, 502, 608, 1470), fill=(58, 58, 62, 255))

    # --- RIGHT FLOATING PANEL (610..1060) ---
    d.rounded_rectangle((610, 520, 1060, 1446), radius=18, fill=(38, 38, 42, 255), outline=(72, 72, 78, 255), width=2)
    d.rounded_rectangle((610, 520, 1060, 586), radius=18, fill=(50, 50, 56, 255))
    d.rectangle((610, 564, 1060, 586), fill=(50, 50, 56, 255))
    d.line([(610, 586), (1060, 586)], fill=accent + (180,), width=2)
    d.text((634, 540), theme["panel_title"], font=load_font(fonts, "Poppins-Bold.ttf", 24), fill=(240, 244, 250, 250))

    # Live panel status readout
    status_line = "BEFORE  (Raw Canvas)" if stage == 0 else f"APPLYING STEP 0{stage} OF 3..."
    d.rounded_rectangle((632, 608, 1038, 664), radius=12, fill=(28, 28, 32, 255), outline=accent + (120,), width=1)
    d.text((652, 622), status_line, font=load_font(fonts, "Poppins-SemiBold.ttf", 21), fill=accent2 + (245,))

    # Section title
    d.text((634, 690), "STEPS TO FOLLOW", font=load_font(fonts, "Poppins-Bold.ttf", 19), fill=(170, 178, 192, 230))

    # 3 interactive panel rows (matching CURSOR_TARGETS!)
    row_f = load_font(fonts, "Poppins-SemiBold.ttf", 23)
    num_f = load_font(fonts, "Poppins-ExtraBold.ttf", 22)
    tag_f = load_font(fonts, "Poppins-Bold.ttf", 16)

    for idx, step_text in enumerate(tip["steps"]):
        ry1 = ROW_Y_STARTS[idx]
        ry2 = ry1 + ROW_HEIGHT
        is_active = stage == idx + 1
        is_done = stage > idx + 1

        if is_active:
            d.rounded_rectangle(
                (PANEL_X1, ry1, PANEL_X2, ry2),
                radius=14,
                fill=accent + (52,),
                outline=accent + (255,),
                width=3,
            )
            badge_fill = accent + (255,)
            badge_fg = (8, 16, 26, 255)
            txt_col = (255, 255, 255, 255)
            state_lbl = "ACTIVE"
        elif is_done:
            d.rounded_rectangle(
                (PANEL_X1, ry1, PANEL_X2, ry2),
                radius=14,
                fill=(62, 66, 74, 210),
                outline=accent + (135,),
                width=2,
            )
            badge_fill = accent + (140,)
            badge_fg = (255, 255, 255, 255)
            txt_col = (224, 232, 242, 230)
            state_lbl = "DONE"
        else:
            d.rounded_rectangle(
                (PANEL_X1, ry1, PANEL_X2, ry2),
                radius=14,
                fill=(48, 48, 54, 255),
                outline=(72, 72, 80, 255),
                width=1,
            )
            badge_fill = (76, 78, 86, 255)
            badge_fg = (210, 216, 224, 230)
            txt_col = (190, 198, 210, 210)
            state_lbl = "NEXT"

        # Step number box
        d.rounded_rectangle((PANEL_X1 + 16, ry1 + 18, PANEL_X1 + 66, ry1 + 68), radius=10, fill=badge_fill)
        n_txt = f"0{idx + 1}"
        nbb = d.textbbox((0, 0), n_txt, font=num_f)
        d.text((PANEL_X1 + 41 - (nbb[2] - nbb[0]) // 2, ry1 + 29), n_txt, font=num_f, fill=badge_fg)

        # Mini status label
        d.text((PANEL_X1 + 18, ry1 + 86), state_lbl, font=tag_f, fill=accent2 + (230,) if is_active else (160, 168, 182, 200))

        # Step copy neatly wrapped
        lines = textwrap.wrap(step_text, width=23)[:3]
        ty = ry1 + 18
        for line in lines:
            d.text((PANEL_X1 + 84, ty), line, font=row_f, fill=txt_col)
            ty += 31

    # Mini sliders decoration at bottom of Appearance panel (authentic Adobe look!)
    sy = 1232
    d.text((634, sy), "STRENGTH", font=load_font(fonts, "Poppins-Bold.ttf", 18), fill=(170, 178, 192, 220))
    pct = [0.22, 0.50, 0.78, 1.0][stage]
    d.rounded_rectangle((634, sy + 32, 1034, sy + 46), radius=7, fill=(64, 66, 72, 255))
    d.rounded_rectangle((634, sy + 32, 634 + int(400 * pct), sy + 46), radius=7, fill=accent + (255,))
    knob_x = 634 + int(400 * pct)
    d.ellipse((knob_x - 12, sy + 27, knob_x + 12, sy + 51), fill=(255, 255, 255, 255), outline=accent + (255,), width=3)

    d.rounded_rectangle((634, 1318, 1034, 1398), radius=14, fill=(28, 30, 36, 255), outline=(72, 74, 82, 255), width=2)
    res_txt = "RAW PREVIEW" if stage == 0 else "LIVE UPDATE ACTIVE" if stage < 3 else "FINAL PRO RESULT READY"
    rf = load_font(fonts, "Poppins-Bold.ttf", 22)
    rbb = d.textbbox((0, 0), res_txt, font=rf)
    d.text((834 - (rbb[2] - rbb[0]) // 2, 1344), res_txt, font=rf, fill=accent2 + (255,) if stage == 3 else (225, 232, 240, 230))

    # --- LIVE VISUAL CANVAS ARTBOARD (Inside 112..582, 560..1360) ---
    draw_canvas_demo(canvas, fonts, theme, tip, stage)

    # Subtle branded watermark logo on bottom-right corner of artboard (always visible!)
    if logo_path.exists():
        try:
            wm = Image.open(logo_path).convert("RGBA").resize((66, 66), Image.Resampling.LANCZOS)
            wm_mask = Image.new("L", (66, 66), 0)
            ImageDraw.Draw(wm_mask).ellipse((0, 0, 66, 66), fill=230)
            canvas.paste(wm, (498, 594), wm_mask)
        except Exception:
            pass

    # --- WINDOWS-STYLE TASKBAR STRIP (1470..1536) ---
    d.rectangle((0, 1470, WIDTH, 1536), fill=(24, 28, 36, 255))
    d.line([(0, 1470), (WIDTH, 1470)], fill=(58, 66, 80, 255), width=2)
    d.rounded_rectangle((28, 1484, 238, 1522), radius=19, fill=(40, 46, 58, 255))
    d.text((54, 1492), "Search", font=load_font(fonts, "Poppins-Medium.ttf", 19), fill=(170, 178, 192, 220))
    for i, (code, bg, fg) in enumerate(
        [("Ps", "#001E36", "#31A8FF"), ("Ai", "#331400", "#FF9A00"), ("Cd", "#082914", "#38D353")]
    ):
        bx = 440 + i * 74
        d.rounded_rectangle((bx, 1482, bx + 48, 1524), radius=8, fill=hex_to_rgb(bg) + (255,), outline=hex_to_rgb(fg) + (255,), width=2)
        d.text((bx + 11, 1490), code, font=load_font(fonts, "Poppins-ExtraBold.ttf", 20), fill=hex_to_rgb(fg) + (255,))
    d.text((870, 1491), CHANNEL_HANDLE, font=load_font(fonts, "Poppins-SemiBold.ttf", 20), fill=(205, 218, 235, 220))

    # --- BIG MOBILE SUBTITLE / EXPLANATION BAR (1536..1906) ---
    d.rectangle((0, 1536, WIDTH, HEIGHT), fill=(10, 14, 22, 255))
    d.line([(0, 1536), (WIDTH, 1536)], fill=accent + (170,), width=3)

    if stage == 0:
        cap_kicker = "WATCH HOW TO DO IT"
        cap_text = tip["title"].replace("#Shorts", "").replace("#shorts", "").strip()
    else:
        cap_kicker = f"STEP {stage} OF 3"
        cap_text = tip["steps"][stage - 1]

    kf = load_font(fonts, "Poppins-Bold.ttf", 26)
    kb = d.textbbox((0, 0), cap_kicker, font=kf)
    d.text(((WIDTH - (kb[2] - kb[0])) // 2, 1574), cap_kicker, font=kf, fill=accent2 + (255,))

    cf = load_font(fonts, "Poppins-ExtraBold.ttf", 48 if len(cap_text) <= 36 else 40)
    lines = textwrap.wrap(cap_text, width=25 if len(cap_text) <= 36 else 28)[:3]
    cy = 1630
    for line in lines:
        lb = d.textbbox((0, 0), line, font=cf)
        d.text(((WIDTH - (lb[2] - lb[0])) // 2, cy), line, font=cf, fill=(255, 255, 255, 255))
        cy += (lb[3] - lb[1]) + 18


def draw_canvas_demo(
    canvas: Image.Image,
    fonts: Dict[str, Path],
    theme: Dict[str, str],
    tip: dict,
    stage: int,
) -> None:
    """Render an authentic artboard preview that visibly evolves from stage 0 -> 3."""
    d = ImageDraw.Draw(canvas)
    accent = hex_to_rgb(theme["accent"])
    accent2 = hex_to_rgb(theme["accent2"])

    cx1, cy1, cx2, cy2 = 114, 578, 580, 1344
    art_w = cx2 - cx1
    art_h = cy2 - cy1
    mid_x = (cx1 + cx2) // 2
    mid_y = (cy1 + cy2) // 2

    # Canvas drop shadow
    d.rounded_rectangle((cx1 + 8, cy1 + 10, cx2 + 8, cy2 + 10), radius=10, fill=(20, 20, 24, 190))

    cat = tip.get("category", "illustrator")

    # Background of artboard transforms cleanly across stages!
    if cat == "realestate":
        bg = (14, 24, 38) if stage >= 1 else (48, 50, 56)
    elif cat == "color":
        bgs = [(48, 48, 54), (24, 32, 48), (18, 22, 42), (16, 18, 34)]
        bg = bgs[stage]
    else:
        bg = (30, 34, 44) if stage >= 2 else (44, 46, 52)
    d.rounded_rectangle((cx1, cy1, cx2, cy2), radius=8, fill=bg + (255,), outline=(96, 102, 114, 255), width=2)

    # Subtle alignment guides appear in stage >= 1
    if stage >= 1:
        d.line([(cx1 + 36, cy1), (cx1 + 36, cy2)], fill=(0, 212, 255, 75), width=1)
        d.line([(cx2 - 36, cy1), (cx2 - 36, cy2)], fill=(0, 212, 255, 75), width=1)
        d.line([(cx1, cy1 + 120), (cx2, cy1 + 120)], fill=(0, 212, 255, 75), width=1)

    # BEFORE / AFTER badge top-left inside artboard
    tag_txt = "BEFORE" if stage == 0 else "AFTER" if stage == 3 else f"STEP 0{stage}"
    tag_bg = (110, 114, 124, 220) if stage == 0 else accent + (245,)
    tag_fg = (255, 255, 255, 255) if stage == 0 else (8, 16, 26, 255)
    tf = load_font(fonts, "Poppins-ExtraBold.ttf", 22)
    tb = d.textbbox((0, 0), tag_txt, font=tf)
    tw = tb[2] - tb[0] + 34
    d.rounded_rectangle((cx1 + 24, cy1 + 24, cx1 + 24 + tw, cy1 + 70), radius=12, fill=tag_bg)
    d.text((cx1 + 41, cy1 + 33), tag_txt, font=tf, fill=tag_fg)

    # Hero Artwork Transform — inspired directly by Darshan Fx's DESIGN double-outline sample!
    word = theme["demo_word"]
    wf = load_font(fonts, "Poppins-ExtraBold.ttf", 104 if len(word) <= 5 else 92)
    wb = d.textbbox((0, 0), word, font=wf)
    ww = wb[2] - wb[0]
    wh = wb[3] - wb[1]
    tx = mid_x - ww // 2
    ty = mid_y - wh // 2 - 42

    if cat == "realestate":
        # Stylized luxury building poster card mockup
        bx1, by1, bx2, by2 = cx1 + 54, cy1 + 140, cx2 - 54, cy2 - 140
        d.rounded_rectangle((bx1, by1, bx2, by2), radius=18, fill=(22, 34, 52, 255), outline=accent + (220 if stage >= 2 else 80,), width=3)
        # Building silhouette bars
        for i, h in enumerate([190, 270, 230, 160]):
            lx = bx1 + 54 + i * 68
            bar_col = accent + (90 + i * 25,) if stage >= 1 else (90, 96, 108, 255)
            d.rectangle((lx, by1 + 310 - h, lx + 48, by1 + 310), fill=bar_col)
            if stage >= 2:
                for wy in range(by1 + 310 - h + 18, by1 + 290, 26):
                    d.rectangle((lx + 10, wy, lx + 20, wy + 12), fill=accent2 + (220,))
                    d.rectangle((lx + 28, wy, lx + 38, wy + 12), fill=accent2 + (220,))
        if stage >= 2:
            d.rounded_rectangle((bx1 + 42, by2 - 150, bx2 - 42, by2 - 72), radius=16, fill=accent + (255,))
            pf = load_font(fonts, "Poppins-ExtraBold.ttf", 30)
            pt = "3 BHK LUXURY" if stage == 2 else "BOOK SITE VISIT"
            pbb = d.textbbox((0, 0), pt, font=pf)
            d.text((mid_x - (pbb[2] - pbb[0]) // 2, by2 - 132), pt, font=pf, fill=(10, 20, 32, 255))
        d.text((bx1 + 36, by1 + 332), "PRIME TOWER", font=load_font(fonts, "Poppins-ExtraBold.ttf", 36), fill=(255, 255, 255, 255))
        if stage >= 1:
            d.text((bx1 + 36, by1 + 378), "Starting ₹65 Lakhs*", font=load_font(fonts, "Poppins-SemiBold.ttf", 24), fill=accent2 + (240,))
    elif cat == "color":
        # Live 60-30-10 color palette swatch transformation
        swatches = [
            (0.60, (12, 26, 46) if stage >= 1 else (92, 92, 96), "60% BASE"),
            (0.30, accent if stage >= 2 else (130, 130, 136), "30% BRAND"),
            (0.10, accent2 if stage >= 3 else (175, 175, 182), "10% CTA"),
        ]
        sy = cy1 + 150
        for ratio, col, lbl in swatches:
            sh = int(420 * ratio) + 46
            d.rounded_rectangle((cx1 + 52, sy, cx2 - 52, sy + sh), radius=16, fill=col + (255,), outline=(255, 255, 255, 90), width=2)
            lf = load_font(fonts, "Poppins-Bold.ttf", 26)
            d.text((cx1 + 80, sy + sh // 2 - 16), lbl, font=lf, fill=(255, 255, 255, 245) if col[0] < 140 else (12, 18, 28, 255))
            sy += sh + 28
    else:
        # Authentic Illustrator/Photoshop/Corel double-stroke live text transformation!
        if stage >= 3:
            # Outer thick accent2 / dark halo stroke (just like sample frame 7!)
            d.text((tx, ty), word, font=wf, fill=(255, 255, 255, 255), stroke_width=20, stroke_fill=(8, 18, 38, 255))
            d.text((tx, ty), word, font=wf, fill=(255, 255, 255, 255), stroke_width=10, stroke_fill=accent + (255,))
        elif stage == 2:
            # Glowing single cyan/accent outline
            d.text((tx, ty), word, font=wf, fill=(255, 255, 255, 255), stroke_width=10, stroke_fill=accent + (255,))
        elif stage == 1:
            # Thin selection stroke + anchor handles
            d.text((tx, ty), word, font=wf, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=accent2 + (255,))
        else:
            # Raw plain white text
            d.text((tx, ty), word, font=wf, fill=(255, 255, 255, 255))

        # Vector selection bounding box + anchor squares (exact Illustrator look!)
        pad = 18
        box = (tx - pad, ty - 6, tx + ww + pad, ty + wh + 28)
        d.rectangle(box, outline=(66, 165, 245, 240), width=2)
        for hx, hy in [
            (box[0], box[1]),
            ((box[0] + box[2]) // 2, box[1]),
            (box[2], box[1]),
            (box[0], (box[1] + box[3]) // 2),
            (box[2], (box[1] + box[3]) // 2),
            (box[0], box[3]),
            ((box[0] + box[2]) // 2, box[3]),
            (box[2], box[3]),
        ]:
            d.rectangle((hx - 6, hy - 6, hx + 6, hy + 6), fill=(255, 255, 255, 255), outline=(66, 165, 245, 255), width=2)

    # Bottom canvas info bar
    note_txt = "PLAIN RAW OBJECT" if stage == 0 else f"APPLY: {tip.get('shortcut', 'PRO RULE').upper()}" if stage < 3 else "CLEAN VECTOR RESULT!"
    nf = load_font(fonts, "Poppins-Bold.ttf", 22)
    nb = d.textbbox((0, 0), note_txt, font=nf)
    d.rounded_rectangle((cx1 + 32, cy2 - 90, cx2 - 32, cy2 - 32), radius=14, fill=(14, 18, 28, 235), outline=accent + (180,), width=2)
    d.text((mid_x - (nb[2] - nb[0]) // 2, cy2 - 74), note_txt, font=nf, fill=accent2 + (255,) if stage >= 2 else (225, 232, 242, 235))


def make_fallback_cta_slide(
    fonts: Dict[str, Path],
    theme: Dict[str, str],
) -> Image.Image:
    """Fallback static outro slide if assets/outro.mp4 is missing."""
    img = Image.new("RGBA", (WIDTH, HEIGHT), (8, 16, 28, 255))
    d = ImageDraw.Draw(img)
    accent = hex_to_rgb(theme["accent"])
    logo_path = ASSETS_DIR / "logo.png"
    text_y = 860
    if logo_path.exists():
        try:
            logo = Image.open(logo_path).convert("RGBA").resize((280, 280), Image.Resampling.LANCZOS)
            mask = Image.new("L", (280, 280), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, 280, 280), fill=255)
            d.ellipse((WIDTH // 2 - 148, 572, WIDTH // 2 + 148, 868), outline=accent + (220,), width=6)
            img.paste(logo, (WIDTH // 2 - 140, 580), mask)
            text_y = 920
        except Exception:
            pass
    nf = load_font(fonts, "Poppins-ExtraBold.ttf", 84)
    nb = d.textbbox((0, 0), CHANNEL_NAME, font=nf)
    d.text(((WIDTH - (nb[2] - nb[0])) // 2, text_y), CHANNEL_NAME, font=nf, fill=(255, 255, 255, 255))
    tf = load_font(fonts, "Poppins-SemiBold.ttf", 30)
    tb = d.textbbox((0, 0), CHANNEL_TAGLINE, font=tf)
    d.text(((WIDTH - (tb[2] - tb[0])) // 2, text_y + 116), CHANNEL_TAGLINE, font=tf, fill=accent + (255,))
    return img.convert("RGB")


async def _synthesize_edge_tts(text: str, out_mp3: Path, voice: str, rate: str) -> None:
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await communicate.save(str(out_mp3))


def generate_voiceover(script_text: str, out_mp3: Path) -> None:
    """Generate Hindi/Hinglish voiceover with automatic retry + voice fallback."""
    last_err: Optional[Exception] = None
    seen = set()
    voices = [v for v in FALLBACK_VOICES if not (v in seen or seen.add(v))]

    for voice in voices:
        for attempt in range(1, 4):
            try:
                print(f"[tts] Generating voiceover ({voice}, attempt {attempt})...")
                asyncio.run(_synthesize_edge_tts(script_text, out_mp3, voice, TTS_RATE))
                if out_mp3.exists() and out_mp3.stat().st_size > 2_000:
                    print(f"[tts] Saved audio: {out_mp3} ({out_mp3.stat().st_size} bytes)")
                    return
            except Exception as exc:
                last_err = exc
                wait_s = attempt * 2
                print(f"[tts] Attempt failed ({voice}): {exc}. Retrying in {wait_s}s...")
                time.sleep(wait_s)
    raise RuntimeError(f"Failed to generate TTS audio after all retries: {last_err}")


def probe_duration(media_path: Path) -> float:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(media_path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(result.stdout.strip())


def assemble_video(
    slide_paths: List[Path],
    cursor_path: Path,
    audio_path: Path,
    out_mp4: Path,
    accent_hex: str,
) -> float:
    """Stitch 4 software-UI stages + smooth gliding mouse cursor + official Darshan Fx outro."""
    audio_dur = probe_duration(audio_path)
    outro_path = ASSETS_DIR / "outro.mp4"
    has_outro = outro_path.exists() and outro_path.stat().st_size > 20_000
    outro_dur = probe_duration(outro_path) if has_outro else 2.2

    # Ensure comfortable pacing where voice ends right over the animated outro
    xf_outro = 0.32
    total_dur = max(audio_dur + 0.85, 13.5)
    tut_dur = max(total_dur - outro_dur + xf_outro, 10.5)
    final_dur = tut_dur - xf_outro + outro_dur

    fade = 0.28
    weights = [0.22, 0.26, 0.26, 0.26]
    durs = [tut_dur * w for w in weights]
    t1 = durs[0]
    t2 = durs[0] + durs[1]
    t3 = durs[0] + durs[1] + durs[2]

    input_lens = [d + fade for d in durs]
    bg_music = ASSETS_DIR / "bg_music.mp3"
    has_bgm = bg_music.exists() and bg_music.stat().st_size > 10_000
    bar_color = "0x" + accent_hex.lstrip("#")

    # Cursor smoothstep motion expression between CURSOR_TARGETS
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = CURSOR_TARGETS
    cx_expr = (
        f"if(lt(t,{t1:.3f}),{x0}+({x1}-{x0})*min(1,max(0,(t-{max(0,t1-0.65):.3f})/0.65)),"
        f"if(lt(t,{t2:.3f}),{x1}+({x2}-{x1})*min(1,max(0,(t-{max(0,t2-0.65):.3f})/0.65)),"
        f"if(lt(t,{t3:.3f}),{x2}+({x3}-{x2})*min(1,max(0,(t-{max(0,t3-0.65):.3f})/0.65)),{x3})))"
    )
    cy_expr = (
        f"if(lt(t,{t1:.3f}),{y0}+({y1}-{y0})*min(1,max(0,(t-{max(0,t1-0.65):.3f})/0.65)),"
        f"if(lt(t,{t2:.3f}),{y1}+({y2}-{y1})*min(1,max(0,(t-{max(0,t2-0.65):.3f})/0.65)),"
        f"if(lt(t,{t3:.3f}),{y2}+({y3}-{y2})*min(1,max(0,(t-{max(0,t3-0.65):.3f})/0.65)),{y3})))"
    )

    inputs: List[str] = []
    # 0..3: 4 tutorial stage PNGs
    for sp, ln in zip(slide_paths[:4], input_lens):
        inputs.extend(["-loop", "1", "-t", f"{ln:.3f}", "-i", str(sp)])
    # 4: outro clip (or fallback PNG)
    if has_outro:
        inputs.extend(["-i", str(outro_path)])
    else:
        inputs.extend(["-loop", "1", "-t", f"{outro_dur + fade:.3f}", "-i", str(slide_paths[4])])
    # 5: mouse cursor sprite
    inputs.extend(["-loop", "1", "-t", f"{tut_dur:.3f}", "-i", str(cursor_path)])
    # 6: bottom animated progress bar strip
    inputs.extend(["-f", "lavfi", "-i", f"color=c={bar_color}:s={WIDTH}x14:r={FPS}:d={final_dur:.3f}"])
    # 7: voiceover audio
    inputs.extend(["-i", str(audio_path)])
    if has_bgm:
        inputs.extend(["-stream_loop", "-1", "-i", str(bg_music)])

    fc: List[str] = []
    for i in range(4):
        fc.append(f"[{i}:v]scale={WIDTH}:{HEIGHT},fps={FPS},format=yuv420p,setsar=1[v{i}]")
    fc.append(f"[4:v]scale={WIDTH}:{HEIGHT},fps={FPS},format=yuv420p,setsar=1,setpts=PTS-STARTPTS[voutro]")

    fc.append(f"[v0][v1]xfade=transition=fade:duration={fade}:offset={t1:.3f}[x1]")
    fc.append(f"[x1][v2]xfade=transition=fade:duration={fade}:offset={t2:.3f}[x2]")
    fc.append(f"[x2][v3]xfade=transition=fade:duration={fade}:offset={t3:.3f}[xtut]")

    # Overlay animated mouse cursor on tutorial section ONLY
    fc.append(f"[5:v]format=rgba[cur]")
    fc.append(f"[xtut][cur]overlay=x='{cx_expr}':y='{cy_expr}':eval=frame:shortest=1[xtut_cur]")

    # Smooth fade into official Darshan Fx pen-nib particle outro!
    fc.append(f"[xtut_cur][voutro]xfade=transition=fadewhite:duration={xf_outro}:offset={tut_dur - xf_outro:.3f}[vfull]")

    # Animated progress bar along bottom edge
    fc.append(f"[6:v]format=yuv420p[bar]")
    fc.append(f"[vfull][bar]overlay=x='-w+(w*t/{final_dur:.3f})':y={HEIGHT - 14}:eval=frame:shortest=1[vout]")

    if has_bgm:
        fc.append(
            f"[7:a]apad=pad_dur=3.0,atrim=0:{final_dur:.3f}[vo];"
            f"[8:a]volume=0.075,atrim=0:{final_dur:.3f}[bgm];"
            f"[vo][bgm]amix=inputs=2:duration=first:dropout_transition=2,volume=1.35[aout]"
        )
    else:
        fc.append(f"[7:a]apad=pad_dur=3.0,atrim=0:{final_dur:.3f}[aout]")

    cmd = [
        "ffmpeg",
        "-y",
        *inputs,
        "-filter_complex",
        ";".join(fc),
        "-map",
        "[vout]",
        "-map",
        "[aout]",
        "-t",
        f"{final_dur:.3f}",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "21",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        "44100",
        "-movflags",
        "+faststart",
        str(out_mp4),
    ]

    print(f"[ffmpeg] Rendering {out_mp4.name} ({final_dur:.1f}s, outro={has_outro}, bgm={has_bgm})...")
    subprocess.run(cmd, check=True)
    return final_dur


def generate_short(tip: dict, tip_num: int, work_dir: Path) -> Tuple[Path, float]:
    """Generate audio + 4 software tutorial UI frames + cursor + official outro MP4."""
    work_dir.mkdir(parents=True, exist_ok=True)
    fonts = ensure_fonts()
    theme = APP_THEMES.get(tip.get("category", ""), DEFAULT_THEME)

    slide_paths: List[Path] = []
    for stage in range(4):
        canvas = Image.new("RGBA", (WIDTH, HEIGHT), (16, 18, 23, 255))
        draw_software_shell(canvas, fonts, theme, tip, tip_num, stage)
        p = work_dir / f"stage_{stage}.png"
        canvas.convert("RGB").save(p, format="PNG", optimize=True)
        slide_paths.append(p)

    # Fallback static outro slide (only used if assets/outro.mp4 missing)
    fallback_p = work_dir / "stage_cta.png"
    make_fallback_cta_slide(fonts, theme).save(fallback_p, format="PNG", optimize=True)
    slide_paths.append(fallback_p)

    cursor_path = create_cursor_png(work_dir / "cursor.png")
    audio_path = work_dir / "voice.mp3"
    generate_voiceover(tip["voice_script"], audio_path)

    out_mp4 = work_dir / f"{tip['id']}.mp4"
    dur = assemble_video(slide_paths, cursor_path, audio_path, out_mp4, theme["accent"])
    print(f"[done] Short generated: {out_mp4} ({dur:.1f}s, {out_mp4.stat().st_size / (1024*1024):.2f} MB)")
    return out_mp4, dur


if __name__ == "__main__":
    import json
    import sys

    bank_path = PROJECT_ROOT / "data" / "tips_bank.json"
    tips = json.loads(bank_path.read_text(encoding="utf-8"))
    idx = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    generate_short(tips[idx % len(tips)], idx + 1, PROJECT_ROOT / "output")
