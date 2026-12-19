import bpy, re, json, struct, sys
import numpy as np

bpy.ops.wm.open_mainfile(filepath='Z-Anatomy/Startup.blend')
SYS = {
    '1': 'Skeletal', '3': 'Joints & Ligaments', '4': 'Muscular', '5': 'Cardiovascular',
    '6': 'Lymphatic', '7': 'Nervous & Sense organs', '8': 'Visceral organs',
}
SKIP = re.compile(r"(\.(j|i|t|g|s|st|ol|or|el|er|e\d?[lr]|o\d?[lr]))$|'|-profile|^\(.*\)\.?[a-z]*$")

dg = bpy.context.evaluated_depsgraph_get()
conv = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], dtype=np.float64)  # z-up -> y-up


def base_color(o):
    for s in o.material_slots:
        m = s.material
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    return list(n.inputs['Base Color'].default_value)[:3]
                if n.type == 'RGB':
                    return list(n.outputs[0].default_value)[:3]
        if m:
            return list(m.diffuse_color)[:3]
    return None


def groups(o):
    path = []
    p = o.parent
    while p:
        nm = re.sub(r"\.(g|j|t|l|r)$", '', p.name)
        if p.type == 'FONT' or p.name.endswith('.g'):
            path.append(nm)
        p = p.parent
    return path[::-1]


def top_sys(o):
    for c in o.users_collection:
        # walk up to top collection
        for top in bpy.context.scene.collection.children:
            if top.name[0] in SYS and (c == top or c.name in [x.name for x in top.children_recursive]):
                return SYS[top.name[0]]
    return None


meshes = []
seen = set()
for top in bpy.context.scene.collection.children:
    if top.name[0] not in SYS:
        continue
    for o in top.all_objects:
        if o.name in seen or o.type not in ('MESH', 'CURVE'):
            continue
        seen.add(o.name)
        if SKIP.search(o.name):
            continue
        sysname = SYS[top.name[0]]
        ev = o.evaluated_get(dg)
        try:
            me = ev.to_mesh()
        except Exception:
            continue
        if me is None or len(me.polygons) == 0:
            ev.to_mesh_clear()
            continue
        me.calc_loop_triangles()
        nv = len(me.vertices)
        co = np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3).astype(np.float64)
        M = np.array(o.matrix_world)
        co = co @ M[:3, :3].T + M[:3, 3]
        co = co @ conv.T
        nt = len(me.loop_triangles)
        tri = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get('vertices', tri)
        ev.to_mesh_clear()
        meshes.append(dict(name=o.name, sys=sysname, co=co.astype(np.float32), tri=tri.astype(np.uint32),
                           color=base_color(o), groups=groups(o)))
        if len(meshes) % 500 == 0:
            print('meshes', len(meshes), file=sys.stderr)

print('count', len(meshes), 'tris', sum(len(m['tri']) // 3 for m in meshes), file=sys.stderr)
np.save('./raw_meshes.npy', np.array(meshes, dtype=object), allow_pickle=True)

# definitions
defs = {}
for t in bpy.data.texts:
    s = t.as_string().strip()
    if len(s) > 40:
        defs[t.name] = s
json.dump(defs, open('./defs_full.json', 'w'))
print('defs', len(defs), file=sys.stderr)
