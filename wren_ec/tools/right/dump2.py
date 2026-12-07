import pcbnew, json, sys
b=pcbnew.LoadBoard(sys.argv[1]); out={'pads':[],'tracks':[],'vias':[],'holes':[]}
CU=['F.Cu','In1.Cu','In2.Cu','B.Cu']
for f in b.GetFootprints():
    for p in f.Pads():
        ls=[b.GetLayerName(l) for l in p.GetLayerSet().CuStack()]
        for L in ls:
            if L not in CU: continue
            poly=p.GetEffectivePolygon(pcbnew.PADSTACK.ALL_LAYERS if hasattr(pcbnew.PADSTACK,'ALL_LAYERS') else pcbnew.F_Cu) if False else None
            sh=pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(sh, b.GetLayerID(L), 0, MM:=10000, pcbnew.ERROR_INSIDE)
            pts=[]
            o=sh.Outline(0)
            for i in range(o.PointCount()): q=o.CPoint(i); pts.append((q.x/1e6,q.y/1e6))
            out['pads'].append(dict(ref=f.GetReference(),num=p.GetNumber(),net=p.GetNetname(),layer=L,poly=pts))
        if p.GetDrillSize().x>0:
            out['holes'].append(dict(x=p.GetPosition().x/1e6,y=p.GetPosition().y/1e6,r=max(p.GetDrillSize().x,p.GetDrillSize().y)/2e6,net=p.GetNetname()))
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        out['vias'].append(dict(x=t.GetPosition().x/1e6,y=t.GetPosition().y/1e6,d=t.GetWidth(pcbnew.F_Cu)/1e6,net=t.GetNetname()))
    else:
        out['tracks'].append(dict(l=t.GetLayerName(),x0=t.GetStart().x/1e6,y0=t.GetStart().y/1e6,x1=t.GetEnd().x/1e6,y1=t.GetEnd().y/1e6,w=t.GetWidth()/1e6,net=t.GetNetname()))
json.dump(out,open(sys.argv[2],'w')); print(len(out['pads']),len(out['tracks']),len(out['vias']),len(out['holes']))
poly=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(poly, False); ol=poly.Outline(0)
out['outline']=[(ol.CPoint(i).x/1e6,ol.CPoint(i).y/1e6) for i in range(ol.PointCount())]
out['keys']=[(f.GetPosition().x/1e6,f.GetPosition().y/1e6) for f in b.GetFootprints() if f.GetReference().startswith('K')]
json.dump(out,open(sys.argv[2],'w'))
