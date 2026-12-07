import re,sys
def tok(s): return re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+',s)
def parse(t,i=0):
    out=[]
    while i<len(t):
        x=t[i]
        if x=='(': sub,i=parse(t,i+1); out.append(sub)
        elif x==')': return out,i+1
        else: out.append(x.strip('"')); i+=1
    return out,i
def find(n,k): return [c for c in n if isinstance(c,list) and c and c[0]==k]
def load(f):
    root=parse(tok(open(f).read()))[0][0]
    comps={}
    for c in find(find(root,'components')[0],'comp'):
        ref=find(c,'ref')[0][1]; comps[ref]=(find(c,'value')[0][1],find(c,'footprint')[0][1] if find(c,'footprint') else '')
    nets={}
    for n in find(find(root,'nets')[0],'net'):
        nets[find(n,'name')[0][1]]=sorted((find(x,'ref')[0][1],find(x,'pin')[0][1]) for x in find(n,'node'))
    return comps,nets
a=load(sys.argv[1]); b=load(sys.argv[2])
print('components %d vs %d, identical (ref, value, footprint): %s'%(len(a[0]),len(b[0]),a[0]==b[0]))
print('nets %d vs %d, identical: %s'%(len(a[1]),len(b[1]),a[1]==b[1]))
print('pins in nets', sum(len(v) for v in a[1].values()), sum(len(v) for v in b[1].values()))
