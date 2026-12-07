import json, sys, heapq, math
import numpy as np
from PIL import Image, ImageDraw
d=json.load(open(sys.argv[1])); jobs=json.load(open(sys.argv[2]))
CU=['F.Cu','In1.Cu','In2.Cu','B.Cu']; LI={l:i for i,l in enumerate(CU)}
TW,CLR,VD,VDR=0.2,0.2,0.6,0.3
RT=CLR+TW/2+0.012; RV=CLR+VD/2+0.03
def px(x,y): return ((x-X0)/G,(y-Y0)/G)
def blank(): return Image.new('1',(NX,NY),0)
def draw_items(imgs, r, net_filter, holes_r=None):
    # imgs: dict layer->ImageDraw ; draw copper inflated by r for items where net_filter(net) True
    for p in d['pads']:
        if p['layer'] in imgs and net_filter(p['net']):
            pts=[px(*q) for q in p['poly']]; g=imgs[p['layer']]
            g.polygon(pts,fill=1)
            if r>0: g.line(pts+[pts[0]],fill=1,width=max(1,int(math.ceil(2*r/G))+2),joint='curve')
            if r>0:
                for q in pts: g.ellipse([q[0]-r/G,q[1]-r/G,q[0]+r/G,q[1]+r/G],fill=1)
    for t in d['tracks']:
        if t['l'] in imgs and net_filter(t['net']):
            g=imgs[t['l']]; a=px(t['x0'],t['y0']); c=px(t['x1'],t['y1']); w=t['w']/2+r
            g.line([a,c],fill=1,width=max(1,int(math.ceil(2*w/G))+2))
            for q in (a,c): g.ellipse([q[0]-w/G,q[1]-w/G,q[0]+w/G,q[1]+w/G],fill=1)
    for v in d['vias']:
        if net_filter(v['net']):
            q=px(v['x'],v['y']); w=v['d']/2+r
            for g in imgs.values(): g.ellipse([q[0]-w/G,q[1]-w/G,q[0]+w/G,q[1]+w/G],fill=1)
    if holes_r is not None:
        for h in d['holes']:
            q=px(h['x'],h['y']); w=h['r']+(0.9 if h['net']=='' else holes_r)
            for g in imgs.values(): g.ellipse([q[0]-w/G,q[1]-w/G,q[0]+w/G,q[1]+w/G],fill=1)
def masks(net, r):
    ims={l:blank() for l in CU}; dr={l:ImageDraw.Draw(ims[l]) for l in CU}
    draw_items(dr, r, lambda n: n!=net, holes_r=0.25+ (r-RT if r>RT else 0) + TW/2)
    for (kx,ky) in d.get('keys',[]):
        q=px(kx,ky); w=7.0+r
        for g in dr.values(): g.ellipse([q[0]-w/G,q[1]-w/G,q[0]+w/G,q[1]+w/G],fill=1)
    m=np.stack([np.array(ims[l],dtype=bool) for l in CU])
    ob=Image.new('1',(NX,NY),1); og=ImageDraw.Draw(ob); pts=[px(*q) for q in d['outline']]
    og.polygon(pts,fill=0); og.line(pts+[pts[0]],fill=1,width=max(1,int(round(2*(0.5+r)/G))))
    m|=np.array(ob,dtype=bool)[None,:,:]
    return m
