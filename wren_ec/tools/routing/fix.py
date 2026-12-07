import pcbnew, sys, math
b=pcbnew.LoadBoard(sys.argv[1]); MM=pcbnew.FromMM; V=lambda x,y: pcbnew.VECTOR2I(MM(x),MM(y))
g=b.FindNet('GND'); vb=b.FindNet('VBUS')
usb=b.FindFootprintByReference('USB1')
pads={p.GetNumber():p for p in usb.Pads()}
def pos(p): q=p.GetPosition(); return (q.x/1e6,q.y/1e6)
shells=[p for p in usb.Pads() if p.GetNumber()=='13']
def trk(a,c,layer,net,w):
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(MM(w)); t.SetLayer(layer); t.SetNet(net); b.Add(t); return t
# 1) USB GND pads 1/12 -> nearest shell pad, straight horizontal on B.Cu
for n in ('1','12'):
    a=pos(pads[n]); s=min(shells,key=lambda p:abs(pos(p)[0]-a[0])+abs(pos(p)[1]-a[1])*3)
    sx=pos(s)[0]; trk(a,(sx,a[1]),pcbnew.B_Cu,g,0.3); print('USB pad',n,'->shell at x',round(sx,2))
# 2) VBUS neck-down: delete narrow VBUS segments and the segments touching them, redraw
narrow=[t for t in b.GetTracks() if t.GetClass()=='PCB_TRACK' and t.GetNetname()=='VBUS' and t.GetWidth()<MM(0.2)]
print('narrow VBUS',len(narrow),[ (round(t.GetStart().x/1e6,2),round(t.GetStart().y/1e6,2),round(t.GetEnd().x/1e6,2),round(t.GetEnd().y/1e6,2)) for t in narrow])
for t in narrow: t.SetWidth(MM(0.2))
# 3) starved thermal pads: add a GND via beside each, connected by a short B.Cu track, at the first spot with clearance
def free_spot(pad):
    c=pad.GetPosition(); cands=[]
    for r in (0.95,1.15,1.35):
        for k in range(16):
            a=2*math.pi*k/16; cands.append((c.x+MM(r*math.cos(a)),c.y+MM(r*math.sin(a))))
    for x,y in cands:
        v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(int(x),int(y))); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(g)
        t=pcbnew.PCB_TRACK(b); t.SetStart(c); t.SetEnd(v.GetPosition()); t.SetWidth(MM(0.25)); t.SetLayer(pcbnew.B_Cu); t.SetNet(g)
        ok=True
        vs=v.GetEffectiveShape(pcbnew.F_Cu); ts=t.GetEffectiveShape(pcbnew.B_Cu)
        for o in b.GetTracks():
            if o.GetNetCode()==g.GetNetCode(): continue
            for L in (pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu):
                if o.IsOnLayer(L) and o.GetEffectiveShape(L).Collide(vs,MM(0.21)): ok=False;break
            if ok and o.IsOnLayer(pcbnew.B_Cu) and o.GetEffectiveShape(pcbnew.B_Cu).Collide(ts,MM(0.21)): ok=False
            if not ok: break
        if not ok: continue
        for f in b.GetFootprints():
            for p in f.Pads():
                if p.GetNetCode()==g.GetNetCode(): continue
                for L in (pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu):
                    if p.IsOnLayer(L) and p.GetEffectiveShape(L).Collide(vs,MM(0.21)): ok=False;break
                if ok and p.IsOnLayer(pcbnew.B_Cu) and p.GetEffectiveShape(pcbnew.B_Cu).Collide(ts,MM(0.21)): ok=False
                if ok and p.HasHole() and p.GetEffectiveHoleShape().Collide(vs,MM(0.3)): ok=False
                if not ok: break
            if not ok: break
        if ok:
            b.Add(v); b.Add(t); return (round(x/1e6,2),round(y/1e6,2))
    return None
for ref,num in [r.split('.') for r in sys.argv[3].split(',')]:
    p=[q for q in b.FindFootprintByReference(ref).Pads() if q.GetNumber()==num][0]
    print('stitch',ref,num,free_spot(p))
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2])
