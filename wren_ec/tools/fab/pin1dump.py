# Dumps outline + pads of assembled parts (pin 1 flagged) for pin1map.py. Runs in KiCad's Python.
# usage: pin1dump.py board.kicad_pcb out.json
import pcbnew, sys, json
b=pcbnew.LoadBoard(sys.argv[1]); ps=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(ps, False)
o=ps.Outline(0); out={'outline':[(o.CPoint(k).x/1e6,o.CPoint(k).y/1e6) for k in range(o.PointCount())],'parts':[]}
for f in b.GetFootprints():
    r=f.GetReference()
    if r.startswith(('K','H')) or f.IsDNP(): continue
    pads=[]
    for p in f.Pads():
        bb=p.GetBoundingBox(); pads.append((p.GetNumber(),bb.GetX()/1e6,bb.GetY()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6))
    out['parts'].append({'ref':r,'x':f.GetPosition().x/1e6,'y':f.GetPosition().y/1e6,'rot':f.GetOrientationDegrees(),'pads':pads})
json.dump(out,open(sys.argv[2],'w'))
