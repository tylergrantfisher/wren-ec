# Path-traced README render of both halves with Mitsuba 3.
# The PCBs (with their parts) come from `kicad-cli pcb export glb`; plates, DynaCap housings, sliders, keycaps and
# standoffs are modelled here from the geometry tools/plates/dumpgeo.py writes.
# usage: render.py geoL.json geoR.json L.glb R.glb out.png [--no-keycaps] [--spp N] [--size WxH]
# Needs: mitsuba, manifold3d, trimesh, numpy, pillow. Scene units are mm; z = 0 is the PCB top.
# The plate-to-PCB gap is an estimate (see README: not measured yet).
import json, sys, math, os, tempfile
import numpy as np, trimesh, mitsuba as mi
from manifold3d import Manifold, CrossSection, FillRule
for _v in ('metal_ad_rgb', 'llvm_ad_rgb', 'scalar_rgb'):   # GPU on Apple silicon, else CPU
    try: mi.set_variant(_v); break
    except Exception: pass

A = sys.argv[1:]
CAPS = '--no-keycaps' not in A
SPP = int(A[A.index('--spp') + 1]) if '--spp' in A else 256
W, H = map(int, (A[A.index('--size') + 1] if '--size' in A else '2400x1100').split('x'))
geoL, geoR, glbL, glbR, OUT = A[:5]

GAP, PT, BT, STAND, PCB_T = 4.8, 1.6, 1.6, 6.0, 1.6
RIGHT_DX = 180.0                    # right half offset: 135 mm wide halves, 45 mm apart
TOP = GAP + PT                      # plate top
SLID = TOP + 5.4                    # slider top (rest)
CAPZ = SLID + 0.6                   # keycap skirt bottom

parts = {}                          # material -> list of (V, F, smooth)
def add(mat, m, smooth=False, dx=0.0):
    if isinstance(m, Manifold):
        mesh = m.to_mesh(); v = np.asarray(mesh.vert_properties)[:, :3].copy(); f = np.asarray(mesh.tri_verts)
    else:
        v, f = m
    if len(f) == 0: return
    v = v.copy(); v[:, 0] += dx
    parts.setdefault(mat, []).append((v, f, smooth))

def rrect(w, h, r, n=10):
    r = min(r, w / 2 - 1e-3, h / 2 - 1e-3); pts = []
    for cx, cy, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n); pts.append((cx + r*math.cos(a), cy + r*math.sin(a)))
    return CrossSection([pts])
def poly(outer, holes=()):
    f = lambda ring: [(x, -y) for x, y in (ring[:-1] if ring[0] == ring[-1] else ring)]
    return CrossSection([f(outer)] + [f(h) for h in holes], FillRule.EvenOdd)
def slab(cs, z0, z1): return cs.extrude(z1 - z0).translate((0, 0, z0))
def place(m, x, y, deg): return m.rotate((0, 0, deg)).translate((x, -y, 0))
def lofted(layers):
    """Hull of rounded rectangles: (w, h, r, z, dy) per layer."""
    return Manifold.batch_hull([rrect(w, h, r, 12).extrude(1e-3).translate((0, dy, z)) for w, h, r, z, dy in layers])

def rr_pts(w, h, r, n=12):
    r = min(r, w / 2 - 1e-3, h / 2 - 1e-3); pts = []
    for cx, cy, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n); pts.append((cx + r*math.cos(a), cy + r*math.sin(a)))
    return np.array(pts)

# Blank keycaps in a sculpted Topre-like (HHKB-style) profile: tall, near-straight walls, a cylindrical dish,
# and a per-row top height/angle. +y is away from the typist. (back height at the top centre mm, top tilt deg)
ROWS = {'top': (10.6, 7.0), 'home': (9.4, 2.0), 'bottom': (9.9, -6.0), 'thumb': (9.6, -3.0)}
def keycap(row):
    H0, tilt = ROWS[row]; tz = math.tan(math.radians(tilt))
    pts = []
    # HHKB caps: straight steep walls, a big near-square top with small corner radii, top set back so the
    # front wall shows, crisp top edge
    for k in range(5):                              # walls: 18.0 sq skirt -> 13.6 x 13.0 top, straight
        t = k / 4
        q = rr_pts(18.0 - 4.4*t, 18.0 - 5.0*t, 0.7 + 0.4*t); z = (H0 - 0.35) * t
        pts += [(x, y + 0.9*t, z + tz * y * t) for x, y in q]
    for k in range(1, 4):                           # rounded top edge, 0.35 mm
        a = math.pi / 2 * k / 3; e = 0.35 * (1 - math.cos(a))
        q = rr_pts(13.6 - 2*e, 13.0 - 2*e, 1.1)
        pts += [(x, y + 0.9, H0 - 0.35 + 0.35*math.sin(a) + tz * y) for x, y in q]
    body = Manifold.hull_points(np.array(pts))
    R = 30.0                                        # cylindrical dish across the key, ~0.55 mm deep
    dish = Manifold.cylinder(40, R, R, 128, True).rotate((90, 0, 0)).translate((0, 0, R - 0.55)) \
        .rotate((tilt, 0, 0)).translate((0, 0.9, H0))
    inner = lofted([(16.2, 16.2, 0.6, -0.01, 0), (12.0, 11.4, 0.9, H0 - 3.2, 0.9)])   # hollow underside
    return (body - dish - inner).translate((0, 0, CAPZ))
