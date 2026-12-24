#!/usr/bin/env python3
"""Build a deck from a JSON spec:  python build.py spec.json out.pptx"""
import json, sys, tempfile
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches
import tokens as T
import draw, art

class Deck:
    def __init__(self, spec, root, scale=1.0):
        self.spec, self.root, self.k = spec, Path(root), scale
        self.font = spec.get("font", "inter")
        self.mode_name = spec.get("mode", "light")
        self.mode = T.MODES[self.mode_name]
        accent, edge, tint, dark = T.THEMES[spec.get("theme", "blue")]
        self.accent = dark if self.mode_name == "dark" else accent
        self.edge, self.tint, self.raw_accent = edge, tint, accent
        self.th, self.tb = T.FONTS[self.font]["track_h"], T.FONTS[self.font]["track_b"]
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Inches(T.W), Inches(T.H)
        self.tmp = Path(tempfile.mkdtemp())
        self.bg = {c: art.background(self.tmp / f"bg{int(c)}.jpg", accent, tint, self.mode["bg"],
                                     self.mode_name == "dark", c) for c in (False, True)}

    def size(self, role):
        v = T.SIZE[role] * self.k
        return max(v, 15) if role == "body" else v

    def run(self, s, weight, role, color):
        track = self.th if weight != "Regular" else self.tb
        return (s, weight, self.size(role), color, track)

    def lines(self, s, width, weight, role):
        track = self.th if weight != "Regular" else self.tb
        return len(T.wrap(s, width, self.font, weight, self.size(role), track))

    def new_slide(self, cover=False):
        s = self.prs.slides.add_slide(self.prs.slide_layouts[5 if not cover else 6])
        pic = s.shapes.add_picture(str(self.bg[cover]), 0, 0, self.prs.slide_width, self.prs.slide_height)
        pic.name = "Background"
        s.shapes._spTree.remove(pic._element); s.shapes._spTree.insert(2, pic._element)
        return s

    def footer(self, s, n):
        draw.hairline(s, T.LEFT, T.FOOT_Y, T.FOOT_X2, T.FOOT_Y, self.mode["rule"], .6)
        label = self.spec.get("page_label", "Slide {n}").format(n=n)
        draw.text(s, 11.3, T.FOOT_Y - .13, 1.28, .28,
                  [{"runs": [self.run(label, "Regular", "foot", self.mode["ink"])]}],
                  self.font, align="right", name="Page number")

    def logo(self, s, path, x, y, w, h, align="left"):
        """In dark mode a logo sits on a white chip so dark lettering stays legible."""
        pic = draw.picture(s, self.root / path, x, y, w, h, align)
        if self.mode_name == "dark":
            px, py, pw, ph = [v / 914400 for v in (pic.left, pic.top, pic.width, pic.height)]
            chip = draw.card(s, px - .08, py - .06, pw + .16, ph + .12,
                             dict(card="FFFFFF", a0=100, a1=100), "FFFFFF")
            pic._element.addprevious(chip._element)

    def title(self, s, value, logo=None):
        width = 8.2 if logo else T.CONTENT_W
        size = self.size("title")
        while T.text_width(value, self.font, "SemiBold", size, self.th) > width * .97:
            size -= 1
            if size < 34:
                raise SystemExit(f"Title too long for one line: {value!r}")
        ph = s.shapes.title
        ph._element.getparent().remove(ph._element)
        box = draw.text(s, T.LEFT, T.TITLE_Y, width, T.TITLE_H,
                        [{"runs": [(value, "SemiBold", size, self.accent, self.th)]}],
                        self.font, anchor="middle", name="Title")
        if logo:
            self.logo(s, logo, 9.1, T.TITLE_Y + .1, T.LEFT + T.CONTENT_W - 9.1, .7, "right")
        return box

    # ---------- cards ----------
    def card_parts(self, c, width):
        """Return the vertical stack of a card as (kind, height, payload)."""
        inner = width - 2 * T.PAD_X
        if c.get("image"):
            inner -= 2.2
        if c.get("aside"):
            inner = width * .60 - T.PAD_X
        parts = []
        if c.get("logo"):
            parts.append(("logo", .60, c["logo"]))
        if c.get("title"):
            full = c["title"] + (" " + c["title_accent"] if c.get("title_accent") else "")
            n = self.lines(full, inner, "SemiBold", "head")
            parts.append(("head", n * T.line_h(self.size("head")), c))
        if c.get("body"):
            n = self.lines(c["body"], inner, "Regular", "body")
            parts.append(("body", n * T.line_h(self.size("body"), T.LEAD["body"]), c["body"]))
        if c.get("bullets"):
            n = sum(self.lines(b, inner - .2, "Regular", "body") for b in c["bullets"])
            parts.append(("bullets", n * T.line_h(self.size("body"), T.LEAD["body"])
                          + (len(c["bullets"]) - 1) * 3 / 72, c["bullets"]))
        if c.get("metric"):
            parts.append(("metric", T.line_h(self.size("metric")), c["metric"]))
        return parts, inner

    @staticmethod
    def stack_h(parts):
        return sum(p[1] for p in parts) + .05 * max(len(parts) - 1, 0)

    def draw_card(self, s, c, x, y, w, h):
        draw.card(s, x, y, w, h, self.mode, self.edge)
        parts, inner = self.card_parts(c, w)
        cy = y + max(T.PAD_Y, min((h - self.stack_h(parts)) / 2, .34))
        x0 = x + T.PAD_X
        ink, body = self.mode["ink"], self.mode["body"]
        for kind, ph, data in parts:
            if kind == "logo":
                self.logo(s, data, x0, cy, min(inner, 2.4), ph)
            elif kind == "head":
                runs = [self.run(data["title"], "SemiBold", "head", ink)]
                if data.get("title_accent"):
                    runs.append(self.run(" " + data["title_accent"], "SemiBold", "head", self.accent))
                draw.text(s, x0, cy, inner, ph, [{"runs": runs}], self.font, name="Card heading")
            elif kind == "body":
                draw.text(s, x0, cy, inner, ph, [{"runs": [self.run(data, "Regular", "body", body)],
                          "lead": T.LEAD["body"]}], self.font, name="Card body")
            elif kind == "bullets":
                draw.text(s, x0, cy, inner, ph, [{"runs": [self.run(b, "Regular", "body", body)],
                          "lead": T.LEAD["body"], "bullet": True, "after": 3} for b in data],
                          self.font, name="Card bullets")
            elif kind == "metric":
                draw.text(s, x0, cy, inner, ph, [{"runs": [self.run(data, "SemiBold", "metric", self.accent)]}],
                          self.font, name="Card metric")
            cy += ph + .05
        if c.get("image"):
            self.logo(s, c["image"], x + w - T.PAD_X - 1.9, y + .25, 1.9, h - .5, "right")
        if c.get("aside"):
            ax = x + w * .62
            draw.hairline(s, ax, y + .28, ax, y + h - .28, self.edge, .75)
            aw = x + w - T.PAD_X - ax - .35
            n = self.lines(c["aside"], aw, "SemiBold", "aside")
            need = n * T.line_h(self.size("aside"))
            if need > h - .3:
                raise OverflowError("aside")
            draw.text(s, ax + .35, y + (h - need) / 2, aw, need,
                      [{"runs": [self.run(c["aside"], "SemiBold", "aside", self.accent)]}],
                      self.font, name="Card aside")

    def cards_slide(self, s, rows):
        widths = [(T.CONTENT_W - T.GUTTER * (len(r) - 1)) / len(r) for r in rows]
        heights = [max(self.stack_h(self.card_parts(c, w)[0]) for c in r) + 2 * T.PAD_Y
                   for r, w in zip(rows, widths)]
        area = T.BOTTOM - T.TOP
        free = area - sum(heights) - T.ROW_GAP * (len(rows) - 1)
        if free < -.001:
            raise OverflowError("cards")
        grow = min(free / len(rows), .55)          # fill the frame, never balloon
        y = T.TOP                                  # top anchored: titles and cards never float
        for r, w, h in zip(rows, widths, heights):
            for i, c in enumerate(r):
                self.draw_card(s, c, T.LEFT + i * (w + T.GUTTER), y, w, h + grow)
            y += h + grow + T.ROW_GAP

    def cover(self, s, sl):
        name, ink = sl["title"], self.mode["ink"]
        size = self.size("cover")
        while T.text_width(name, self.font, "SemiBold", size, self.th) > 9.4:
            size -= 2
        nw = T.text_width(name, self.font, "SemiBold", size, self.th)
        nh = T.line_h(size)
        x, y = .9, 1.0
        if sl.get("kicker"):
            draw.text(s, x, y, nw, .55, [{"runs": [self.run(sl["kicker"], "Regular", "kicker", self.accent)]}],
                      self.font, name="Kicker")
        draw.text(s, x, y + .58, nw + .35, nh, [{"runs": [(name, "SemiBold", size, ink, self.th)]}],
                  self.font, name="Cover title")
        if sl.get("subtitle"):
            sub = sl["subtitle"]
            sw = T.text_width(sub, self.font, "Regular", self.size("sub"), self.tb) + .15
            base = y + .58 + nh + .12
            sx = max(x + nw - sw, x)
            if sx - x > 1.2:           # rule stops short of the subtitle: they never collide
                draw.hairline(s, x, base + .18, sx - .2, base + .18, self.edge, .9)
            draw.text(s, sx, base, sw, .36, [{"runs": [self.run(sub, "Regular", "sub", self.mode["body"])]}],
                      self.font, name="Subtitle")

    def build(self):
        fx = [("fade", None), ("push", "u"), ("wipe", "r")]
        for n, sl in enumerate(self.spec["slides"], 1):
            is_cover = sl["type"] == "cover"
            s = self.new_slide(is_cover)
            if is_cover:
                self.cover(s, sl)
            else:
                self.title(s, sl["title"], sl.get("logo"))
                self.cards_slide(s, sl["rows"])
            self.footer(s, n)
            if sl.get("notes"):
                s.notes_slide.notes_text_frame.text = sl["notes"]
            draw.transition(s, *fx[(n - 1) % len(fx)])
        return self.prs

def build(spec_path, out):
    spec = json.loads(Path(spec_path).read_text())
    for scale in (1.0, .96, .92, .88):      # one scale for the whole deck, never per slide
        try:
            prs = Deck(spec, Path(spec_path).parent, scale).build()
            prs.save(out)
            print(f"saved {out} (type scale {scale})")
            return
        except OverflowError as e:
            print(f"overflow ({e}) at scale {scale}")
    raise SystemExit("Content does not fit. Split a slide (script decks) or ask the user.")

if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
