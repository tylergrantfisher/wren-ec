# Free spots for M2 screws between EC housings: hole r=1.1 + 0.25 clearance on every copper layer,
# screw head (r=2.0, on the back) clear of back-side parts, and >= 0.9 mm from every DynaCap housing outline.
import pcbnew, math, itertools, sys, json
from shapely.geometry import Point, Polygon, LineString
from shapely import affinity
b=pcbnew.LoadBoard(sys.argv[1]); MM=1e6
keys={f.GetReference():(f.GetPosition().x/MM,f.GetPosition().y/MM,f.GetOrientationDegrees()) for f in b.GetFootprints() if f.GetReference().startswith('K')}
def housing(x,y,deg):  # 14.7 along footprint x, 14.1 along y
    r=Polygon([(-7.35,-7.05),(7.35,-7.05),(7.35,7.05),(-7.35,7.05)]); return affinity.translate(affinity.rotate(r,-deg,origin=(0,0)),x,y)
H={k:housing(*v) for k,v in keys.items()}
cu=[]
for t in b.GetTracks():
    if t.Type()==pcbnew.PCB_VIA_T: cu.append(('via',t.GetNetname(),Point(t.GetPosition().x/MM,t.GetPosition().y/MM).buffer(t.GetWidth(pcbnew.F_Cu)/MM/2),'all'))
    else: cu.append(('trk',t.GetNetname(),LineString([(t.GetStart().x/MM,t.GetStart().y/MM),(t.GetEnd().x/MM,t.GetEnd().y/MM)]).buffer(t.GetWidth()/MM/2),t.GetLayerName()))
back=[]
for f in b.GetFootprints():
    r=f.GetReference()
    if r[0] in 'KH': continue
    for p in f.Pads():
        sh=p.GetEffectivePolygon(pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu); bb=p.GetBoundingBox()
        cu.append(('pad',r+'.'+p.GetNumber(),Polygon([(bb.GetX()/MM,bb.GetY()/MM),(bb.GetRight()/MM,bb.GetY()/MM),(bb.GetRight()/MM,bb.GetBottom()/MM),(bb.GetX()/MM,bb.GetBottom()/MM)]),'pad'))
    c=f.GetCourtyard(pcbnew.B_Cu)
    if c.OutlineCount():
        bb=c.BBox(); back.append((r,Polygon([(bb.GetX()/MM,bb.GetY()/MM),(bb.GetRight()/MM,bb.GetY()/MM),(bb.GetRight()/MM,bb.GetBottom()/MM),(bb.GetX()/MM,bb.GetBottom()/MM)])))
for f in b.GetFootprints():
    if f.GetReference().startswith('K'):
        for p in f.Pads(): bb=p.GetBoundingBox(); cu.append(('pad',f.GetReference()+'.'+p.GetNumber(),Point(p.GetPosition().x/MM,p.GetPosition().y/MM).buffer(max(bb.GetWidth(),bb.GetHeight())/MM/2),'pad'))
edge=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(edge,False); o=edge.Outline(0); E=Polygon([(o.CPoint(i).x/MM,o.CPoint(i).y/MM) for i in range(o.PointCount())])
oldh=[(f.GetReference(),f.GetPosition().x/MM,f.GetPosition().y/MM) for f in b.GetFootprints() if f.GetReference().startswith('H')]
def assess(x,y):
    P=Point(x,y); hole=P.buffer(float(__import__("os").environ.get("HOLE_R","1.35"))); head=P.buffer(2.0)
    hm=min(h.exterior.distance(P) if not h.contains(P) else -1 for h in H.values())
    blk=sorted({n+'('+l+')' for k,n,g,l in cu if g.intersects(hole)})
    bk=sorted({r for r,g in back if g.intersects(head)})
    return dict(x=round(x,3),y=round(y,3),housing=round(hm,2),edge=round(E.exterior.distance(P),2) if E.contains(P) else -1,copper=blk,backparts=bk,
                near_old=min(math.hypot(x-hx,y-hy) for _,hx,hy in oldh))
out=[]
for a,c in itertools.combinations(sorted(keys),2):
    (x1,y1,_),(x2,y2,_)=keys[a],keys[c]
    if math.hypot(x2-x1,y2-y1)<23: out.append(dict(pair=a+'-'+c,**assess((x1+x2)/2,(y1+y2)/2)))
json.dump(out,open(sys.argv[2],'w'),indent=0)
for d in sorted(out,key=lambda d:(len(d['copper'])+len(d['backparts']),-d['housing'])):
    print('%-8s (%7.2f,%6.2f) housing %5.2f edge %5.2f old %5.1f | cu %s | back %s'%(d['pair'],d['x'],d['y'],d['housing'],d['edge'],d['near_old'],' '.join(d['copper']) or '-',' '.join(d['backparts']) or '-'))
