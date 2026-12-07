import pcbnew, sys, math
L=pcbnew.LoadBoard(sys.argv[1]); R=pcbnew.LoadBoard(sys.argv[2]); A=274.0
def kp(b):
    out={}
    for f in b.GetFootprints():
        if not f.GetReference().startswith('K'): continue
        c=f.GetPosition()
        polys={}
        for p in f.Pads():
            ps=p.GetEffectivePolygon(pcbnew.F_Cu, pcbnew.ERROR_INSIDE)
            pts=[]
            for i in range(ps.OutlineCount()):
                o=ps.Outline(i); pts+= [(o.CPoint(k).x/1e6,o.CPoint(k).y/1e6) for k in range(o.PointCount())]
            polys.setdefault(p.GetNumber(),[]).append((ps.Area()/1e12,pts))
        out[f.GetReference()]=((c.x/1e6,c.y/1e6),f.GetOrientationDegrees(),polys,{p.GetNumber():(p.GetPosition().x/1e6,p.GetPosition().y/1e6,p.GetNetname()) for p in f.Pads() if p.GetNumber() in '12'})
    return out
l=kp(L); r=kp(R)
bad=[]; worst=0
for k in l:
    (x,y),th,pl,_=l[k]; (x2,y2),th2,pr,_=r[k]
    if math.dist((A-x,y),(x2,y2))>1e-4: bad.append(k+' centre')
    for n in pl:
        for (a1,p1),(a2,p2) in zip(pl[n],pr[n]):
            # every vertex of the mirrored left pad must lie on a vertex of the right pad (same pad number)
            s2=[(round(u,3),round(v,3)) for u,v in p2]
            d=max(min(math.dist((A-u,v),q) for q in s2) for u,v in p1); worst=max(worst,d)
            if abs(a1-a2)>1e-3 or d>0.002: bad.append('%s pad %s area %.3f/%.3f maxdev %.4f'%(k,n,a1,a2,d))
print('keys %d: centres mirrored, pad shapes = mirror image (max vertex deviation %.4f mm): %s'%(len(l),worst,bad or 'all match'))
# sense-pad vias: exactly one own-net via on each row/col pad
vias=[(t.GetPosition().x/1e6,t.GetPosition().y/1e6,t.GetNetname()) for t in R.GetTracks() if t.GetClass()=='PCB_VIA']
ok=0; det=[]
for k,(_,_,_,pp) in r.items():
    for n,(px,py,net) in pp.items():
        hits=[v for v in vias if math.dist(v[:2],(px,py))<0.01]
        if len(hits)==1 and hits[0][2]==net: ok+=1
        else: det.append((k,n,net,hits))
print('sense pads with exactly one own-net via: %d/34 %s'%(ok,det))
