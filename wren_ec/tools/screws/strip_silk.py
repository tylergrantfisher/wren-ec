# Removes silkscreen graphics (fp_poly/fp_circle/fp_line/fp_arc on *.SilkS) from footprints H6..H18 in a .kicad_pcb (text edit; SWIG can't iterate them here).
import sys,re
p=sys.argv[1]; s=open(p).read(); out=[]; i=0; n=0
for m in re.finditer(r'\n\t\(footprint "[^"]*HOLE_M2"',s):
    pass
def block_end(s,a):
    d=0
    for k in range(a,len(s)):
        if s[k]=='(': d+=1
        elif s[k]==')':
            d-=1
            if d==0: return k+1
starts=[m.start()+1 for m in re.finditer(r'\n\t\(footprint "[^"]*HOLE_M2"',s)]
res=s; 
for a in reversed(starts):
    e=block_end(s,a); fp=s[a:e]
    m=re.search(r'"Reference" "H(\d+)"',fp)
    if not m or int(m.group(1))<6: continue
    new=fp; 
    for g in reversed([(x.start(),block_end(fp,x.start()+2)) for x in re.finditer(r'\n\t\t\(fp_(poly|circle|line|arc)\b',fp)]):
        if re.search(r'\(layer "[FB]\.SilkS"\)',fp[g[0]:g[1]]): new=new[:g[0]]+new[g[1]:]; n+=1
    res=res[:a]+new+res[e:]
open(p,'w').write(res); print(p,'removed',n)