results=[]
for job in jobs:
    net=job['net']
    X0,Y0,X1,Y1=job['box']; G=job.get('grid',0.025)
    RT=CLR+TW/2+max(0.012,0.7*G); RV=CLR+VD/2+max(0.03,0.7*G)
    NX=int(round((X1-X0)/G))+1; NY=int(round((Y1-Y0)/G))+1
    obs=masks(net,RT); vobs=masks(net,RV).any(axis=0)
    # start: the start pad (exact); target: other same-net copper (exact)
    sims={l:blank() for l in CU}; sd={l:ImageDraw.Draw(sims[l]) for l in CU}
    tims={l:blank() for l in CU}; td={l:ImageDraw.Draw(tims[l]) for l in CU}
    for p in d['pads']:
        if p['net']!=net: continue
        pts=[px(*q) for q in p['poly']]
        if p['ref']==job.get('ref') and p['num']==job.get('pin'): sd[p['layer']].polygon(pts,fill=1)
        elif job.get('targets') is None or [p['ref'],p['num']] in job['targets']: td[p['layer']].polygon(pts,fill=1)
    draw_items(td,0,lambda n:n==net) if False else None
    for t in (d['tracks'] if not (job.get('targets') or job.get('tpt')) else []):
        if t['net']==net:
            a=px(t['x0'],t['y0']); c=px(t['x1'],t['y1']); td[t['l']].line([a,c],fill=1,width=max(1,int(t['w']/G*0.6)))
    for v in (d['vias'] if not (job.get('targets') or job.get('tpt')) else []):
        if v['net']==net:
            q=px(v['x'],v['y']); w=v['d']/2*0.6
            for g in td.values(): g.ellipse([q[0]-w/G,q[1]-w/G,q[0]+w/G,q[1]+w/G],fill=1)
    if job.get('spt'):
        sims={l:blank() for l in CU}; sd={l:ImageDraw.Draw(sims[l]) for l in CU}
        x,y,L=job['spt']; q=px(x,y); sd[L].ellipse([q[0]-0.1/G,q[1]-0.1/G,q[0]+0.1/G,q[1]+0.1/G],fill=1)
    if job.get('tpt'):
        tims={l:blank() for l in CU}; td={l:ImageDraw.Draw(tims[l]) for l in CU}
        x,y,L=job['tpt']; q=px(x,y); td[L].ellipse([q[0]-0.1/G,q[1]-0.1/G,q[0]+0.1/G,q[1]+0.1/G],fill=1)
    S=np.stack([np.array(sims[l],dtype=bool) for l in CU]); T=np.stack([np.array(tims[l],dtype=bool) for l in CU])
    if job.get('target'):
        tx,ty=job['target']; T[:]=False
        ci,cj=int(round((ty-Y0)/G)),int(round((tx-X0)/G)); T[LI[job['tlayer']],ci-1:ci+2,cj-1:cj+2]=True
    obs&=~S; obs&=~T; free=~obs
    tz,ti,tj=np.nonzero(T&free)
    if len(ti)==0: print(net,'no reachable target'); continue
    tcx,tcy=tj.mean(),ti.mean()
    INF=1e18; gc=np.full(obs.shape,INF); prev={}
    pq=[]
    for z,i,j in zip(*np.nonzero(S)):
        gc[z,i,j]=0; heapq.heappush(pq,(0,0,(z,i,j)))
    VC=job.get('via_cost',3.0)/G
    moves=[(0,1,1),(1,0,1),(0,-1,1),(-1,0,1),(1,1,1.414),(1,-1,1.414),(-1,1,1.414),(-1,-1,1.414)]
    found=None; n=0
    while pq:
        f,gv,(z,i,j)=heapq.heappop(pq)
        if gv>gc[z,i,j]: continue
        n+=1
        if T[z,i,j]: found=(z,i,j); break
        for di,dj,c in moves:
            a,bb=i+di,j+dj
            if 0<=a<NY and 0<=bb<NX and free[z,a,bb]:
                ng=gv+c*(1.3 if z==0 else 1)
                if ng<gc[z,a,bb]:
                    gc[z,a,bb]=ng; prev[(z,a,bb)]=(z,i,j); heapq.heappush(pq,(ng+0.9*math.hypot(a-tcy,bb-tcx),ng,(z,a,bb)))
        if not vobs[i,j] and not S[z,i,j]:
            for z2 in range(4):
                if z2!=z and free[z2,i,j]:
                    ng=gv+VC
                    if ng<gc[z2,i,j]:
                        gc[z2,i,j]=ng; prev[(z2,i,j)]=(z,i,j); heapq.heappush(pq,(ng+0.9*math.hypot(i-tcy,j-tcx),ng,(z2,i,j)))
    if not found: print(net,'FAILED after',n); continue
    path=[found]
    while path[-1] in prev: path.append(prev[path[-1]])
    path.reverse()
    # to segments
    segs=[];vias=[]
    cur=[path[0]]
    for a,c in zip(path,path[1:]):
        if a[0]!=c[0]:
            segs.append((CU[a[0]],cur)); vias.append(a[1:]); cur=[c]
        else: cur.append(c)
    segs.append((CU[cur[0][0]],cur))
    def simplify(pts):
        out=[pts[0]]
        for k in range(1,len(pts)-1):
            d1=(pts[k][1]-out[-1][1],pts[k][2]-out[-1][2]); d2=(pts[k+1][1]-pts[k][1],pts[k+1][2]-pts[k][2])
            n1=(np.sign(d1[0]),np.sign(d1[1])); n2=(np.sign(d2[0]),np.sign(d2[1]))
            if n1!=n2: out.append(pts[k])
        out.append(pts[-1]); return out
    res={'net':net,'tracks':[],'vias':[]}
    for L,pts in segs:
        if len(pts)<2: continue
        z=LI[L]
        def clear(a,c):
            n=int(max(abs(c[1]-a[1]),abs(c[2]-a[2]))*2)+1
            for k in range(n+1):
                i=int(round(a[1]+(c[1]-a[1])*k/n)); j=int(round(a[2]+(c[2]-a[2])*k/n))
                if not free[z,i,j] and not S[z,i,j] and not T[z,i,j]: return False
            return True
        sp=[pts[0]]; i=0
        while i<len(pts)-1:
            j=len(pts)-1
            while j>i+1 and not clear(pts[i],pts[j]): j-=1
            sp.append(pts[j]); i=j
        res['tracks'].append({'l':L,'pts':[(X0+q[2]*G,Y0+q[1]*G) for q in sp]})
    res['vias']=[(X0+j*G,Y0+i*G) for i,j in vias]
    results.append(res)
    # add to obstacles for later jobs
    for tr in res['tracks']:
        for a,c in zip(tr['pts'],tr['pts'][1:]): d['tracks'].append(dict(l=tr['l'],x0=a[0],y0=a[1],x1=c[0],y1=c[1],w=TW,net=net))
    for v in res['vias']: d['vias'].append(dict(x=v[0],y=v[1],d=VD,net=net))
    print(net,'routed: expansions',n,'segments',sum(len(t['pts'])-1 for t in res['tracks']),'vias',len(res['vias']),'layers',sorted({t['l'] for t in res['tracks']}))
json.dump(results,open(sys.argv[3],'w'))
