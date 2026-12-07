import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); MM=pcbnew.FromMM
keep=pcbnew.VECTOR2I(MM(81.725),MM(98.475)); gone=pcbnew.VECTOR2I(MM(81.55),MM(98.9))
near=lambda p,q: abs(p.x-q.x)<2000 and abs(p.y-q.y)<2000
TS=list(b.GetTracks()); n=0
for t in TS:
    if t.GetNetname()!='COL6': continue
    if t.GetClass()=='PCB_VIA':
        if near(t.GetPosition(),gone): b.Remove(t); n+=1
        continue
    for get,set_ in ((t.GetStart,t.SetStart),(t.GetEnd,t.SetEnd)):
        if near(get(),gone): print('moved',t.GetLayerName(),'end'); set_(keep); n+=1
print('edits',n); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2])