ROW_OF = {**{n: 'top' for n in range(1, 5)}, **{n: 'home' for n in range(5, 11)},
          **{n: 'bottom' for n in range(11, 16)}, 16: 'thumb', 17: 'thumb'}

def half(geo, dx):
    p = geo['plate']['polys'][0]
    add('plate', slab(poly(p['outer'], p['holes']), GAP, TOP), dx=dx)
    for s in geo['plate']['silk']:
        add('silk', slab(poly(s['outer'], s['holes']), TOP, TOP + 0.03), dx=dx)
    b = geo['bottom']['polys'][0]
    add('plate', slab(poly(b['outer'], b['holes']), -PCB_T - STAND - BT, -PCB_T - STAND), dx=dx)
    for r, x, y in geo['pcb']['holes']:
        if r in ('H1', 'H2', 'H3', 'H4', 'H5'):           # M-F standoffs under the PCB + screw heads
            add('brass', place(CrossSection.circle(1.75, 6).extrude(STAND).translate((0, 0, -PCB_T - STAND)), x, y, 30), dx=dx)
        add('screw', place(Manifold.cylinder(1.4, 1.9, 1.7, 32).translate((0, 0, TOP)), x, y, 0), smooth=True, dx=dx)
    under = rrect(14.5, 13.9, 2.0)
    collar_lo, collar_hi = rrect(13.6, 13.2, 2.4), rrect(12.8, 12.4, 2.4)
    bore = Manifold.cylinder(10, 5.9, 5.9, 64).translate((0, 0, TOP - 1))
    collar = Manifold.batch_hull([collar_lo.extrude(2.6).translate((0, 0, TOP)), collar_hi.extrude(1e-3).translate((0, 0, TOP + 3.2))]) - bore
    stem = Manifold.cylinder(SLID - TOP + 1, 5.5, 5.5, 64).translate((0, 0, TOP - 1))
    stem = stem - Manifold.cylinder(0.5, 4.6, 5.6, 64).translate((0, 0, SLID - 0.5)) + Manifold.cylinder(0.5, 5.5, 4.6, 64).translate((0, 0, SLID - 0.5))
    cross = (CrossSection.square((4.1, 1.17), True) + CrossSection.square((1.17, 4.1), True)).extrude(3.6).translate((0, 0, SLID))
    caps = {r: keycap(r) for r in ROWS}
    for r, x, y, deg in geo['pcb']['keys']:
        rot = deg - 90                                # footprints sit at 90 deg; keycap model faces +y at 0
        add('housing', place(slab(under, 0, GAP), x, y, rot), dx=dx)
        add('housing', place(collar, x, y, rot), smooth=True, dx=dx)
        add('slider', place(stem, x, y, rot), smooth=True, dx=dx)
        if CAPS:
            n = int(r[1:])
            add('cap_mod' if n in (16, 17) else 'cap', place(caps[ROW_OF[n]], x, y, rot), smooth=True, dx=dx)
        else:
            add('slider', place(cross, x, y, rot), dx=dx)

def board(path, dx):
    # glTF is y-up metres: board x -> x, board y (down) -> z, height -> y with the bare board top at ~1.51 mm
    s = trimesh.load(path)
    for m in s.dump(concatenate=False):
        c = tuple(int(v) for v in m.visual.material.baseColorFactor[:3])
        v = np.asarray(m.vertices) * 1000.0
        v = np.column_stack([v[:, 0], -v[:, 2], v[:, 1] - 1.56])
        mat = {(20, 51, 36): 'mask', (107, 115, 74): 'fr4', (255, 255, 255): 'pcbsilk'}.get(c, 'comp_%02x%02x%02x' % c)
        add(mat, (v, np.asarray(m.faces)), dx=dx)

half(json.load(open(geoL)), 0.0); board(glbL, 0.0)
half(json.load(open(geoR)), RIGHT_DX); board(glbR, RIGHT_DX)

