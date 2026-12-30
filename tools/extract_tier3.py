"""
Extracts official vanilla Raft Tier 3 (Solid Wood / 단단한 나무) 3D models from AssetRipper export
into models/tier3/<id>.glb with Draco 14-bit compression + crisp 512px textures.
100% authentic vanilla Raft Final Chapter (1.0) in-game models — ZERO non-vanilla fake blocks!
"""
import bpy, os, re, json, tempfile, shutil
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP = json.load(open(os.path.join(ROOT, 'model_map.json'), encoding='utf-8'))
PREFAB_DIR = MAP['sourceRoot']
ASSETS_DIR = os.path.dirname(PREFAB_DIR)
MESH_DIR = os.path.join(ASSETS_DIR, 'Mesh')
TEX_DIR = os.path.join(ASSETS_DIR, 'Texture2D')
OUT_DIR = os.path.join(ROOT, 'models', 'tier3')
os.makedirs(OUT_DIR, exist_ok=True)
TMP_DIR = tempfile.mkdtemp(prefix='raft_t3_')

DROP_RE = re.compile(r'collider|gizmo|splash|smoke|spark|fmod|_lod[1-9]|lod[1-9]$|shadowcaster|placeholder|ghost', re.I)

TIER3_MAP = {
    'foundation':     {'prefab': 'Block_Foundation_Tier3'},
    'tri_foundation': {'prefab': 'Block_Foundation_Triangular_Tier3'},
    'reinforced':     {'prefab': 'Block_Foundation_Tier3', 'overlayArmor': True},
    'floor':          {'prefab': 'Block_Floor_Tier3'},
    'tri_floor':      {'prefab': 'Block_Floor_Triangular_Tier3'},
    'half_floor':     {'prefab': 'Block_HalfFloor_Tier3'},
    'wall':           {'prefab': 'Block_Wall_Tier3'},
    'half_wall':      {'prefab': 'Block_Wall_Tier3_Half'},
    'window':         {'prefab': 'Block_Wall_Window_Tier3'},
    'half_window':    {'prefab': 'Block_Wall_Window_Tier3_Half'},
    'door':           {'prefab': 'Block_Wall_Door_Tier3'},
    'railing':        {'prefab': 'Block_Wall_Fence_Tier3'},
    'slope_wall':     {'prefab': 'Block_Wall_Slope_Tier3'},
    'pillar':         {'prefab': 'Block_Pillar_Tier3'},
    'half_pillar':    {'prefab': 'Block_Pillar_Tier3_Half'},
    'horiz_pillar':   {'prefab': 'Block_HorizontalPillar_Tier3'},
    'stair':          {'prefab': 'Block_Stair_Tier3'},
    'half_stair':     {'prefab': 'Block_Stair_Tier3_Half'},
    'ladder':         {'prefab': 'Block_Ladder_Tier3'},
    'roof':           {'prefab': 'Block_Roof_Tier3_Straight'},
    'roof_corner':    {'prefab': 'Block_Roof_Tier3_Corner'},
    'roof_pyramid':   {'prefab': 'Block_Roof_Tier3_Pyramid'},
}

def index_dir(d, ext):
    idx = {}
    for dp, _, fs in os.walk(d):
        for f in fs:
            if f.lower().endswith(ext):
                b = f[:-len(ext)]
                if re.search(r'_\d+$', b) and b.rsplit('_', 1)[0] + ext in fs:
                    continue
                idx.setdefault(b, os.path.join(dp, f))
    return idx

PREFABS = index_dir(PREFAB_DIR, '.glb')
MESHES = index_dir(MESH_DIR, '.glb')
TEXTURES = index_dir(TEX_DIR, '.png')

def build_tex_material(prefix):
    mat = bpy.data.materials.new(name=prefix)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    alb = TEXTURES.get(prefix + '_AlbedoTransparency') or TEXTURES.get(prefix)
    if alb:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(alb)
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    nrm = TEXTURES.get(prefix + '_Normal')
    if nrm:
        ntex = nt.nodes.new('ShaderNodeTexImage')
        ntex.image = bpy.data.images.load(nrm)
        ntex.image.colorspace_settings.name = 'Non-Color'
        nmap = nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(ntex.outputs['Color'], nmap.inputs['Color'])
        nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    if 'Roughness' in bsdf.inputs:
        bsdf.inputs['Roughness'].default_value = 0.72
    return mat

# Copy exact baseline manifest calibration from regular wooden models for seamless 1:1 drop-in swap!
base_manifest = json.load(open(os.path.join(ROOT, 'models', 'manifest.json'), encoding='utf-8')).get('models', {})
t3_manifest = {}

