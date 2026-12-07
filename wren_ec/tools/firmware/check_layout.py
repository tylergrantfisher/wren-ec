"""Check keyboard.json against the PCBs: every key's matrix position and its position in the drawing.
Usage (KiCad's python): check_layout.py keyboard.json wren_ec.kicad_pcb right/wren_ec_right.kicad_pcb"""
import json, sys, math, pcbnew
kb=json.load(open(sys.argv[1])); lay=kb['layouts']['LAYOUT_split_3x5_2_wren']['layout']
fails=0
def check(what,ok,detail=''):
    global fails; fails+=not ok; print(('PASS' if ok else 'FAIL'),'-',what,'-',detail)
def keys(path):
    b=pcbnew.LoadBoard(path); out={}
    for f in b.GetFootprints():
        if not f.GetReference().startswith('K'): continue
        n={p.GetNumber():p.GetNetname() for p in f.Pads()}
        out[f.GetReference()]=(f.GetPosition().x/1e6,f.GetPosition().y/1e6,f.GetOrientationDegrees(),int(n['2'][3:]),int(n['1'][3:]))
    return out
L=keys(sys.argv[2]); R=keys(sys.argv[3])
mat=[tuple(k['matrix']) for k in lay]
check('34 keys, no matrix position twice', len(lay)==34 and len(set(mat))==34)
for side,K,off in (('L',L,0),('R',R,3)):
    ks=[k for k in lay if k['label'][0]==side]
    ok=all(tuple(k['matrix'])==(K[k['label'][1:]][3]+off,K[k['label'][1:]][4]) for k in ks)
    check('%s half: layout matrix = PCB row/col nets'%side, ok and len(ks)==17)
    # relative positions: layout centre distances (units*19 mm) equal PCB centre distances
    worst=0
    for a in ks:
        for c in ks:
            pa=K[a['label'][1:]]; pc=K[c['label'][1:]]
            la=(a['x']+0.5,a['y']+0.5) if 'rx' not in a else (a['rx'],a['ry'])
            lc=(c['x']+0.5,c['y']+0.5) if 'rx' not in c else (c['rx'],c['ry'])
            worst=max(worst,abs(math.dist(pa[:2],pc[:2])-19*math.dist(la,lc)))
    check('%s half: key spacing matches the PCB'%side, worst<0.05, 'max error %.3f mm'%worst)
    sgn=1 if side=='L' else -1
    for k in ks:
        p=K[k['label'][1:]]; want=-(p[2]-90)
        if abs(want)>0.01: check('%s %s rotation'%(side,k['label']), abs(k.get('r',0)-want)<0.01, 'layout %s, PCB %.1f'%(k.get('r'),want))
    # handedness of the drawing: on the PCB, x increases from outer pinky (K5) to thumb (K16) on the left, and decreases on the right
    xs=lambda K,r: K[r][0]
    lx=lambda r: [k for k in ks if k['label'][1:]==r][0]['x']
    check('%s half: drawing has the same left/right order as the board'%side, (xs(K,'K5')<xs(K,'K16'))==(lx('K5')<lx('K16')))
print('%d failures'%fails); sys.exit(fails!=0)
