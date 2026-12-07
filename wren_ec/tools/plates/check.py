import json, math
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
g=json.load(open('geo.json')); pcb=g['pcb']
def plate_poly(d):
    assert len(d['polys'])==1, len(d['polys'])
    p=d['polys'][0]; return Polygon(p['outer']), [Polygon(h) for h in p['holes']]
res=[]
def chk(name,ok,detail): res.append((name,ok,detail)); print(('PASS' if ok else 'FAIL'),'-',name,'-',detail)
# ---------- top plate
outer,holes=plate_poly(g['plate'])
cut=[h for h in holes if h.area>150]; small=[h for h in holes if h.area<=150]
chk('plate outline is one closed shape', g['plate']['ok'] and outer.is_valid, 'outer area %.0f mm2'%outer.area)
# each key: exactly one cutout containing its centre, centred on it, long side along the key's sense-pad split normal
okc=0; det=[]
for (r,x,y,rot) in pcb['keys']:
    hit=[c for c in cut if c.contains(Point(x,y))]
    if len(hit)!=1: det.append(r+' hits %d'%len(hit)); continue
    c=hit[0]; cc=c.centroid
    mrr=c.minimum_rotated_rectangle; pts=list(mrr.exterior.coords)
    e=[(pts[i],pts[i+1]) for i in range(2)]; L=[math.dist(*s) for s in e]
    long=e[0] if L[0]>L[1] else e[1]; ang=math.degrees(math.atan2(-(long[1][1]-long[0][1]),long[1][0]-long[0][0]))%180
    exp=rot%180
    off=math.hypot(cc.x-x,cc.y-y); da=min(abs(ang-exp),180-abs(ang-exp))
    if off<0.01 and da<0.5 and abs(max(L)-14.7)<0.05 and abs(min(L)-14.1)<0.05 and abs(c.area-(14.7*14.1-(4-math.pi)*2.075**2))<0.3: okc+=1
    else: det.append('%s off %.3f angle %.1f vs %.1f size %.2fx%.2f area %.2f'%(r,off,ang,exp,max(L),min(L),c.area))
chk('one DynaCap 14.7x14.1 r2.075 cutout per key, centred, long side along key x-axis', okc==len(pcb['keys']) and len(cut)==len(pcb['keys']), '%d/%d keys %s'%(okc,len(pcb['keys']),det))
webs=[]
for i in range(len(cut)):
    for j in range(i+1,len(cut)): webs.append(cut[i].distance(cut[j]))
chk('min web between cutouts >= 1.0 mm', min(webs)>=1.0, 'min %.2f mm'%min(webs))
edge=min(c.distance(outer.exterior) for c in cut)
chk('min cutout-to-edge >= 1.5 mm', edge>=1.5, 'min %.2f mm'%edge)
# holes match PCB
ph={r:(x,y) for r,x,y in pcb['holes']}
pl={r:(x,y,d) for r,x,y,d in g['plate']['npth']}
chk('plate holes = all PCB holes, M2 tap drill 1.6 mm', set(ph)==set(pl) and all(math.dist(ph[r],pl[r][:2])<0.001 and abs(pl[r][2]-1.6)<0.01 for r in ph), '%d holes'%len(ph))
# tapped screw holes: plate web between the 1.6 mm hole and the nearest cutout
sc={r:min(Point(x,y).distance(c) for c in cut)-0.8 for r,x,y in pcb['holes']}
chk('tap hole (1.6) to nearest cutout >= 0.8 mm of plate', all(v>=0.8 for v in sc.values()), 'min %.2f mm (%s)'%(min(sc.values()),min(sc,key=sc.get)))
BOT={'H1','H2','H3','H4','H5'}
# art
art=unary_union([Polygon(s['outer'],s['holes']) for s in g['plate']['silk']])
keep=min(art.distance(c) for c in cut)
chk('wren art inside plate, >= 1 mm from cutouts and holes', outer.contains(art) and keep>=1.0 and all(art.distance(Point(x,y))>=1.1+1 for r,x,y in pcb['holes']), 'art %.1fx%.1f mm, %.2f mm from nearest cutout'%(art.bounds[2]-art.bounds[0],art.bounds[3]-art.bounds[1],keep))
# ---------- bottom plate
bo,bh=plate_poly(g['bottom'])
chk('bottom outline is one closed shape, same outer as plate', g['bottom']['ok'] and abs(bo.area-outer.area)<0.5 and bo.symmetric_difference(outer).area<0.5, 'diff %.3f mm2'%bo.symmetric_difference(outer).area)
bl={r:(x,y,d) for r,x,y,d in g['bottom']['npth']}
chk('bottom holes = PCB H1-H5 only, 2.2 mm', set(bl)==BOT and all(math.dist(ph[r],bl[r][:2])<0.001 and abs(bl[r][2]-2.2)<0.01 for r in BOT), str(sorted(bl)))
win=[h for h in bh if h.area>10]; rst=[h for h in bh if h.area<=10]
cy={r:box(a,b,c,d) for r,a,b,c,d in pcb['back']}
chk('window exposes J3 and SW1 courtyards fully', len(win)==1 and win[0].contains(cy['J3']) and win[0].contains(cy['SW1']), 'window %.1fx%.1f mm'%(win[0].bounds[2]-win[0].bounds[0],win[0].bounds[3]-win[0].bounds[1]))
chk('reset hole over SW2 actuator', len(rst)==1 and rst[0].contains(cy['SW2'].centroid), 'dia %.2f mm'%(2*math.sqrt(rst[0].area/math.pi)))
ew=min(h.distance(bo.exterior) for h in win+rst); hw=min(h.distance(Point(x,y)) for h in win+rst for r,x,y in pcb['holes'] if r in BOT)
chk('openings >= 1.5 mm from edge and >= 2.5 mm from standoff centres', ew>=1.5 and hw>=2.5, 'edge %.2f, standoff %.2f'%(ew,hw))
# back-side standoffs (OD 3.4) vs back courtyards
bs={r:min(Point(x,y).distance(c) for c in cy.values()) for r,x,y in pcb['holes'] if r in BOT}
chk('back standoff (OD 3.4) clears all back-side parts', all(v>=1.7 for v in bs.values()), ', '.join('%s %.2f'%(r,v-1.7) for r,v in sorted(bs.items())))
print('\n%d/%d checks pass'%(sum(1 for r in res if r[1]),len(res)))
