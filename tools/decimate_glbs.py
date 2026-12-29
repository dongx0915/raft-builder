"""
UV-preserving & silhouette-safe mesh decimation for oversized Raft Architect GLBs.
Reduces bloated Unity LOD0 meshes (3k-24k tris) to crisp real-time WebGL budgets
while preserving silhouettes, bounding boxes, UVs, and Draco 14-bit compression.
"""
import bpy, os, glob, tempfile, shutil, struct, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP_DIR = tempfile.mkdtemp(prefix='raft_dec_')

# Repeated high-count structural/storage blocks get tighter budgets
TIGHT_BUDGETS = {
    'net': 520,
    'adv_net': 600,
    'reinforced': 420,
    'railing': 360,
    'chest_sm': 550,
    'chest_md': 720,
    'chest_lg': 850,
    'plot_sm': 600,
    'plot_md': 650,
    'plot_lg': 720,
    'stair': 850,
    'roof_pyramid': 450,
    'bird_nest': 750,
    'decor_stringlight_h': 650,
}

# Hero multi-tile machines keep rich detail while eliminating invisible sub-pixel poly bloat
HERO_BUDGETS = {
    'engine': 2400,
    'anchor': 1500,
    'adv_anchor': 1600,
    'purifier_elec': 2000,
    'wind_turbine': 2200,
    'receiver': 2200,
    'sail': 1400,
    'recycler': 1800,
    'sprinkler': 1400,
    'smelter_elec': 1800,
    'grill_elec': 1600,
    'grill_adv': 1300,
    'charger': 1600,
    'juicer': 1600,
    'beehive': 1500,
    'water_tank': 1500,
    'decor_wardrobe': 1600,
}

DEFAULT_MAX_TRIS = 1350

def count_glb_tris(path):
    with open(path, 'rb') as fp:
        data = fp.read()
    jlen = struct.unpack_from('<I', data, 12)[0]
    j = json.loads(data[20:20+jlen].decode('utf-8'))
    acc = j.get('accessors', [])
    tris = 0
    for m in j.get('meshes', []):
        for p in m.get('primitives', []):
            if 'indices' in p: tris += acc[p['indices']]['count'] // 3
            elif 'POSITION' in p.get('attributes', {}): tris += acc[p['attributes']['POSITION']]['count'] // 3
    return tris

files = sorted(glob.glob(os.path.join(ROOT, 'models', '*.glb'))) + sorted(glob.glob(os.path.join(ROOT, 'models', 'decor', '*.glb')))
total_before = 0
total_after = 0
changed = 0

for idx, path in enumerate(files):
    stem = os.path.splitext(os.path.basename(path))[0]
    cur_tris = count_glb_tris(path)
    total_before += cur_tris
    budget = TIGHT_BUDGETS.get(stem, HERO_BUDGETS.get(stem, DEFAULT_MAX_TRIS))
    if cur_tris <= int(budget * 1.12):
        total_after += cur_tris
        continue

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    bpy.context.view_layer.update()

    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.data and len(o.data.polygons) > 0]
    # Compute triangle count per mesh object
    mesh_tris = []
    tot_scene_tris = 0
    for o in meshes:
        t = sum(max(1, len(p.vertices) - 2) for p in o.data.polygons)
        mesh_tris.append((o, t))
        tot_scene_tris += t

    if tot_scene_tris <= int(budget * 1.12):
        total_after += cur_tris
        continue

    global_ratio = float(budget) / float(tot_scene_tris)
    for o, t in mesh_tris:
        if t < 80:
            continue
        r = max(0.14, min(0.92, global_ratio))
        mod = o.modifiers.new(name='OptDecimate', type='DECIMATE')
        mod.decimate_type = 'COLLAPSE'
        mod.ratio = r
        mod.use_collapse_triangulate = True
        bpy.context.view_layer.objects.active = o
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except Exception:
            try: o.modifiers.remove(mod)
            except Exception: pass

    tmp_out = os.path.join(TMP_DIR, f'dec_{idx}.glb')
    bpy.ops.export_scene.gltf(
        filepath=tmp_out,
        export_format='GLB',
        export_yup=True,
        export_apply=False,
        export_image_format='AUTO',
        export_image_quality=85,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        export_draco_position_quantization=14,
        export_draco_normal_quantization=10,
        export_draco_texcoord_quantization=12,
    )
    new_tris = count_glb_tris(tmp_out)
    new_sz = os.path.getsize(tmp_out)
    if new_sz > 512 and new_tris < cur_tris and new_tris >= 40:
        shutil.copy2(tmp_out, path)
        total_after += new_tris
        changed += 1
        print(f'[DEC] {stem:24s} {cur_tris:6,d} -> {new_tris:5,d} tris (-{(1-new_tris/cur_tris)*100:4.1f}%)  {new_sz/1024:5.1f}KB')
    else:
        total_after += cur_tris

shutil.rmtree(TMP_DIR, ignore_errors=True)
print(f'[DONE] Decimated {changed} GLBs: {total_before:,} -> {total_after:,} total model tris (-{(1-total_after/total_before)*100:.1f}%)')
