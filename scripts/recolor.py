"""recolor.py in.pptx out.pptx HEXFROM HEXTO : rotate the deck's one hue (XML colours and pictures), neutrals untouched."""
import sys,re,io,zipfile,colorsys
from PIL import Image
def hls(h): return colorsys.rgb_to_hls(*(int(h[i:i+2],16)/255 for i in (0,2,4)))
src,dst,a,b=sys.argv[1:5]; base=hls(a)[0]; d=hls(b)[0]-base
def near(h,w=.09): return min(abs(h-base),1-abs(h-base))<w
def col(m):
    h,l,s=hls(m.group(2))
    if m.group(2).upper()==a.upper(): new=b.upper()
    elif near(h) and s>.5: new=''.join(f'{round(v*255):02X}' for v in colorsys.hls_to_rgb((h+d)%1,l,s))
    else: new=m.group(2)
    return m.group(1)+new+'"'
def img(data,name):
    im=Image.open(io.BytesIO(data)).convert('RGBA'); al=im.getchannel('A'); H,S,V=im.convert('RGB').convert('HSV').split()
    H=H.point(lambda v:(v+round(d*255))%256 if near(v/255,.14) else v)
    out=Image.merge('HSV',(H,S,V)).convert('RGB').convert('RGBA'); out.putalpha(al)
    f=io.BytesIO()
    if name.lower().endswith('.png'): out.save(f,'PNG')
    else: out.convert('RGB').save(f,'JPEG',quality=92)
    return f.getvalue()
with zipfile.ZipFile(src) as z, zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as o:
    for n in z.namelist():
        x=z.read(n)
        if n.endswith('.xml'): x=re.sub(r'((?:srgbClr val|lastClr)=")([0-9A-Fa-f]{6})"',col,x.decode()).encode()
        elif n.lower().endswith(('.png','.jpg','.jpeg')): x=img(x,n)
        o.writestr(n,x)
