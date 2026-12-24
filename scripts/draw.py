"""Low-level python-pptx primitives, including the XML python-pptx cannot write."""
import tempfile
from pathlib import Path
from lxml import etree
from PIL import Image
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.oxml.ns import qn
from tokens import family_name, FONTS, RADIUS

NS = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'

def _grad(c, a0, a1, ang):
    return (f'<a:gradFill {NS} rotWithShape="1"><a:gsLst>'
            f'<a:gs pos="0"><a:srgbClr val="{c}"><a:alpha val="{a0*1000}"/></a:srgbClr></a:gs>'
            f'<a:gs pos="100000"><a:srgbClr val="{c}"><a:alpha val="{a1*1000}"/></a:srgbClr></a:gs>'
            f'</a:gsLst><a:lin ang="{ang}" scaled="0"/></a:gradFill>')

def card(slide, x, y, w, h, mode, edge):
    """Glass card: fill fades left to right, accent border fades to nothing."""
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = RADIUS / min(w, h)
    sp = s._element.spPr
    for tag in ("a:solidFill", "a:gradFill", "a:noFill", "a:ln", "a:effectLst"):
        for el in sp.findall(qn(tag)):
            sp.remove(el)
    geom = sp.find(qn("a:prstGeom"))
    fill = etree.fromstring(_grad(mode["card"], mode["a0"], mode["a1"], 0))
    geom.addnext(fill)
    ln = etree.fromstring(f'<a:ln {NS} w="10795">{_grad(edge, 100, 8, 2700000)}</a:ln>')
    fill.addnext(ln)
    ln.addnext(etree.fromstring(f'<a:effectLst {NS}/>'))
    st = s._element.find(qn("p:style"))
    if st is not None:
        s._element.remove(st)
    s.name = "Card"
    return s

def text(slide, x, y, w, h, paragraphs, font, anchor="top", align="left", name="Text"):
    """paragraphs: list of dicts {runs:[(str,weight,size,color,track)], lead, bullet, after}"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tb.name = name
    tf = tb.text_frame
    tf.word_wrap, tf.auto_size = True, MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE}[anchor]
    for i, spec in enumerate(paragraphs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"left": PP_ALIGN.LEFT, "right": PP_ALIGN.RIGHT, "center": PP_ALIGN.CENTER}[align]
        p.line_spacing = spec.get("lead", 1.0)
        if spec.get("after"):
            p.space_after = Pt(spec["after"])
        if spec.get("bullet"):
            pPr = p._p.get_or_add_pPr()
            pPr.set("marL", str(Inches(.2))); pPr.set("indent", str(-Inches(.2)))
            face = family_name(font, "Regular")
            pPr.append(etree.fromstring(f'<a:buFont {NS} typeface="{face}" pitchFamily="{FONTS[font]["pitch"]}"/>'))
            pPr.append(etree.fromstring(f'<a:buChar {NS} char="•"/>'))
        for s, weight, size, color, track in spec["runs"]:
            r = p.add_run(); r.text = s
            f = r.font; f.size = Pt(size); f.bold = False
            f.color.rgb = RGBColor.from_string(color)
            rPr = r._r.get_or_add_rPr()
            rPr.set("spc", str(int(round(track * size * 100))))
            rPr.set("kern", "0")
            for tag in ("latin", "ea", "cs"):
                el = etree.SubElement(rPr, qn("a:" + tag))
                el.set("typeface", family_name(font, weight))
                el.set("pitchFamily", str(FONTS[font]["pitch"]))
    return tb

def hairline(slide, x1, y1, x2, y2, color, pt=0.75):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = RGBColor.from_string(color); c.line.width = Pt(pt)
    st = c._element.find(qn("p:style"))
    if st is not None:
        c._element.remove(st)
    return c

def _trim(path):
    """Crop a logo's empty white or transparent margin (a copy; the original is untouched)."""
    im = Image.open(path).convert("RGBA")
    flat = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im).convert("L")
    box = flat.point(lambda v: 255 if v < 246 else 0).getbbox()
    if not box or (box[2]-box[0]) * (box[3]-box[1]) > .8 * im.width * im.height:
        return path
    out = Path(tempfile.mkdtemp()) / (Path(path).stem + ".png")
    im.crop(box).save(out)
    return out

def picture(slide, path, x, y, max_w, max_h, align="left"):
    """Contain-fit a logo or photo without ever distorting it."""
    path = _trim(path)
    iw, ih = Image.open(path).size
    k = min(max_w / iw, max_h / ih)
    w, h = iw * k, ih * k
    if align == "right":
        x = x + max_w - w
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y + (max_h - h) / 2), Inches(w), Inches(h))

def transition(slide, kind, direction=None):
    d = f' dir="{direction}"' if direction else ""
    el = etree.fromstring('<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
                          f'spd="med"><p:{kind}{d}/></p:transition>')
    root = slide._element
    ref = root.find(qn("p:clrMapOvr"))
    (ref if ref is not None else root.find(qn("p:cSld"))).addnext(el)
