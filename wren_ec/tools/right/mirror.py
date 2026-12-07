import pcbnew, sys, math
src,dst=sys.argv[1],sys.argv[2]
b=pcbnew.LoadBoard(src); MM=pcbnew.FromMM; V=lambda x,y: pcbnew.VECTOR2I(MM(x),MM(y))
bb=b.GetBoardEdgesBoundingBox(); A=(bb.GetX()+bb.GetRight())/1e6   # x' = A - x keeps the same bounding box
C=pcbnew.VECTOR2I(int(A*1e6/2),0); LR=pcbnew.FLIP_DIRECTION_LEFT_RIGHT
mx=lambda x: A-x
ZS=[z for z in b.Zones() if not z.GetIsRuleArea()]; print('board zones to replace',len(ZS))
DS=list(b.GetDrawings()); FS=list(b.GetFootprints()); TS=list(b.GetTracks())
# copper: keep only the locked matrix copper (rows/cols + sense-pad vias), mirrored
for t in TS:
    if t.IsLocked() and t.GetNetname().startswith(('ROW','COL')): t.Mirror(C,LR)
    else: b.Remove(t)
for z in ZS: b.Remove(z)
for d in DS:
    if d.GetClass()=='PCB_TEXT':
        p=d.GetPosition(); d.SetPosition(pcbnew.VECTOR2I(int(A*1e6)-p.x,p.y))
        if 'left' in d.GetText(): d.SetText(d.GetText().replace('left','right'))
    else: d.Mirror(C,LR)
F={f.GetReference():f for f in FS}
U1x=F['U1'].GetPosition().x/1e6
CLUSTER=['U1','Y1','C1','C4','C5','C6','C7','C8','C13','R26','R27','R28','R3','R6','R7','R22']
dx=mx(U1x)-U1x
def pads(f): return {p.GetNumber()+'/'+str(i):(p.GetPosition().x/1e6,p.GetPosition().y/1e6) for i,p in enumerate(f.Pads())}
def cbox(f):
    c=f.GetCourtyard(pcbnew.B_Cu if f.IsFlipped() else pcbnew.F_Cu); r=c.BBox() if c.OutlineCount() else f.GetBoundingBox(False)
    return (r.GetX()/1e6,r.GetY()/1e6,r.GetRight()/1e6,r.GetBottom()/1e6)
def iou(a,c):
    ix=max(0,min(a[2],c[2])-max(a[0],c[0])); iy=max(0,min(a[3],c[3])-max(a[1],c[1])); i=ix*iy
    return i/((a[2]-a[0])*(a[3]-a[1])+(c[2]-c[0])*(c[3]-c[1])-i)
log=[]
for r,f in F.items():
    p=f.GetPosition(); x,y=p.x/1e6,p.y/1e6; th=f.GetOrientationDegrees()
    if r.startswith('K'):
        f.SetPosition(V(mx(x),y)); f.SetOrientationDegrees(180-th); continue
    if r.startswith('H'):
        f.SetPosition(V(mx(x),y)); continue
    if r in CLUSTER:
        f.SetPosition(V(x+dx,y)); log.append((r,'moved',th)); continue
    # everything else: mirror the position, then pick the rotation whose courtyard box and pads best match the mirror image
    want_box=cbox(f); want_box=(mx(want_box[2]),want_box[1],mx(want_box[0]),want_box[3])
    want_pads={k:(mx(a),c) for k,(a,c) in pads(f).items()}
    f.SetPosition(V(mx(x),y)); best=None
    for cand in (180-th, th, th+180, -th):
        f.SetOrientationDegrees(cand); pp=pads(f)
        err=sum(math.dist(pp[k],want_pads[k]) for k in pp)/len(pp)
        s=iou(cbox(f),want_box)-0.01*err
        if best is None or s>best[0]+1e-9: best=(s,cand,round(iou(cbox(f),want_box),3),round(err,3))
    f.SetOrientationDegrees(best[1]); log.append((r,'mirrored rot %g'%(best[1]%360),'box IoU',best[2],'mean pad offset',best[3]))
# GND zone on all four layers from the mirrored outline (EC60 settings, as on the left)
poly=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(poly,False)
z=pcbnew.ZONE(b); ls=pcbnew.LSET(); [ls.AddLayer(l) for l in (pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu)]
z.SetLayerSet(ls); z.SetNet(b.FindNet('GND')); z.Outline().AddOutline(poly.Outline(0))
z.SetLocalClearance(MM(0.254)); z.SetMinThickness(MM(0.254)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
z.SetThermalReliefGap(MM(0.254)); z.SetThermalReliefSpokeWidth(MM(0.508)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
b.Add(z); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(dst)
print('A=%.3f dx=%.3f'%(A,dx)); [print(*l) for l in log]