def srgb(c): return [((x / 255) ** 2.2) for x in c]
MATS = {
    'plate':      {'type': 'roughplastic', 'distribution': 'ggx', 'alpha': 0.28, 'diffuse_reflectance': {'type': 'rgb', 'value': [0.012, 0.012, 0.013]}},
    'mask':       {'type': 'roughplastic', 'distribution': 'ggx', 'alpha': 0.12, 'diffuse_reflectance': {'type': 'rgb', 'value': [0.010, 0.010, 0.011]}},
    'fr4':        {'type': 'diffuse', 'reflectance': {'type': 'rgb', 'value': [0.05, 0.045, 0.035]}},
    'silk':       {'type': 'diffuse', 'reflectance': {'type': 'rgb', 'value': [0.80, 0.80, 0.78]}},
    'pcbsilk':    {'type': 'diffuse', 'reflectance': {'type': 'rgb', 'value': [0.80, 0.80, 0.78]}},
    'brass':      {'type': 'roughconductor', 'material': 'none', 'alpha': 0.25, 'specular_reflectance': {'type': 'rgb', 'value': [0.80, 0.58, 0.28]}},
    'screw':      {'type': 'roughconductor', 'material': 'none', 'alpha': 0.3, 'specular_reflectance': {'type': 'rgb', 'value': [0.10, 0.10, 0.11]}},
    'housing':    {'type': 'roughplastic', 'distribution': 'ggx', 'alpha': 0.35, 'diffuse_reflectance': {'type': 'rgb', 'value': [0.035, 0.035, 0.037]}},
    'slider':     {'type': 'roughplastic', 'distribution': 'ggx', 'alpha': 0.35, 'diffuse_reflectance': {'type': 'rgb', 'value': srgb((226, 220, 205))}},
    'cap':        {'type': 'roughplastic', 'distribution': 'ggx', 'alpha': 0.45, 'diffuse_reflectance': {'type': 'rgb', 'value': srgb((238, 235, 226))}},   # off-white alphas
    'cap_mod':    {'type': 'roughplastic', 'distribution': 'ggx', 'alpha': 0.45, 'diffuse_reflectance': {'type': 'rgb', 'value': srgb((192, 193, 189))}},   # light grey mods
}

def write_ply(path, v, f, n=None):
    with open(path, 'wb') as fh:
        hdr = 'ply\nformat binary_little_endian 1.0\nelement vertex %d\nproperty float x\nproperty float y\nproperty float z\n' % len(v)
        if n is not None: hdr += 'property float nx\nproperty float ny\nproperty float nz\n'
        hdr += 'element face %d\nproperty list uchar int vertex_indices\nend_header\n' % len(f)
        fh.write(hdr.encode())
        fh.write((np.hstack([v, n]) if n is not None else v).astype('<f4').tobytes())
        rec = np.zeros(len(f), dtype=[('n', 'u1'), ('i', '<i4', 3)]); rec['n'] = 3; rec['i'] = f; fh.write(rec.tobytes())

def shade(v, f, angle):
    """Split into per-corner vertices; corner normal = area-weighted mean of the faces at that vertex within angle."""
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])           # length = 2*area
    u = fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
    cv = f.ravel(); cf = np.repeat(np.arange(len(f)), 3)
    if angle <= 0:
        n = u[cf]
    else:
        order = np.argsort(cv, kind='stable'); scv = cv[order]
        starts = np.r_[0, np.flatnonzero(np.diff(scv)) + 1]; counts = np.diff(np.r_[starts, len(scv)])
        grp_start = np.repeat(starts, counts); grp_cnt = np.repeat(counts, counts)
        i = np.repeat(np.arange(len(scv)), grp_cnt)
        j = grp_start[i] + (np.arange(len(i)) - np.repeat(np.cumsum(grp_cnt) - grp_cnt, grp_cnt))
        fi, fj = cf[order[i]], cf[order[j]]
        keep = (u[fi] * u[fj]).sum(1) > math.cos(angle)
        acc = np.zeros((len(scv), 3)); np.add.at(acc, i[keep], fn[fj[keep]])
        n = np.empty_like(acc); n[order] = acc
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    return v[cv], np.arange(len(cv)).reshape(-1, 3), n

