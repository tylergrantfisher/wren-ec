import pcbnew, json, sys
b=pcbnew.LoadBoard(sys.argv[1]); MM=pcbnew.FromMM; V=lambda x,y: pcbnew.VECTOR2I(MM(x),MM(y))
rip=sys.argv[4].split(',') if len(sys.argv)>4 and sys.argv[4] else []
if rip:
    gone=[t for t in b.GetTracks() if t.GetNetname() in rip and not t.IsLocked()]
    for t in gone: b.Remove(t)
    print('ripped',len(gone))
for r in json.load(open(sys.argv[2])):
    n=b.FindNet(r['net'])
    for tr in r['tracks']:
        for a,c in zip(tr['pts'],tr['pts'][1:]):
            t=pcbnew.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(MM(0.2)); t.SetLayer(b.GetLayerID(tr['l'])); t.SetNet(n); b.Add(t)
    for (x,y) in r['vias']:
        v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(n); b.Add(v)
    print('applied',r['net'],len(r['tracks']),'runs',len(r['vias']),'vias')
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[3])
