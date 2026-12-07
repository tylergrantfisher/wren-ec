import pcbnew, sys, math
src, dst = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(src)
MM = pcbnew.FromMM
def P(x,y): return pcbnew.VECTOR2I(MM(x),MM(y))
nets = {n.GetNetname(): n for n in b.GetNetsByName().values()} if False else None
def net(name):
    n = b.FindNet(name)
    assert n is not None, name
    return n
fp = {f.GetReference(): f for f in b.GetFootprints()}
def padpos(ref, num):
    for p in fp[ref].Pads():
        if p.GetNumber()==num and p.GetLayerName()=='F.Cu':
            q=p.GetPosition(); return (q.x/1e6, q.y/1e6), p.GetNetname()
    raise KeyError(ref)
def via(x,y,n):
    v=pcbnew.PCB_VIA(b); v.SetPosition(P(x,y)); v.SetWidth(MM(0.8)); v.SetDrill(MM(0.4))
    v.SetNet(n); v.SetLocked(True); b.Add(v)
def trk(pts, layer, n, w=0.5):
    for (a,c) in zip(pts, pts[1:]):
        t=pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(MM(w))
        t.SetLayer(layer); t.SetNet(n); t.SetLocked(True); b.Add(t)
keys = ['K%d'%i for i in range(1,18)]
col = {}; row = {}
for k in keys:
    (cx,cy),cn = padpos(k,'1'); (rx,ry),rn = padpos(k,'2')
    col[k]=((cx,cy),cn); row[k]=((rx,ry),rn)
    via(cx,cy,net(cn)); via(rx,ry,net(rn))
# rows on In1: chain neighbours, with waypoints to clear holes
rows = [['K1','K2','K3','K4'], ['K5','K6','K7','K8','K9','K10'], ['K11','K12','K13','K14','K15']]
way = {('K1','K2'): [(130.0, 51.75)]}
for r in rows:
    for a,c in zip(r, r[1:]):
        pa=row[a][0]; pc=row[c][0]
        trk([pa]+way.get((a,c),[])+[pc], pcbnew.In1_Cu, net(row[a][1]))
# columns on In2: stub left 3 mm from the COL via, then a vertical lane
cols = [['K6','K11'], ['K1','K7','K12'], ['K2','K8','K13'], ['K3','K9','K14'], ['K4','K10','K15']]
for c in cols:
    lane = col[c[0]][0][0]-3.0
    n = net(col[c[0]][1])
    for k in c:
        (x,y),_ = col[k]; trk([(x,y),(lane,y)], pcbnew.In2_Cu, n)
    ys=[col[k][0][1] for k in c]
    trk([(lane,min(ys)),(lane,max(ys))], pcbnew.In2_Cu, n)

# exit stubs: carry each chain out of its own key's sense area (EC60 keeps foreign copper out of key areas)
I1,I2=pcbnew.In1_Cu,pcbnew.In2_Cu
def rv(k): return row[k][0]
def cv(k): return col[k][0]
trk([rv('K4'),(183.0,51.75)],I1,net(row['K4'][1]))
trk([rv('K10'),(179.5,66.0),(183.0,66.0)],I1,net(row['K10'][1]))
trk([rv('K15'),(183.0,rv('K15')[1])],I1,net(row['K15'][1]))
trk([rv('K16'),(rv('K16')[0],102.3)],I1,net(row['K16'][1]))
trk([cv('K16'),(192.5,cv('K16')[1])],I2,net(col['K16'][1]))
trk([rv('K17'),(rv('K17')[0],104.0)],I1,net(row['K17'][1]))
trk([cv('K17'),(171.2,cv('K17')[1])],I2,net(col['K17'][1]))
for c,ey in (('K12',98.5),('K13',93.5),('K14',98.5),('K15',98.5)):
    x,y=cv(c); trk([(x-3.0,y),(x-3.0,ey)],I2,net(col[c][1]))
trk([cv('K11'),(107.2,cv('K11')[1])],I2,net(col['K11'][1]))
trk([cv('K5'),(88.0,cv('K5')[1])],I2,net(col['K5'][1]))
# one GND zone on all four copper layers over the board outline (EC60 settings)
poly = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(poly, False)
z = pcbnew.ZONE(b)
ls = pcbnew.LSET(); [ls.AddLayer(l) for l in (pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu)]
z.SetLayerSet(ls); z.SetNet(net('GND'))
z.Outline().AddOutline(poly.Outline(0))
z.SetLocalClearance(MM(0.254)); z.SetMinThickness(MM(0.254))
z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
z.SetThermalReliefGap(MM(0.254)); z.SetThermalReliefSpokeWidth(MM(0.508))
z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
b.Add(z)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(dst)
print('ok', len(keys)*2, 'vias')
