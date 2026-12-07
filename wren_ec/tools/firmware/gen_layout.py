"""Write the LAYOUT in firmware/wren_ec/keyboard.json from the key centres of wren_ec.kicad_pcb.
Usage: python3 gen_layout.py keyboard.json  (key data below was read from the PCB; check_layout.py re-checks it)"""
import json, sys
# K: (x mm, y mm, KiCad rotation, matrix row, matrix col) on the left half
K={1:(118.5,52.75,90,0,2),2:(137.5,47.75,90,0,3),3:(156.5,52.75,90,0,4),4:(175.5,52.75,90,0,5),
   5:(80.5,85.75,90,1,0),6:(99.5,82.75,90,1,1),7:(118.5,71.75,90,1,2),8:(137.5,66.75,90,1,3),9:(156.5,71.75,90,1,4),10:(175.5,71.75,90,1,5),
   11:(99.5,101.83,90,2,1),12:(118.5,90.83,90,2,2),13:(137.5,85.75,90,2,3),14:(156.5,90.83,90,2,4),15:(175.5,90.83,90,2,5),
   16:(185.0,109.75,90,2,6),17:(163.611,111.45,102,2,7)}
P=19.0                                   # key pitch on the PCB, mm
X0=min(v[0] for v in K.values()); Y0=min(v[1] for v in K.values())
GAP=2.0                                  # units between the halves in the drawing
XMAX=max((v[0]-X0)/P for v in K.values())
def key(k,side):
    x,y,rot,r,c=K[k]; cx=(x-X0)/P+0.5; cy=(y-Y0)/P+0.5   # key centre in units, top-left key corner at 0
    tilt=-(rot-90)                       # KiCad counter-clockwise -> KLE clockwise
    if side=='R': cx=2*XMAX+1+GAP-cx; tilt=-tilt; r+=3
    d={"matrix":[r,c],"x":round(cx-0.5,3),"y":round(cy-0.5,3),"label":side+"K%d"%k}
    if abs(tilt)>1e-6: d.update({"r":round(tilt,3),"rx":round(cx,3),"ry":round(cy,3)})
    return d
ORDER=[('L',[1,2,3,4]),('R',[4,3,2,1]),('L',[5,6,7,8,9,10]),('R',[10,9,8,7,6,5]),('L',[11,12,13,14,15]),('R',[15,14,13,12,11]),('L',[17,16]),('R',[16,17])]
d=json.load(open(sys.argv[1]))
d["layouts"]={"LAYOUT_split_3x5_2_wren":{"layout":[key(k,s) for s,ks in ORDER for k in ks]}}
json.dump(d,open(sys.argv[1],'w'),indent=4); print(sum(len(k) for _,k in ORDER),'keys written')
