# Adds the PCB-to-plate screw holes H6..H18 from positions.json:
#   MountingHole symbols in mounting.kicad_sch, and HOLE_M2 footprints on the board (0.3 mm local clearance, zones refilled).
# usage: add_screws.py mounting.kicad_sch board.kicad_pcb left|right positions.json [--sch-only]
import sys, json, re, uuid
SCH, PCB, SIDE, POS = sys.argv[1:5]; SCH_ONLY='--sch-only' in sys.argv
pos={r:tuple(v) for r,v in json.load(open(POS))[SIDE].items()}
order=sorted(pos,key=lambda r:int(r[1:]))
NS=uuid.UUID('6b1f3c2e-8a51-4c4e-9d0b-2f3a7e5c9a11'); uu={r:str(uuid.uuid5(NS,r)) for r in order}
s=open(SCH).read()
i=s.index('(property "Reference" "H5"'); a=s.rfind('\n\t(symbol\n',0,i); e=s.index('\n\t)\n',i)+len('\n\t)')
tmpl=s[a:e]; X0,Y0=152.4,50.8
assert tmpl.count('(symbol')==1 and tmpl.rstrip().endswith(')')
def at(m):
    x,y=float(m.group(1)),float(m.group(2)); return '(at %.4f %.4f'%(x-X0+at.sx, y-Y0+at.sy)
new=''
for k,r in enumerate(order):
    if f'"Reference" "{r}"' in s: sys.exit(f'{r} already in {SCH}')
    b=tmpl.replace('"Reference" "H5"',f'"Reference" "{r}"')
    b=re.sub(r'\(uuid "[^"]+"\)',lambda m:'(uuid "%s")'%uuid.uuid4(),b)
    b=re.sub(r'(\(fields_autoplaced yes\)\n\t\t\(uuid ")[^"]+"',lambda m:m.group(1)+uu[r]+'"',b,count=1)
    at.sx=50.8+25.4*(k%5); at.sy=76.2+25.4*(k//5)
    b=re.sub(r'\(at ([-0-9.]+) ([-0-9.]+)',at,b)
    new+=b
end=s.rstrip().rfind(')'); s=s[:end].rstrip('\n')+new+'\n)\n'; open(SCH,'w').write(s)
print(SIDE,'symbols added',len(order))
if SCH_ONLY: sys.exit()
import pcbnew
b=pcbnew.LoadBoard(PCB); h5=b.FindFootprintByReference('H5'); sheet=h5.GetPath().AsString().split('/')[1]
for r in order:
    x,y=pos[r]; f=h5.Duplicate(False); f.SetReference(r); f.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)))
    f.SetPath(pcbnew.KIID_PATH('/%s/%s'%(sheet,uu[r]))); f.SetLocalClearance(pcbnew.FromMM(0.3))
    for pd in f.Pads(): pd.SetLocalClearance(pcbnew.FromMM(0.3))
    [f.Remove(g) for g in list(f.GraphicalItems()) if g.GetLayerName().endswith('Silkscreen')]
    b.Add(f)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(PCB); print(SIDE,'footprints added',len(order))
