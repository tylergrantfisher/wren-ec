import pcbnew, json, sys
def outline(path):
    b=pcbnew.LoadBoard(path); ps=pcbnew.SHAPE_POLY_SET(); ok=b.GetBoardPolygonOutlines(ps, False)
    out=[]
    for i in range(ps.OutlineCount()):
        o=ps.Outline(i); out.append({'outer':[(o.CPoint(k).x/1e6,o.CPoint(k).y/1e6) for k in range(o.PointCount())],
            'holes':[[(ps.Hole(i,h).CPoint(k).x/1e6,ps.Hole(i,h).CPoint(k).y/1e6) for k in range(ps.Hole(i,h).PointCount())] for h in range(ps.HoleCount(i))]})
    npth=[(f.GetReference(),p.GetPosition().x/1e6,p.GetPosition().y/1e6,p.GetDrillSize().x/1e6) for f in b.GetFootprints() for p in f.Pads() if p.GetDrillSize().x>0]
    silk=[]
    for d in b.GetDrawings():
        if isinstance(d,pcbnew.PCB_SHAPE) and d.GetLayerName()=='F.Silkscreen' and d.GetShape()==pcbnew.SHAPE_T_POLY:
            s=d.GetPolyShape(); silk.append([(s.Outline(0).CPoint(k).x/1e6,s.Outline(0).CPoint(k).y/1e6) for k in range(s.Outline(0).PointCount())])
    return {'ok':ok,'polys':out,'npth':npth,'silk':silk}
src=pcbnew.LoadBoard(sys.argv[1])
pcb={'keys':[(f.GetReference(),f.GetPosition().x/1e6,f.GetPosition().y/1e6,f.GetOrientationDegrees()) for f in src.GetFootprints() if f.GetReference().startswith('K')],
     'holes':[(f.GetReference(),f.GetPosition().x/1e6,f.GetPosition().y/1e6) for f in src.GetFootprints() if f.GetReference().startswith('H')],
     'back':[]}
for f in src.GetFootprints():
    if f.GetReference()[0] in 'KH': continue
    c=f.GetCourtyard(pcbnew.B_Cu); bb=c.BBox() if c.OutlineCount() else f.GetBoundingBox(False)
    pcb['back'].append((f.GetReference(),bb.GetX()/1e6,bb.GetY()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6))
json.dump({'pcb':pcb,'plate':outline(sys.argv[2]),'bottom':outline(sys.argv[3])},open(sys.argv[4],'w'))
print('dumped')
