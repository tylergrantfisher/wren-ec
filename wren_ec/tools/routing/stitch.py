import pcbnew, sys
b=pcbnew.LoadBoard(sys.argv[1]); MM=pcbnew.FromMM; gn=b.FindNet('GND'); g=gn.GetNetCode()
z=[z for z in b.Zones() if not z.GetIsRuleArea()][0]
CU=(pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu)
def via_ok(pos):
    v=pcbnew.PCB_VIA(b); v.SetPosition(pos); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(gn); vs=v.GetEffectiveShape(pcbnew.F_Cu)
    for o in b.GetTracks():
        if o.GetNetCode()==g: continue
        for L in CU:
            if o.IsOnLayer(L) and o.GetEffectiveShape(L).Collide(vs,MM(0.22)): return None
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.HasHole() and p.GetEffectiveHoleShape().Collide(vs,MM(0.3)): return None
            if p.GetNetCode()==g: continue
            for L in CU:
                if p.IsOnLayer(L) and p.GetEffectiveShape(L).Collide(vs,MM(0.22)): return None
        for zz in f.Zones():   # key keepout rule areas
            pass
    return v
added=0
for rnd in range(3):
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    vias=[t.GetPosition() for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and t.GetNetCode()==g]
    th=[p.GetPosition() for f in b.GetFootprints() for p in f.Pads() if p.GetNetCode()==g and p.HasHole()]
    fp=z.GetFilledPolysList(pcbnew.B_Cu); todo=[]
    for i in range(fp.OutlineCount()):
        o=pcbnew.SHAPE_POLY_SET(); o.AddOutline(fp.Outline(i))
        for h in range(fp.HoleCount(i)): o.AddHole(fp.Hole(i,h))
        if not any(o.Contains(v) for v in vias+th): todo.append(o)
    if not todo: break
    for o in todo:
        d=o.CloneDropTriangulation() if hasattr(o,'CloneDropTriangulation') else pcbnew.SHAPE_POLY_SET(o)
        d.Deflate(MM(0.32), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS if hasattr(pcbnew,'CORNER_STRATEGY_ROUND_ALL_CORNERS') else 0, MM(0.01))
        bb=o.BBox(); c=bb.Centre(); best=None
        pts=[]
        step=MM(0.2)
        for x in range(bb.GetX(),bb.GetRight(),step):
            for y in range(bb.GetY(),bb.GetBottom(),step):
                pp=pcbnew.VECTOR2I(x,y)
                if d.Contains(pp): pts.append(((x-c.x)**2+(y-c.y)**2,pp))
        for _,pp in sorted(pts,key=lambda t:t[0]):
            v=via_ok(pp)
            if v: b.Add(v); added+=1; best=pp; break
        print('island bbox %.1f,%.1f area %.1f -> %s'%(bb.GetX()/1e6,bb.GetY()/1e6,o.Area()/1e12,(round(best.x/1e6,2),round(best.y/1e6,2)) if best else 'no spot'))
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2]); print('added',added)
