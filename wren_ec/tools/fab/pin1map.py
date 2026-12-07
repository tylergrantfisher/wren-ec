# Bottom-side assembly map (as seen from below, like JLC's bottom preview): pin 1 of each polarized part in red.
# usage: pin1map.py dump.json cpl.csv out.png title    (parts not in the CPL are drawn as outlines: not assembled)
import json, sys
from PIL import Image, ImageDraw, ImageFont
import csv
d=json.load(open(sys.argv[1])); OUT=sys.argv[3]; TITLE=sys.argv[4]
FIT={r['Designator'] for r in csv.DictReader(open(sys.argv[2]))}
POL=('U','D','J','USB','Y')          # parts whose orientation matters
xs=[p[0] for p in d['outline']]; ys=[p[1] for p in d['outline']]
parts=[p for p in d['parts'] if any(pd[0] for pd in p['pads'])]
# zoom to the controller area, where all assembled parts are
px=[c for p in parts for pd in p['pads'] for c in (pd[1],pd[3])]; py=[c for p in parts for pd in p['pads'] for c in (pd[2],pd[4])]
x0,x1,y0,y1=min(px)-4,max(px)+4,min(py)-4,max(py)+4; K=40.0
W,H=int((x1-x0)*K),int((y1-y0)*K)+60
im=Image.new('RGB',(W,H),'white'); g=ImageDraw.Draw(im)
try: font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',22); big=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',26)
except Exception: font=big=ImageFont.load_default()
T=lambda x,y:((x1-x)*K,(y-y0)*K+60)     # mirrored in x: seen from below
g.line([T(*p) for p in d['outline']]+[T(*d['outline'][0])],fill=(120,120,120),width=3)
for p in parts:
    fit=p['ref'] in FIT; pol=fit and p['ref'].startswith(POL)
    for num,a,b_,c,e in p['pads']:
        (ax,ay),(cx,cy)=T(a,b_),T(c,e)
        is1 = pol and num in ('1','A1')
        box=[min(ax,cx),min(ay,cy),max(ax,cx),max(ay,cy)]
        if not fit: g.rectangle(box,outline=(170,170,170),width=2); continue
        g.rectangle(box,fill=(220,30,30) if is1 else ((60,60,60) if pol else (175,175,175)))
    tx,ty=T(p['x'],p['y']); g.text((tx,ty),p['ref'],fill=(0,90,200) if pol else ((0,0,0) if fit else (150,150,150)),font=font,anchor='mm',stroke_width=3,stroke_fill='white')
g.text((10,10),TITLE+' - seen from below (bottom side). Red = pin 1. Outlined = not assembled.',fill='black',font=big)
im.save(OUT); print('wrote',OUT, im.size)
