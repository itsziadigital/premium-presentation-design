#!/usr/bin/env python3
"""Geometry, type and content checks.  python lint.py out.pptx [original.pptx]"""
import sys, re
from collections import Counter
from pptx import Presentation
import tokens as T

def words(prs):
    out = []
    def walk(shapes):
        for s in shapes:
            if s.shape_type == 6:
                yield from walk(s.shapes)
            else:
                yield s
    for slide in prs.slides:
        t = " ".join(s.text_frame.text for s in walk(slide.shapes) if s.has_text_frame)
        out.append(Counter(re.sub(r"\bSlide\s+\d+\b", "", t).split()))
    return out

def main(path, original=None):
    prs, bad = Presentation(path), []
    for n, slide in enumerate(prs.slides, 1):
        boxes = []
        for s in slide.shapes:
            x, y, w, h = [v / 914400 for v in (s.left, s.top, s.width, s.height)]
            if s.name != "Background" and (x < -.01 or y < -.01 or x + w > T.W + .01 or y + h > T.H + .01):
                bad.append(f"slide {n}: {s.name} leaves the canvas")
            if s.has_text_frame and s.text_frame.text.strip() and s.shape_type == 17:
                boxes.append((s.name, x, y, x + w, y + h))
        for i, a in enumerate(boxes):
            for b in boxes[i+1:]:
                if min(a[3], b[3]) - max(a[1], b[1]) > .03 and min(a[4], b[4]) - max(a[2], b[2]) > .03:
                    bad.append(f"slide {n}: '{a[0]}' overlaps '{b[0]}'")
        xml = slide._element.xml
        if 'b="1"' in xml:
            bad.append(f"slide {n}: bold flag")
        if re.search(r'typeface="[^"]*Bold"', xml.replace("SemiBold", "Semi")):
            bad.append(f"slide {n}: Bold family")
    if original:
        a, b = words(Presentation(original)), words(prs)
        if len(a) != len(b):
            bad.append(f"slide count {len(a)} -> {len(b)}")
        for n, (x, y) in enumerate(zip(a, b), 1):
            if x != y:
                bad.append(f"slide {n}: words lost {dict(x - y)} added {dict(y - x)}")
    print("\n".join(bad) or "LINT OK")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
