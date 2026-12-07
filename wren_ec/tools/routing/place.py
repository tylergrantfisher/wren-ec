import pcbnew, sys
b=pcbnew.LoadBoard(sys.argv[1]); mm=pcbnew.FromMM
F={f.GetReference():f for f in b.GetFootprints()}
# (x, y, rot) in top-view coordinates; all parts on the back (B.Cu), as on cipulot's EC60
P={
 'USB1':(194.5,42.5,0),'R1':(201.2,46.0,90),'R2':(201.2,48.6,90),
 'F1':(188.8,54.0,0),'D1':(194.5,54.3,0),'U5':(200.5,54.3,0),'C2':(199.0,57.6,0),'C3':(201.9,57.6,0),
 'Y1':(196.4,72.3,0),'U1':(194.5,66.5,90),
 'J3':(184.6,62.0,0),'SW1':(185.0,71.5,0),
 'C4':(189.6,61.6,0),'C5':(199.4,60.3,0),'C6':(193.25,71.9,270),'C7':(199.4,71.4,0),
 'C8':(199.4,61.6,0),'C13':(199.4,72.7,0),'C1':(189.3,64.75,180),'R26':(191.3,73.6,0),'R27':(200.8,68.6,0),'R28':(189.3,66.0,0),
 'R6':(190.6,59.8,270),'R7':(191.8,59.8,90),'R22':(193.0,59.8,90),'R3':(187.3,65.4,0),'R29':(188.4,74.2,0),
 'J2':(198.2,80.5,0),'SW2':(186.2,80.5,90),
 'U2':(186.2,91.0,0),'U3':(194.0,89.5,0),'C9':(189.6,93.5,90),
 'JP1':(199.4,89.5,90),'R16':(201.6,89.5,90),'R17':(203.3,89.5,90),
 'C10':(192.0,94.2,0),'C11':(194.6,94.2,0),'C12':(197.2,94.2,0),
}
for r,(x,y) in zip(['R8','R9','R10','R11','R12','R13','R14','R15'],[(185.0,96.4),(187.6,96.4),(190.2,96.4),(192.8,96.4),(195.4,96.4),(198.0,96.4),(192.8,98.6),(195.4,98.6)]): P[r]=(x,y,0)
for r,(x,y,a) in P.items():
    f=F[r]; f.SetPosition(pcbnew.VECTOR2I(mm(x),mm(y)))
    if not f.IsFlipped(): f.Flip(f.GetPosition(),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    f.SetOrientationDegrees(a)
F['J1'].SetExcludedFromBOM(True) if False else None
missing=[r for r in F if r[0] not in 'KH' and r not in P]
b.Save(sys.argv[1]); print('placed',len(P),'missing',missing)