for idx, (cid, cfg) in enumerate(TIER3_MAP.items()):
    src = PREFABS.get(cfg['prefab'])
    if not src:
        print(f'[MISS] {cid}: {cfg["prefab"]}')
        continue

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)
    bpy.context.view_layer.update()

    if cfg.get('overlayArmor') and 'FoundationArmor' in MESHES:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=MESHES['FoundationArmor'])
        bpy.context.view_layer.update()
        mat = build_tex_material('FoundationArmor')
        for o in set(bpy.data.objects) - before:
            if o.type == 'MESH':
                o.data.materials.clear()
                o.data.materials.append(mat)

    # Drop colliders/LODs/gizmos
    for o in list(bpy.data.objects):
        if DROP_RE.search(o.name):
            bpy.data.objects.remove(o, do_unlink=True)

    # Keep only meshes, bake transforms cleanly
    bpy.ops.object.select_all(action='DESELECT')
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.data and len(o.data.polygons) > 0]
    if not meshes:
        print(f'[EMPTY] {cid}')
        continue

    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Remove non-mesh empties/armatures
    for o in list(bpy.data.objects):
        if o.type != 'MESH':
            bpy.data.objects.remove(o, do_unlink=True)

    # Join meshes cleanly
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    if len(meshes) > 1:
        bpy.ops.object.select_all(action='DESELECT')
        for o in meshes: o.select_set(True)
        bpy.context.view_layer.objects.active = meshes[0]
        bpy.ops.object.join()

    obj = [o for o in bpy.data.objects if o.type == 'MESH'][0]
    # Decimate if bloated > 900 tris (e.g., Tier3 stair/fence)
    tris = sum(max(1, len(p.vertices) - 2) for p in obj.data.polygons)
    if tris > 950:
        mod = obj.modifiers.new('Dec', 'DECIMATE')
        mod.ratio = max(0.16, 750.0 / tris)
        mod.use_collapse_triangulate = True
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)

    # Downscale images to <= 512px JPEG q=85 (keep PNG only if real transparency)
    has_alpha = False
    for i_idx, img in enumerate(list(bpy.data.images)):
        w, h = img.size[0], img.size[1]
        if w <= 0 or h <= 0: continue
        if max(w, h) > 512:
            sc = 512.0 / float(max(w, h))
            img.scale(max(16, int(round(w * sc))), max(16, int(round(h * sc))))
        w, h = img.size[0], img.size[1]
        opaque = True
        if img.channels >= 4:
            try:
                px = np.empty(w * h * img.channels, dtype=np.float32)
                img.pixels.foreach_get(px)
                if float(px[3::img.channels].min()) < 0.96:
                    opaque = False
            except Exception:
                opaque = True
        ext = 'jpg' if opaque else 'png'
        if not opaque: has_alpha = True
        fp = os.path.join(TMP_DIR, f't3_{idx}_{i_idx}.{ext}')
        if img.packed_file:
            try: img.unpack(method='USE_LOCAL')
            except Exception: pass
        img.filepath_raw = fp
        img.file_format = 'JPEG' if opaque else 'PNG'
        img.save()
        img.filepath = fp
        img.reload()

    # Compute world bbox for alignment verification
    pts = [obj.matrix_world @ v.co for v in obj.data.vertices]
    mn = [min(p[i] for p in pts) for i in range(3)]
    mx = [max(p[i] for p in pts) for i in range(3)]

    out_path = os.path.join(OUT_DIR, f'{cid}.glb')
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format='GLB',
        export_yup=True,
        export_apply=False,
        export_image_format='AUTO' if has_alpha else 'JPEG',
        export_image_quality=85,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        export_draco_position_quantization=14,
        export_draco_normal_quantization=10,
        export_draco_texcoord_quantization=12,
    )
    new_tris = sum(max(1, len(p.vertices) - 2) for p in obj.data.polygons)
    bm = dict(base_manifest.get(cid, {'autoFit': False, 'scale': 0.6667, 'rotY': 0, 'cx': 0, 'cz': 0, 'offsetX': 0, 'offsetY': 0, 'offsetZ': 0}))
    bm['file'] = f'./models/tier3/{cid}.glb'
    t3_manifest[cid] = bm
    print(f'[T3] {cid:14s} <- {cfg["prefab"]:32s} tris={new_tris:4d} sz={os.path.getsize(out_path)/1024:5.1f}KB  bbox=({mx[0]-mn[0]:.2f}x{mx[1]-mn[1]:.2f}x{mx[2]-mn[2]:.2f})')

with open(os.path.join(OUT_DIR, 'manifest.json'), 'w', encoding='utf-8') as fp:
    json.dump({'models': t3_manifest}, fp, indent=2)

shutil.rmtree(TMP_DIR, ignore_errors=True)
print(f'[DONE] Extracted {len(t3_manifest)} official vanilla Raft Tier3 (Solid Wood) GLBs!')
