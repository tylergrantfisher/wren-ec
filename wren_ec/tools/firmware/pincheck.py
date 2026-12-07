"""Cross-check firmware/wren_ec/config.h pins against the schematic netlist.
Usage: kicad-cli sch export netlist --format kicadsexpr -o wren.net wren_ec.kicad_sch
       python3 pincheck.py wren.net ../../firmware/wren_ec/config.h"""
import re, sys
src=open(__file__.replace('pincheck.py','_sexpr.py')).read().split("a=load(")[0]; exec(src)
root=parse(tok(open(sys.argv[1]).read()))[0][0]
net_of={}   # (ref,pin) -> net ; and U1 port name -> net
port={}
for n in find(find(root,'nets')[0],'net'):
    name=find(n,'name')[0][1]
    for x in find(n,'node'):
        ref=find(x,'ref')[0][1]; pin=find(x,'pin')[0][1]; fn=find(x,'pinfunction'); fn=fn[0][1] if fn else ''
        net_of[(ref,pin)]=name
        if ref=='U1' and fn: port[fn.split('_')[0]]=name
cfg=open(sys.argv[2]).read()
def macro(m): return re.search(r'#define\s+%s\s+(.+)'%m,cfg).group(1).split('/*')[0].strip()
def pins(m): return [('P'+p.strip()) for p in macro(m).strip('{} ').split(',')]
fails=0
def check(what,ok,detail):
    global fails; fails+=not ok; print(('PASS' if ok else 'FAIL'),'-',what,'-',detail)
# rows: U1 pin -> series resistor -> ROWn
rows=pins('EC_ROW_PINS')
for i,p in enumerate(rows):
    n=port.get(p); res=[r for (r,q),v in net_of.items() if v==n and r!='U1']
    other=[net_of.get((res[0],'1')),net_of.get((res[0],'2'))] if len(res)==1 else []
    check('row %d pin %s'%(i,p), 'ROW%d'%i in other, '%s -> %s -> %s'%(p,res,other))
for i,p in enumerate(pins('EC_AMUX_SEL_PINS')):
    n=port.get(p); check('mux select S%d pin %s'%(i,p), n=='AMUX_SEL_%d'%i and net_of.get(('U2',{0:'11',1:'10',2:'9'}[i]))==n, n)
p=pins('EC_AMUX_EN_PIN')[0]; check('mux enable %s'%p, port.get(p)==net_of.get(('U2','6')), '%s / U2.6 %s'%(port.get(p),net_of.get(('U2','6'))))
p=pins('EC_DISCHARGE_PIN')[0]; check('discharge %s on mux output / op-amp input'%p, port.get(p)==net_of.get(('U2','3'))==net_of.get(('U3','3')), port.get(p))
p=pins('EC_ANALOG_PIN')[0]; check('ADC %s on op-amp output'%p, port.get(p)==net_of.get(('U3','6')), port.get(p))
# columns: COLn must be on 74HC4051 channel EC_COL_CHANNELS[n]; channel k pin per datasheet
chan_pin={0:'13',1:'14',2:'15',3:'12',4:'1',5:'5',6:'2',7:'4'}
chs=[int(x) for x in macro('EC_COL_CHANNELS').strip('{} ').split(',')]
for c,ch in enumerate(chs):
    check('COL%d -> channel %d'%(c,ch), net_of.get(('U2',chan_pin[ch]))=='COL%d'%c, 'U2.%s is %s'%(chan_pin[ch],net_of.get(('U2',chan_pin[ch]))))
# split data
check('split serial pin A2', port.get('PA2')=='SPLIT_DATA' and re.search(r'"pin":\s*"A2"',open(sys.argv[2].replace('config.h','keyboard.json')).read()) is not None, port.get('PA2'))
# unused positions = matrix positions with no key
keys=set()
for n,v in {}.items(): pass
used=set()
for (ref,pin),n in net_of.items():
    if ref.startswith('K') and pin=='2': used.add((ref,int(n[3:]),None))
kr={ref:int(n[3:]) for (ref,pin),n in net_of.items() if ref.startswith('K') and pin=='2'}
kc={ref:int(n[3:]) for (ref,pin),n in net_of.items() if ref.startswith('K') and pin=='1'}
pos={(kr[k],kc[k]) for k in kr}
un=set(eval(macro('EC_UNUSED_POSITIONS').replace('{','(').replace('}',')')))
allp={(r,c) for r in range(3) for c in range(8)}
check('EC_UNUSED_POSITIONS = positions without a key', un==allp-pos and len(pos)==17, 'keys %d, unused %s'%(len(pos),sorted(allp-pos)))
print('%d failures'%fails); sys.exit(fails!=0)
