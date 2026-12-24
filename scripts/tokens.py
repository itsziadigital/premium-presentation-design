"""Design tokens. Every number was measured from a human-designed reference deck
(20 x 11.25 in) and scaled by 2/3 to a 13.333 x 7.5 in canvas."""
import subprocess
from functools import lru_cache
from PIL import ImageFont

W, H = 13.3333, 7.5
LEFT, CONTENT_W, GUTTER, ROW_GAP = 0.75, 11.83, 0.39, 0.34
TITLE_Y, TITLE_H = 0.56, 0.92
TOP, BOTTOM = 1.80, 6.36
FOOT_Y, FOOT_X2 = 6.57, 11.11
PAD_X, PAD_Y, RADIUS = 0.34, 0.20, 0.07

THEMES = {  # accent, edge, light tint, dark accent
    "blue":    ("009DF5", "1170DE", "D6EEFF", "38BDF8"),
    "purple":  ("7C3AED", "6D28D9", "EDE4FF", "A78BFA"),
    "emerald": ("059669", "047857", "D5F5E8", "34D399"),
    "teal":    ("0D9488", "0F766E", "D3F5F1", "2DD4BF"),
}
MODES = {
    "light": dict(bg="F8FAFD", ink="08072B", body="464646", card="FFFFFF",
                  a0=100, a1=20, rule="464646"),
    "dark":  dict(bg="0B1020", ink="F8FAFC", body="CBD5E1", card="1B2440",
                  a0=92, a1=35, rule="64748B"),
}
# tracking = fraction of the font size. The reference uses -0.044 with Codec Pro;
# wider faces need less or letters touch.
FONTS = {
    "inter":   dict(family="Inter",   track_h=-0.030, track_b=-0.012, pitch=34),
    "poppins": dict(family="Poppins", track_h=-0.022, track_b=-0.008, pitch=34),
    "cambria": dict(family="Cambria", track_h=-0.005, track_b=0.0,    pitch=18),
    "lora":    dict(family="Lora",    track_h=-0.010, track_b=0.0,    pitch=18),
}
SIZE = dict(cover=96, kicker=30, sub=20, title=46, head=26, metric=27,
            body=17, foot=13, aside=30)
LEAD = dict(head=1.0, body=1.08, title=1.0)

def family_name(font, weight):
    base = FONTS[font]["family"]
    return base if weight == "Regular" or font == "cambria" else f"{base} {weight}"

@lru_cache(None)
def font_file(font, weight):
    """Exact face only. fc-match silently returns a near weight, so list and compare."""
    if font == "cambria":      # Caladea has the same widths where Cambria is absent
        return subprocess.run(["fc-match", "-f", "%{file}", "Caladea:style=Regular"],
                              capture_output=True, text=True).stdout
    fam = FONTS[font]["family"]
    named = fam if weight == "Regular" else f"{fam} {weight}"
    for query in (f":family={named}", f":family={fam}:style={weight}"):
        out = subprocess.run(["fc-list", query, "file"], capture_output=True, text=True).stdout
        files = sorted(x.rstrip(": ") for x in out.splitlines() if "Italic" not in x)
        if files:
            return files[0]
    raise SystemExit(f"{fam} {weight} is not installed. Run: python scripts/setup_fonts.py {font}")

@lru_cache(None)
def _face(path, weight):
    f = ImageFont.truetype(path, 1000)
    try:                       # variable fonts (Lora)
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f

def text_width(text, font, weight, size, track):
    """Width in inches, including letter spacing."""
    f = _face(font_file(font, weight), weight)
    return (f.getlength(text) / 1000 * size + track * size * len(text)) / 72

def wrap(text, width, font, weight, size, track):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split(" "):
            trial = f"{cur} {word}" if cur else word
            if cur and text_width(trial, font, weight, size, track) > width * 0.96:
                lines.append(cur); cur = word
            else:
                cur = trial
        lines.append(cur)
    return lines

def line_h(size, lead=1.0):
    return size * 1.20 * lead / 72
