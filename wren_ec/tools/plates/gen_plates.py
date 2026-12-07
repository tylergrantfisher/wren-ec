import pcbnew, json, sys, os, math
SRC, ART, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
SIDE = sys.argv[4] if len(sys.argv)>4 else 'left'   # 'right': art and label mirrored in position (not in shape)
NAME = 'wren_ec' if SIDE=='left' else 'wren_ec_right'
LIB=next(p for p in (os.path.join(os.path.dirname(SRC),d,'cipulot_parts.pretty') for d in ('lib','../lib')) if os.path.isdir(p))
MM=pcbnew.FromMM; V=lambda x,y: pcbnew.VECTOR2I(MM(x),MM(y))
src=pcbnew.LoadBoard(SRC)
_bb=src.GetBoardEdgesBoundingBox(); A=(_bb.GetX()+_bb.GetRight())/1e6
mx=(lambda x: x) if SIDE=='left' else (lambda x: A-x)
keys=[f for f in src.GetFootprints() if f.GetReference().startswith('K')]
holes=[f for f in src.GetFootprints() if f.GetReference().startswith('H')]
def new_board(th):
    b=pcbnew.BOARD(); b.SetCopperLayerCount(2); b.GetDesignSettings().SetBoardThickness(MM(th)); return b
def copy_outline(b):
    n=0
    for d in src.GetDrawings():
        if d.GetLayerName()!='Edge.Cuts': continue
        s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(d.GetStart()); s.SetEnd(d.GetEnd())
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); b.Add(s); n+=1
    return n
BOTTOM_HOLES={'H1','H2','H3','H4','H5'}   # bottom-plate standoffs; H6.. are PCB-to-plate screws only
def add_holes(b, which, drill):
    for h in holes:
        if which=='bottom' and h.GetReference() not in BOTTOM_HOLES: continue
        f=pcbnew.FootprintLoad(LIB,'HOLE_M2'); [f.Remove(g) for g in list(f.GraphicalItems()) if g.GetLayerName().endswith('Silkscreen')]; f.Reference().SetVisible(False); f.SetReference(h.GetReference()); f.SetPosition(h.GetPosition())
        for pd in f.Pads(): pd.SetDrillSize(pcbnew.VECTOR2I(MM(drill),MM(drill))); pd.SetSize(pcbnew.VECTOR2I(MM(drill),MM(drill)))
        b.Add(f)
def seg_fp(b, ref, pos, deg, pts):
    # closed polygon of Edge.Cuts segments in a footprint, so KiCad rotates it exactly like the key footprint
    f=pcbnew.FOOTPRINT(b); f.SetReference(ref); f.Reference().SetVisible(False); f.Value().SetVisible(False)
    for a,c in zip(pts, pts[1:]+pts[:1]):
        s=pcbnew.PCB_SHAPE(f); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); f.Add(s)
    f.SetPosition(pos); f.SetOrientationDegrees(deg); b.Add(f); return f
# DynaCap cut, from Cipulot's EC TKL plate maker "Dynacap Style" DXF: 14.7 (along the footprint's x) x 14.1 mm, r2.075 corners.
# (Was EC60's OEM cut: 14.6 x 14.0, 1.0 mm chamfers.)
W,H,R=7.35,7.05,2.075
def cut_fp(b, ref, pos, deg):
    f=pcbnew.FOOTPRINT(b); f.SetReference(ref); f.Reference().SetVisible(False); f.Value().SetVisible(False)
    def add(shape,*pts):
        s=pcbnew.PCB_SHAPE(f); s.SetShape(shape)
        if shape==pcbnew.SHAPE_T_SEGMENT: s.SetStart(V(*pts[0])); s.SetEnd(V(*pts[1]))
        else: s.SetArcGeometry(V(*pts[0]),V(*pts[1]),V(*pts[2]))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); f.Add(s)
    a,c=W-R,H-R; k=R*math.sqrt(0.5)
    for sx,sy in ((1,1),(-1,1),(-1,-1),(1,-1)):
        add(pcbnew.SHAPE_T_ARC,(sx*W,sy*c),(sx*(a+k),sy*(c+k)),(sx*a,sy*H))
    add(pcbnew.SHAPE_T_SEGMENT,(a,H),(-a,H)); add(pcbnew.SHAPE_T_SEGMENT,(-W,c),(-W,-c))
    add(pcbnew.SHAPE_T_SEGMENT,(-a,-H),(a,-H)); add(pcbnew.SHAPE_T_SEGMENT,(W,-c),(W,c))
    f.SetPosition(pos); f.SetOrientationDegrees(deg); b.Add(f); return f
