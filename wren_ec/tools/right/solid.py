import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
for rp in sys.argv[3].split(','):
    r,n=rp.split('.'); p=[q for q in b.FindFootprintByReference(r).Pads() if q.GetNumber()==n][0]
    assert p.GetNetname()=='GND'; p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL); print('solid',rp)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2])
