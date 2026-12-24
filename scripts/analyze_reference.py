#!/usr/bin/env python3
"""Measure a reference deck's design DNA.  python analyze_reference.py ref.pptx"""
import sys, re
from collections import Counter
from pptx import Presentation

def walk(shapes):
    for s in shapes:
        yield s
        if s.shape_type == 6:
            yield from walk(s.shapes)

p = Presentation(sys.argv[1])
W, H = p.slide_width / 914400, p.slide_height / 914400
k = 13.3333 / W
print(f"canvas {W:.2f} x {H:.2f} in; values below are scaled by {k:.3f}")
type_use, colors, lefts = Counter(), Counter(), Counter()
for sl in p.slides:
    colors.update(re.findall(r'srgbClr val="(\w{6})"', sl._element.xml))
    for s in walk(sl.shapes):
        if s.has_text_frame and s.text_frame.text.strip():
            lefts[round(s.left / 914400 * k, 2)] += 1
            for para in s.text_frame.paragraphs:
                for r in para.runs:
                    if r.font.size:
                        spc = int(r._r.get_or_add_rPr().get("spc") or 0) / 100
                        type_use[(r.font.name, round(r.font.size.pt * k, 1),
                                  f"track {spc / r.font.size.pt:+.3f}")] += 1
print("type:", *type_use.most_common(), sep="\n  ")
print("colors:", colors.most_common(8))
print("text left edges (scaled, group children are local):", lefts.most_common(6))
xml = "".join(s._element.xml for s in p.slides)
print("gradient fills/strokes:", xml.count("<a:gradFill"), "| transitions:", xml.count("<p:transition"),
      "| animated slides:", xml.count("<p:timing"))
