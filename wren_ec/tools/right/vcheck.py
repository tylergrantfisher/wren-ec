import pcbnew, sys, math
L=pcbnew.LoadBoard(sys.argv[1]); R=pcbnew.LoadBoard(sys.argv[2]); A=274.0
MM=pcbnew.FromMM; CU=(pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu)
def fps(b): return {f.GetReference():f for f in b.GetFootprints()}
FL,FR=fps(L),fps(R)
def pos(f): p=f.GetPosition(); return (p.x/1e6,p.y/1e6)
# 1 holes mirrored
print('holes mirrored:', all(math.dist((A-pos(FL[h])[0],pos(FL[h])[1]),pos(FR[h]))<1e-4 for h in FL if h.startswith('H')))
# 2 outline mirrored
def outl(b):
    ps=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(ps,False); o=ps.Outline(0); return [(o.CPoint(i).x/1e6,o.CPoint(i).y/1e6) for i in range(o.PointCount())]
ol,orr=outl(L),outl(R)
dev=max(min(math.dist((A-x,y),q) for q in orr) for x,y in ol)
print('outline mirrored: %d vs %d points, max deviation %.4f mm'%(len(ol),len(orr),dev))
# 3 foreign copper within 7.2 mm of a key centre (any layer), counting tracks and vias, excluding the key's own row/col/GND
bad=[]
for k,f in FR.items():
    if not k.startswith('K'): continue
    c=f.GetPosition(); own={p.GetNetname() for p in f.Pads()}
    circ=pcbnew.SHAPE_CIRCLE(c,MM(7.2))
    for t in R.GetTracks():
        if t.GetNetname() in own: continue
        for l in CU:
            if t.IsOnLayer(l) and t.GetEffectiveShape(l).Collide(circ,0): bad.append((k,t.GetNetname(),R.GetLayerName(l))); break
print('foreign copper within 7.2 mm of a key centre:', bad or 'none')
# 4 controller pin map: every U1/U2/U3/USB1/J2/J3 pad has the same net as on the left
mm=[(r,p.GetNumber(),p.GetNetname()) for r in ('U1','U2','U3','U5','D1','USB1','J2','J3','SW1','SW2','Y1') for p in FR[r].Pads()]
ml={(r,p.GetNumber()):p.GetNetname() for r in ('U1','U2','U3','U5','D1','USB1','J2','J3','SW1','SW2','Y1') for p in FL[r].Pads()}
diff=[x for x in mm if ml[(x[0],x[1])]!=x[2]]
print('IC/connector pad nets identical to left: %d pads, %d differ'%(len(mm),len(diff)), diff[:5])
U1={p.GetNumber():p.GetNetname() for p in FR['U1'].Pads()}
pm={'ROW0':None,'AMUX_SEL_0':None}
# 5 analog path lengths
for n in ('APLEX_OUT_PIN_0','ADC'):
    for b,s in ((L,'left'),(R,'right')):
        ts=[t for t in b.GetTracks() if t.GetNetname()==n]
        print('%s %s: %.1f mm, %d vias'%(n,s,sum(t.GetLength()/1e6 for t in ts if t.GetClass()!='PCB_VIA'),sum(1 for t in ts if t.GetClass()=='PCB_VIA')))
# 6 totals
for b,s in ((L,'left'),(R,'right')):
    ts=list(b.GetTracks()); print(s,'tracks',sum(1 for t in ts if t.GetClass()!='PCB_VIA'),'vias',sum(1 for t in ts if t.GetClass()=='PCB_VIA'))
# 7 connector openings face the edge: courtyard box of USB1/J2 touches the board edge on the mirrored side
bb=R.GetBoardEdgesBoundingBox()
for r in ('USB1','J2'):
    c=FR[r].GetCourtyard(pcbnew.B_Cu).BBox(); cl=FL[r].GetCourtyard(pcbnew.B_Cu).BBox()
    print(r,'right courtyard x %.2f-%.2f y %.2f-%.2f | mirror of left x %.2f-%.2f y %.2f-%.2f'%(c.GetX()/1e6,c.GetRight()/1e6,c.GetY()/1e6,c.GetBottom()/1e6,A-cl.GetRight()/1e6,A-cl.GetX()/1e6,cl.GetY()/1e6,cl.GetBottom()/1e6))