tmp = tempfile.mkdtemp(); scene = {'type': 'scene'}; lo = np.full(3, 1e9); hi = -lo
for mat, items in parts.items():
    vs, fs, ns, off = [], [], [], 0
    for v, f, smooth in items:
        v2, f2, n2 = shade(np.asarray(v, float), np.asarray(f), math.radians(35) if smooth else 0)
        vs.append(v2); fs.append(f2 + off); ns.append(n2); off += len(v2)
    V, F, N = np.vstack(vs), np.vstack(fs), np.vstack(ns)
    lo = np.minimum(lo, V.min(0)); hi = np.maximum(hi, V.max(0))
    p = os.path.join(tmp, mat + '.ply'); write_ply(p, V, F, N)
    bsdf = MATS.get(mat) or {'type': 'roughplastic', 'alpha': 0.4, 'diffuse_reflectance': {'type': 'rgb', 'value': srgb([int(mat[5+2*i:7+2*i], 16) for i in range(3)])}}
    scene[mat] = {'type': 'ply', 'filename': p, 'bsdf': bsdf}

c = (lo + hi) / 2; span = hi[0] - lo[0]; floor_z = lo[2] - 0.01
scene['floor'] = {'type': 'rectangle', 'to_world': mi.ScalarTransform4f().translate([c[0], c[1], floor_z]).scale(3000),
                  'bsdf': {'type': 'diffuse', 'reflectance': {'type': 'rgb', 'value': [0.8, 0.8, 0.8]}}}
scene['key'] = {'type': 'rectangle', 'emitter': {'type': 'area', 'radiance': {'type': 'rgb', 'value': [14, 14, 13.5]}},
                'to_world': mi.ScalarTransform4f().look_at(origin=[c[0] - 260, c[1] - 120, 380], target=[c[0], c[1], 0], up=[0, 0, 1]).scale(140)}
scene['fill'] = {'type': 'constant', 'radiance': {'type': 'rgb', 'value': [0.45, 0.45, 0.47]}}
ELEV, FOV = math.radians(52), 20.0
dist = span * 0.5 / math.tan(math.radians(FOV) / 2) * 1.12
target = [c[0], c[1] + 6, 0]
eye = [c[0], c[1] - dist * math.cos(ELEV), dist * math.sin(ELEV)]
scene['cam'] = {'type': 'perspective', 'fov': FOV, 'fov_axis': 'x',
                'to_world': mi.ScalarTransform4f().look_at(origin=eye, target=target, up=[0, 0, 1]),
                'film': {'type': 'hdrfilm', 'width': W, 'height': H, 'rfilter': {'type': 'gaussian'}},
                'sampler': {'type': 'independent', 'sample_count': SPP}}
scene['integrator'] = {'type': 'path', 'max_depth': 8}
# three passes: everything; floor only (for a shadow-catcher white background); objects only (alpha matte)
floorless = {k: v for k, v in scene.items() if k != 'floor'}
objs = dict(floorless, integrator={'type': 'path', 'max_depth': 2, 'hide_emitters': True}); objs['cam'] = dict(scene['cam'], film=dict(scene['cam']['film'], pixel_format='rgba'))
only_floor = {k: v for k, v in scene.items() if k in ('type', 'floor', 'key', 'fill', 'cam', 'integrator')}
full = np.array(mi.render(mi.load_dict(scene)))
flo = np.array(mi.render(mi.load_dict(only_floor), spp=max(16, SPP // 4)))
alpha = np.array(mi.render(mi.load_dict(objs), spp=max(16, SPP // 4)))[:, :, 3:4]
shadow = np.clip(full / np.maximum(flo, 1e-6), 0, 1).mean(2)
from PIL import Image
def blur(a, sig):                                               # separable gaussian; denoises the soft shadow
    k = np.exp(-0.5 * (np.arange(-3 * int(sig + 1), 3 * int(sig + 1) + 1) / sig) ** 2); k /= k.sum()
    a = np.apply_along_axis(lambda r: np.convolve(np.pad(r, len(k) // 2, mode='edge'), k, 'valid'), 1, a)
    return np.apply_along_axis(lambda r: np.convolve(np.pad(r, len(k) // 2, mode='edge'), k, 'valid'), 0, a)
shadow = blur(shadow, W / 600)[:, :, None]
shadow = np.where(shadow > 0.985, 1.0, shadow)
img = alpha * (full / np.median(flo)) + (1 - alpha) * shadow
img = np.clip(img, 0, 1)
img = np.where(img <= 0.0031308, 12.92 * img, 1.055 * img ** (1 / 2.4) - 0.055)
im = Image.fromarray((img * 255 + 0.5).astype(np.uint8))
# trim to the keyboard and its shadow, with a margin
ys, xs = np.nonzero((np.asarray(im).min(2) < 246)); m = int(0.03 * W)
im.crop((max(0, xs.min() - m), max(0, ys.min() - m), min(W, xs.max() + m), min(H, ys.max() + m))).save(OUT)
print('rendered', OUT, {k: sum(len(f) for _, f, _ in v) for k, v in parts.items() if not k.startswith('comp')})
