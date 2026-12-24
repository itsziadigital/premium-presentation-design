#!/usr/bin/env python3
"""Make sure '<Family> SemiBold' really exists. Poppins: download (OFL) from Google Fonts.
Lora: cut a static SemiBold from the variable font and name it 'Lora SemiBold'."""
import subprocess, sys, urllib.request
from pathlib import Path

dest = Path.home() / ".fonts"; dest.mkdir(exist_ok=True)

def have(name):
    out = subprocess.run(["fc-list", f":family={name}"], capture_output=True, text=True).stdout
    return bool(out.strip())

want = sys.argv[1].lower() if len(sys.argv) > 1 else "inter"
if want == "cambria":
    print("Cambria ships with Microsoft Office; nothing to install")
    sys.exit()
if want == "poppins" and not have("Poppins SemiBold"):
    base = "https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/"
    for f in ("Poppins-SemiBold.ttf", "OFL.txt"):
        urllib.request.urlretrieve(base + f, dest / f)
if want == "lora" and not have("Lora SemiBold"):
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    src = subprocess.run(["fc-match", "-f", "%{file}", "Lora:style=Regular"],
                         capture_output=True, text=True).stdout
    f = instantiateVariableFont(TTFont(src), {"wght": 600})
    n = f["name"]
    n.names = [r for r in n.names if r.nameID not in (1, 2, 3, 4, 6, 16, 17, 25)]
    for i, v in ((1, "Lora SemiBold"), (2, "Regular"), (3, "Lora SemiBold static"),
                 (4, "Lora SemiBold"), (6, "Lora-SemiBold")):
        n.setName(v, i, 3, 1, 0x409)
    f.save(dest / "Lora-SemiBold-static.ttf")
subprocess.run(["fc-cache", "-f"], check=True)
name = f"{want.title()} SemiBold"
print(f"{name}: {'ready' if have(name) else 'MISSING - install it before building'}")
