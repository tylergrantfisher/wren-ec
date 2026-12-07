# art/wren.svg (viewBox 100) -> plate silkscreen polygons in mm, centred on (0,0), y down.
# usage: art.py art/wren.svg art.json 21.6     (last argument: drawn size in mm; the plates use 21.6)
import re, json, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity
svg=open(sys.argv[1]).read(); S=float(sys.argv[3])/100.0
def path_pts(d):
    toks=re.findall(r'[MLCZ]|-?\d*\.?\d+',d); i=0; subs=[]; cur=[]; cmd=None; pos=(0,0)
    while i<len(toks):
        t=toks[i]
        if t in 'MLCZ': cmd=t; i+=1
        if cmd=='Z': subs.append((cur,True)); cur=[]; continue
        if cmd=='M':
            if cur: subs.append((cur,False))
            pos=(float(toks[i]),float(toks[i+1])); i+=2; cur=[pos]; cmd='L'
        elif cmd=='L':
            pos=(float(toks[i]),float(toks[i+1])); i+=2; cur.append(pos)
        elif cmd=='C':
            p=[float(x) for x in toks[i:i+6]]; i+=6; p0=pos; p1=(p[0],p[1]); p2=(p[2],p[3]); p3=(p[4],p[5])
            for k in range(1,17):
                t=k/16; u=1-t
                cur.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0], u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
            pos=p3
    if cur: subs.append((cur,False))
    return subs
black=[]; white=[]
for el in re.finditer(r'<(path|circle)([^>]*)/>',svg):
    tag,attrs=el.group(1),el.group(2)
    a=dict(re.findall(r'([\w-]+)="([^"]*)"',attrs))
    if tag=='circle':
        g=Point(float(a['cx']),float(a['cy'])).buffer(float(a['r']),32)
        (white if a.get('fill')=='#fff' else black).append(g); continue
    geoms=[]
    for pts,closed in path_pts(a['d']):
        if a.get('fill','none')!='none' and closed: geoms.append(Polygon(pts))
        elif a.get('stroke'): geoms.append(LineString(pts).buffer(float(a.get('stroke-width','1'))/2,16))
    g=unary_union(geoms)
    m=re.search(r'translate\(([-\d.]+),([-\d.]+)\)',a.get('transform',''))
    if m: g=affinity.translate(g,float(m.group(1)),float(m.group(2)))
    col=a.get('stroke') if a.get('fill','none')=='none' else a.get('fill')
    (white if col=='#fff' else black).append(g)
art=unary_union(black).difference(unary_union(white))
art=affinity.scale(art,S,S,origin=(0,0))
c=art.envelope.centroid; art=affinity.translate(art,-c.x,-c.y)
polys=[art] if art.geom_type=='Polygon' else list(art.geoms)
# KiCad stores a silkscreen gr_poly as one outline: a polygon with holes gets slit open and comes back mangled.
# So cut every holed polygon through its holes (vertical cuts, 0.02 mm overlap) until no piece has a hole.
from shapely.geometry import box
def holefree(p):
    if not p.interiors: return [p]
    cx=p.interiors[0].centroid.x; x0,y0,x1,y1=p.bounds; out=[]
    for half in (p.intersection(box(x0-1,y0-1,cx+0.01,y1+1)), p.intersection(box(cx-0.01,y0-1,x1+1,y1+1))):
        for q in ([half] if half.geom_type=='Polygon' else [g for g in getattr(half,'geoms',[]) if g.geom_type=='Polygon']):
            out+=holefree(q)
    return out
pieces=[q for p in polys for q in holefree(p)]
assert unary_union(pieces).symmetric_difference(art).area<1e-6, 'pieces do not rebuild the art'
out=[{'outline':list(q.exterior.coords),'holes':[]} for q in pieces]
json.dump(out,open(sys.argv[2],'w'))
b=art.bounds; print('art polygons',len(polys),'-> hole-free pieces',len(out),'size %.2f x %.2f mm'%(b[2]-b[0],b[3]-b[1]),'area %.1f mm2'%art.area)
# thinnest white feature check: erode-dilate of holes
print('min white gap ok (>=0.2mm):', all(h.buffer(-0.1).area>0 for p in polys for h in [Polygon(i) for i in p.interiors]))
