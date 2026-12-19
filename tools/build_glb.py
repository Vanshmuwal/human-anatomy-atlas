import numpy as np, json, struct, re, sys
import fast_simplification as fs

TARGET = float(sys.argv[1]) if len(sys.argv) > 1 else 1.6e6
m = list(np.load('./raw_meshes.npy', allow_pickle=True))
counts = np.array([len(x['tri']) // 3 for x in m], float)


def total(r):
    return np.minimum(counts, np.clip(counts * r, 400, 30000)).sum()


lo, hi = 0.0, 1.0
for _ in range(40):
    mid = (lo + hi) / 2
    (lo, hi) = (mid, hi) if total(mid) < TARGET else (lo, mid)
r = lo
print('ratio', r, 'est', total(r))


def weld(co, tri):
    q = np.round(co / 1e-6).astype(np.int64)
    _, idx, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    t = inv[tri.reshape(-1, 3)]
    keep = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
    return co[idx], t[keep]


def normals(co, t):
    fn = np.cross(co[t[:, 1]] - co[t[:, 0]], co[t[:, 2]] - co[t[:, 0]])
    vn = np.zeros_like(co)
    for k in range(3):
        np.add.at(vn, t[:, k], fn)
    l = np.linalg.norm(vn, axis=1, keepdims=True); l[l == 0] = 1
    return (vn / l).astype(np.float32)


# ---------- colors ----------
def color_for(x):
    n = x['name'].lower(); g = ' '.join(x['groups']).lower(); s = x['sys']
    c = x['color']
    eye = {'sclera': [.95, .94, .90], 'cornea': [.75, .88, .95], 'iris': [.32, .45, .68], 'lens': [.86, .93, .97],
           'vitreous': [.80, .90, .95], 'retina': [.88, .45, .30], 'anterior chamber': [.70, .86, .94],
           'segment of eyeball': [.92, .89, .84], 'zonular': [.92, .85, .62]}
    for k, v in eye.items():
        if k in n: return v
    if c and not all(abs(v - 0.8) < 1e-3 for v in c) and s not in ('Skeletal', 'Muscular'):
        return [(v * 12.92 if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055) for v in c]
    if s == 'Skeletal':
        if 'teeth' in g or 'tooth' in n or 'incisor' in n or 'molar' in n or 'canine' in n:
            return [0.95, 0.93, 0.85]
        if 'cartilage' in n:
            return [0.62, 0.78, 0.86]
        return [0.90, 0.86, 0.74]
    if s == 'Muscular':
        if 'tendon' in n or 'aponeuros' in n or 'tract' in n or 'retinacul' in n or 'sheath' in n or 'fascia' in n:
            return [0.85, 0.80, 0.70]
        if 'bursa' in n:
            return [0.30, 0.55, 0.75]
        return [0.72, 0.18, 0.16]
    if s == 'Joints & Ligaments':
        if 'disc' in n or 'cartilage' in n or 'pulposus' in n or 'fibrosus' in n or 'menisc' in n or 'labrum' in n:
            return [0.55, 0.74, 0.84]
        return [0.82, 0.86, 0.80]
    if s == 'Cardiovascular':
        if 'vein' in g or 'venous' in g or 'vein' in n or 'sinus' in n or 'venous' in n:
            return [0.18, 0.32, 0.78]
        if 'heart' in g and 'arter' not in n:
            return [0.66, 0.20, 0.22]
        return [0.80, 0.12, 0.12]
    if s == 'Lymphatic':
        return [0.40, 0.72, 0.35]
    if s == 'Nervous & Sense organs':
        if any(k in n for k in ['iris']): return [0.35, 0.45, 0.65]
        if 'lens' in n or 'cornea' in n or 'vitreous' in n or 'chamber' in n: return [0.80, 0.90, 0.95]
        if 'sclera' in n: return [0.96, 0.96, 0.94]
        if 'retina' in n: return [0.85, 0.45, 0.35]
        if 'nerve' in n or 'plexus' in n or 'branch' in n or 'ramus' in n or 'rami' in n or 'trunk' in n or 'peripheral' in g:
            return [0.95, 0.83, 0.30]
        if 'grey' in n or 'gray' in n or 'cortex' in n or 'gyrus' in n or 'nucleus' in n:
            return [0.78, 0.62, 0.62]
        return [0.90, 0.80, 0.76]
    if s == 'Visceral organs':
        for k, v in [('liver', [0.50, 0.17, 0.14]), ('lung', [0.88, 0.62, 0.62]), ('bronch', [0.80, 0.78, 0.70]),
                     ('trache', [0.80, 0.78, 0.70]), ('kidney', [0.55, 0.20, 0.18]), ('renal', [0.55, 0.20, 0.18]),
                     ('spleen', [0.45, 0.15, 0.25]), ('pancrea', [0.90, 0.75, 0.50]), ('gall', [0.35, 0.55, 0.25]),
                     ('bile', [0.35, 0.55, 0.25]), ('stomach', [0.85, 0.55, 0.50]), ('colon', [0.80, 0.60, 0.50]),
                     ('intestin', [0.85, 0.60, 0.52]), ('ileum', [0.85, 0.60, 0.52]), ('jejun', [0.85, 0.60, 0.52]),
                     ('bladder', [0.85, 0.75, 0.40]), ('thyroid', [0.70, 0.30, 0.30]), ('tongue', [0.80, 0.40, 0.40]),
                     ('pleura', [0.80, 0.85, 0.90]), ('omentum', [0.95, 0.85, 0.55]), ('periton', [0.85, 0.85, 0.80])]:
            if k in n: return v
        return [0.85, 0.60, 0.55]
    return [0.8, 0.8, 0.8]


def display(name):
    b = re.sub(r"\.(l|r)$", '', name)
    b = b.replace('-curve', '').strip()
    side = 'left' if name.endswith('.l') else 'right' if name.endswith('.r') else ''
    return b, side


bin_ = bytearray(); bufviews = []; accessors = []; gmeshes = []; nodes = []; meta = []


def add_view(arr, target):
    global bin_
    while len(bin_) % 4: bin_ += b'\0'
    off = len(bin_); bin_ += arr.tobytes()
    bufviews.append(dict(buffer=0, byteOffset=off, byteLength=arr.nbytes, target=target))
    return len(bufviews) - 1


tot = 0
for i, x in enumerate(m):
    co, t = weld(x['co'].astype(np.float64), x['tri'].astype(np.int64))
    n = len(t)
    goal = int(min(n, max(min(n, 400), min(30000, n * r))))
    if goal < n * 0.95 and n > 400:
        try:
            co2, t2 = fs.simplify(co.astype(np.float32), t.astype(np.int32), target_reduction=1 - goal / n, agg=6)
            if len(t2) > 8:
                co, t = co2.astype(np.float64), t2
        except Exception as e:
            print('simplify fail', x['name'], e)
    co = co.astype(np.float32); t = np.asarray(t, np.uint32)
    nr = normals(co.astype(np.float64), t.astype(np.int64))
    tot += len(t)
    pv = add_view(co, 34962); nv = add_view(nr, 34962); iv = add_view(t.ravel(), 34963)
    accessors += [dict(bufferView=pv, componentType=5126, count=len(co), type='VEC3', min=co.min(0).tolist(), max=co.max(0).tolist()),
                  dict(bufferView=nv, componentType=5126, count=len(co), type='VEC3'),
                  dict(bufferView=iv, componentType=5125, count=t.size, type='SCALAR')]
    a = len(accessors)
    gmeshes.append(dict(primitives=[dict(attributes=dict(POSITION=a - 3, NORMAL=a - 2), indices=a - 1)]))
    nodes.append(dict(name=f'm{i}', mesh=i))
    b, side = display(x['name'])
    col = color_for(x)
    meta.append(dict(id=f'm{i}', n=b, s=side, y=x['sys'], g=x['groups'][1:] if len(x['groups']) > 1 else x['groups'],
                     c='#%02x%02x%02x' % tuple(int(max(0, min(1, v)) ** (1 / 2.2) * 255) if False else int(max(0, min(1, v)) * 255) for v in col),
                     ctr=((co.min(0) + co.max(0)) / 2).round(4).tolist(), sz=float(np.round(np.linalg.norm(co.max(0) - co.min(0)), 4))))
print('final tris', tot)
gltf = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes,
            meshes=gmeshes, accessors=accessors, bufferViews=bufviews, buffers=[dict(byteLength=len(bin_))])
js = json.dumps(gltf).encode()
while len(js) % 4: js += b' '
while len(bin_) % 4: bin_ += b'\0'
out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_))
out += struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bin_), 0x004E4942) + bin_
open('./raw.glb', 'wb').write(out)
json.dump(meta, open('./meta.json', 'w'), separators=(',', ':'))
print('glb MB', len(out) / 1e6)
