import pcbnew, sys
b=pcbnew.LoadBoard(sys.argv[1]); MM=pcbnew.FromMM
want={'VBUS':0.4,'+5V':0.4,'VBAT':0.3}
others=[o for o in b.GetTracks()]
pads=[p for f in b.GetFootprints() for p in f.Pads()]
def ok(t):
    L=t.GetLayer(); sh=t.GetEffectiveShape(L); n=t.GetNetCode()
    for o in others:
        if o.GetNetCode()==n or not o.IsOnLayer(L): continue
        if o.GetEffectiveShape(L).Collide(sh,MM(0.2)): return False
    for p in pads:
        if p.HasHole() and p.GetNetCode()!=n and p.GetEffectiveHoleShape().Collide(sh,MM(0.25)): return False
        if p.GetNetCode()==n or not p.IsOnLayer(L): continue
        if p.GetEffectiveShape(L).Collide(sh,MM(0.2)): return False
    return True
stat={}
for t in list(b.GetTracks()):
    if t.GetClass()!='PCB_TRACK' or t.GetNetname() not in want: continue
    w0=t.GetWidth(); done=False
    for w in (want[t.GetNetname()],0.3,0.25):
        if MM(w)<=w0: break
        t.SetWidth(MM(w))
        if ok(t): done=True; break
        t.SetWidth(w0)
    k=(t.GetNetname(),round(t.GetWidth()/1e6,2)); stat[k]=stat.get(k,0)+round(t.GetLength()/1e6,1)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2])
for k in sorted(stat): print(k, '%.1f mm'%stat[k])
