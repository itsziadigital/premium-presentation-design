"""House-style parts for python-pptx. Units are inches; colours are hex strings."""
from pptx.util import Inches as I, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def _fill(s, c):
    s.fill.solid(); s.fill.fore_color.rgb = RGBColor.from_string(c); s.line.fill.background(); s.shadow.inherit = False

def _text(sl, x, y, w, h, t, size, color="FFFFFF", font="Poppins"):
    f = sl.shapes.add_textbox(I(x), I(y), I(w), I(h)).text_frame; f.word_wrap = True
    f.margin_left = f.margin_right = f.margin_top = f.margin_bottom = 0
    f.text = t; r = f.paragraphs[0].runs[0]; r.font.size = Pt(size); r.font.name = font
    r.font.color.rgb = RGBColor.from_string(color)

def names_box(slide, names, x=0.6, y=4.6, w=7.6, accent="2563EB", dark="0F172A", heading="Presented by:", font="Poppins", icon=None):
    """Dark rounded panel holding every name, exactly as given. icon: path to a white person PNG."""
    cols = 2 if len(names) >= 4 else 1
    rows = -(-len(names) // cols); h = 0.95 + rows * 0.45
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, I(x), I(y), I(w), I(h))
    _fill(box, dark); box.adjustments[0] = 0.06
    _text(slide, x + .35, y + .22, w - .7, .4, heading, 15, font=font + " SemiBold")
    for k, name in enumerate(names):
        cx = x + .35 + (k // rows) * (w - .5) / cols; cy = y + .8 + (k % rows) * .45
        _fill(slide.shapes.add_shape(MSO_SHAPE.OVAL, I(cx), I(cy + .03), I(.3), I(.3)), accent)
        if icon: slide.shapes.add_picture(icon, I(cx + .08), I(cy + .11), I(.14), I(.14))
        _text(slide, cx + .45, cy + .05, (w - .7) / cols - .5, .36, name, 15, font=font)
    return h
