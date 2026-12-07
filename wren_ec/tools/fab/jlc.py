# JLCPCB assembly files from kicad-cli exports: BOM (grouped, LCSC part numbers) and CPL (placement).
# usage: jlc.py bom_raw.csv pos_raw.csv out_prefix
# Only parts with an LCSC number and not DNP are assembled; everything else is listed as skipped.
# Rotations are KiCad's (bottom side as KiCad reports it): confirm them in JLC's placement preview.
import csv, sys, collections
bom_raw, pos_raw, out = sys.argv[1:4]
rows = list(csv.DictReader(open(bom_raw)))
fit = [r for r in rows if r['LCSC'].strip() and not r['DNP'].strip() and not r['ExclBOM'].strip()]
skip = [r for r in rows if r not in fit and not r['ExclBOM'].strip()]
groups = collections.OrderedDict()
for r in fit:
    groups.setdefault((r['Value'], r['Footprint'].split(':')[-1], r['LCSC'].strip()), []).append(r['Ref'])
with open(out + '_bom.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'])
    for (val, fp, lcsc), refs in groups.items():
        w.writerow([val, ','.join(sorted(refs, key=lambda s: (s.rstrip('0123456789'), int(s[len(s.rstrip('0123456789')):] or 0)))), fp, lcsc])
fitrefs = {r['Ref'] for r in fit}
pos = {r['Ref']: r for r in csv.DictReader(open(pos_raw))}
missing = sorted(fitrefs - pos.keys())
assert not missing, 'BOM parts with no placement: %s' % missing
with open(out + '_cpl.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
    for ref in sorted(fitrefs, key=lambda s: (s.rstrip('0123456789'), int(s[len(s.rstrip('0123456789')):] or 0))):
        p = pos[ref]
        w.writerow([ref, '%.4fmm' % float(p['PosX']), '%.4fmm' % float(p['PosY']), p['Side'].capitalize(), '%g' % (float(p['Rot']) % 360)])
print('%s: %d parts in %d BOM lines; skipped (no LCSC or DNP): %s' % (out, len(fitrefs), len(groups), ', '.join(sorted(r['Ref'] for r in skip)) or 'none'))
