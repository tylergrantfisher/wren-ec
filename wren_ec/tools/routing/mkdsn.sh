#!/bin/sh
# $1 = board with matrix+pre-routes, $2 = dsn out ; adds hole and key keepouts
PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
$PY - "$1" "$2" <<'PYEOF' 2>&1 | grep -v 'assert\|Debug\|leak'
import pcbnew, sys
b=pcbnew.LoadBoard(sys.argv[1]); pcbnew.ExportSpecctraDSN(b,sys.argv[2])
ko=[]
for f in b.GetFootprints():
    if f.GetReference().startswith('K'):
        c=f.GetPosition()
        for L in ('F.Cu','In1.Cu','In2.Cu','B.Cu'): ko.append('    (keepout "" (circle %s 14400 %d %d))'%(L,round(c.x/1000),-round(c.y/1000)))
s=open(sys.argv[2]).read()
for L in ('F.Cu','In1.Cu','In2.Cu','B.Cu'): s=s.replace('(circle %s 2700)'%L,'(circle %s 4400)'%L)
i=s.index('  (placement'); head=s[:i].rstrip(); j=head.rindex(')')
s=head[:j]+'\n'+'\n'.join(ko)+'\n  )\n'+s[i:]
assert s.count('(')==s.count(')'); open(sys.argv[2],'w').write(s); print('dsn ok, keepouts',len(ko))
PYEOF