# ---- top plate
# DynaCap wants 1.5 mm; 1.6 is the nearest standard FR4 and is what builders use
p=new_board(1.6); print('plate outline segs',copy_outline(p))
for k in keys: cut_fp(p,'PC'+k.GetReference()[1:],k.GetPosition(),k.GetOrientationDegrees())
add_holes(p,'plate',1.6)   # M2 tap drill: every screw threads into the plate (DynaCap / EC convention)
art=json.load(open(ART)); AX,AY=mx(193.75),74.0
for poly in art:
    sps=pcbnew.SHAPE_POLY_SET(); sps.NewOutline()
    for (x,y) in poly['outline'][:-1]: sps.Append(MM(AX+x),MM(AY+y))
    for h in poly['holes']:
        sps.NewHole()
        for (x,y) in h[:-1]: sps.Append(MM(AX+x),MM(AY+y),0,0)
    sps.Fracture()
    s=pcbnew.PCB_SHAPE(p); s.SetShape(pcbnew.SHAPE_T_POLY); s.SetPolyShape(sps); s.SetFilled(True); s.SetWidth(0); s.SetLayer(pcbnew.F_SilkS); p.Add(s)
t=pcbnew.PCB_TEXT(p); t.SetText('Wren EC'); t.SetPosition(V(AX,AY+12.0)); t.SetLayer(pcbnew.F_SilkS); t.SetTextSize(V(1.6,1.6)); t.SetTextThickness(MM(0.25)); p.Add(t)
os.makedirs(os.path.join(OUT,'plate'),exist_ok=True); p.Save(os.path.join(OUT,'plate',NAME+'_plate.kicad_pcb'))
# ---- bottom plate
q=new_board(1.6); copy_outline(q); add_holes(q,'bottom',2.2)
def cy(ref):
    f=src.FindFootprintByReference(ref); c=f.GetCourtyard(pcbnew.B_Cu); return c.BBox() if c.OutlineCount() else f.GetBoundingBox(False)
bb=[cy('J3'),cy('SW1')]
x0=min(x.GetX() for x in bb)/1e6-0.6; x1=max(x.GetRight() for x in bb)/1e6+0.6; y0=min(x.GetY() for x in bb)/1e6-0.6; y1=max(x.GetBottom() for x in bb)/1e6+0.6
r=1.0; win=[]
for (cx,cyy,a0) in ((x1-r,y0+r,-90),(x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180)):
    for k in range(5): a=math.radians(a0+k*22.5); win.append((cx+r*math.cos(a),cyy+r*math.sin(a)))
seg_fp(q,'WIN1',V(0,0),0,win)
sw=src.FindFootprintByReference('SW2').GetPosition()
c=pcbnew.PCB_SHAPE(q); c.SetShape(pcbnew.SHAPE_T_CIRCLE); c.SetCenter(sw); c.SetEnd(pcbnew.VECTOR2I(sw.x+MM(1.5),sw.y)); c.SetLayer(pcbnew.Edge_Cuts); c.SetWidth(MM(0.1)); q.Add(c)
t=pcbnew.PCB_TEXT(q); t.SetText('Wren EC  '+SIDE); t.SetPosition(V(mx(150),95)); t.SetLayer(pcbnew.B_SilkS); t.SetMirrored(True); t.SetTextSize(V(2,2)); t.SetTextThickness(MM(0.3)); q.Add(t)
os.makedirs(os.path.join(OUT,'bottom'),exist_ok=True); q.Save(os.path.join(OUT,'bottom',NAME+'_bottom.kicad_pcb'))
print('window x %.2f-%.2f y %.2f-%.2f; reset hole at %.2f,%.2f'%(x0,x1,y0,y1,sw.x/1e6,sw.y/1e6))
