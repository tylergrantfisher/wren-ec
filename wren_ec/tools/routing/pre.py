import pcbnew, sys
b=pcbnew.LoadBoard(sys.argv[1]); MM=pcbnew.FromMM
u=b.FindFootprintByReference('U1'); o=u.GetPosition(); ox,oy=o.x/1e6,o.y/1e6
g=b.FindNet('GND')
def P(x,y): return pcbnew.VECTOR2I(MM(ox+x),MM(oy+y))
stubs=[]
for p in u.Pads():
    if p.GetNumber() in ('8','23','35','47'):
        q=p.GetPosition(); a=((q.x-o.x)/1e6,(q.y-o.y)/1e6)
        c=(max(-2.25,min(2.25,a[0])),max(-2.25,min(2.25,a[1])))
        stubs.append((a,c))
for (a,c) in stubs:
    t=pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(MM(0.25)); t.SetLayer(pcbnew.B_Cu); t.SetNet(g); t.SetLocked(True); b.Add(t)
print('stubs',[(tuple(round(v,2) for v in a),tuple(round(v,2) for v in c)) for a,c in stubs])
for x in (-1.8,0,1.8):
    for y in (-1.8,0,1.8):
        v=pcbnew.PCB_VIA(b); v.SetPosition(P(x,y)); v.SetWidth(MM(0.8)); v.SetDrill(MM(0.4)); v.SetNet(g); v.SetLocked(True); b.Add(v)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(sys.argv[2]); print(pcbnew.ExportSpecctraDSN(b,sys.argv[3]))
