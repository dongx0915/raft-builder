"""
Raft prefab GLB -> cleaned web GLB (one per item_id)

Usage:
  blender -b --factory-startup -P tools/blender_process.py -- [--ids engine,sail] [--maxtex 512] [--priority 2]

Steps per item:
  1. Import prefab GLB (Assets/PrefabHierarchyObject/<prefab>.glb)
  2. Prune runtime-hidden subtrees (food/ore cooking slots, fire billboards, duplicate modelV2 batteries, etc.)
  3. Fill skinned meshes AssetRipper left empty (Assets/Mesh/<name>.glb), update view_layer so parent transforms apply,
     and bind their real prefab material (or Assets/Texture2D/<prefix>_AlbedoTransparency.png)
  4. Add any overlayMeshes (e.g. FoundationArmor for reinforced foundation) with their Texture2D PBR material
  5. Flatten hierarchy (bake world transforms), delete armatures/empties/colliders/fx
  6. Join into one mesh, remove unused material slots, keep native Raft scale & pivot (1 tile = 1.5 units)
  7. Downscale used textures (<= maxtex; hero multi-tile machines allow 1024), opaque -> JPEG q=82
  8. Export GLB (+Y up) to models/<item_id>.glb and write tools/model_report.json
"""
import bpy, sys, os, re, json, traceback, tempfile, shutil
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default

MAP = json.load(open(os.path.join(ROOT, 'model_map.json'), encoding='utf-8'))
PREFAB_DIR = MAP['sourceRoot']
ASSETS_DIR = os.path.dirname(PREFAB_DIR)
MESH_DIR = os.path.join(ASSETS_DIR, 'Mesh')
TEX_DIR = os.path.join(ASSETS_DIR, 'Texture2D')
OUT_DIR = arg('--out', os.path.join(ROOT, 'models'))
MAXTEX = int(arg('--maxtex', '512'))
HERO_MAXTEX = int(arg('--herotex', '1024'))
MAXPRI = int(arg('--priority', '2'))
IDS = [s for s in (arg('--ids', '') or '').split(',') if s]
REPORT = os.path.join(ROOT, 'tools', 'model_report.json')
TMP_DIR = tempfile.mkdtemp(prefix='raft_tex_')

DROP_RE = re.compile(r'collider|gizmo|splash|smoke|spark|fmod|_lod[1-9]|lod[1-9]$|shadowcaster|placeholder|ghost', re.I)
PRUNE_TREE_RE = re.compile(
    r'cookingslot|cookingpot_slot|itemobjectenabler|fire_v2|fireparticles|firebillboard|modelv2|cookingpot_goo|juicer_goo|^_?cookedfood$|^rawfood$|^raw$',
    re.I
)
RIG_RE = re.compile(r'(?:^|_)(armature|rig)(?:$|[._\s])', re.I)
SUFFIX_RE = re.compile(r'\.\d{3}$')
HERO_IDS = {'engine', 'anchor', 'adv_anchor', 'purifier_elec', 'sail', 'receiver', 'wind_turbine'}

def index_dir(d, ext='.glb'):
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

def base(name):
    return SUFFIX_RE.sub('', name)

def import_glb(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o not in before]

def is_rig(o):
    return o.type == 'ARMATURE' or bool(RIG_RE.search(base(o.name)))

def delete_subtree(obj_name, removed):
    obj = bpy.data.objects.get(obj_name)
    if obj is None:
        return
    for cname in [c.name for c in obj.children]:
        delete_subtree(cname, removed)
    obj = bpy.data.objects.get(obj_name)
    if obj is not None:
        if obj.type == 'MESH':
            removed.append(obj.name)
        bpy.data.objects.remove(obj, do_unlink=True)

def prune_subtrees(entry, log):
    extra = [re.compile(x, re.I) for x in entry.get('prune', [])]
    target_names = [o.name for o in bpy.data.objects
                    if PRUNE_TREE_RE.search(base(o.name)) or any(r.search(base(o.name)) for r in extra)]
    for name in target_names:
        delete_subtree(name, log['pruned'])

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

def find_material(mesh_name, explicit_name=None):
    candidates = [explicit_name] if explicit_name else []
    candidates += [mesh_name, mesh_name.split('_')[0]]
    existing = {base(m.name).lower(): m for m in bpy.data.materials if base(m.name) != 'DefaultMaterial'}
    for c in candidates:
        if not c:
            continue
        if c.lower() in existing:
            return existing[c.lower()]
    for c in candidates:
        if not c:
            continue
        if (c + '_AlbedoTransparency') in TEXTURES or c in TEXTURES:
            return build_tex_material(c)
    return None

def bind_material(objs, mat):
    if not mat:
        return
    for o in objs:
        if o.type == 'MESH':
            o.data.materials.clear()
            o.data.materials.append(mat)

def fill_skinned(entry, log):
    force = set(entry.get('addMeshes', []))
    skip = set(entry.get('skipFill', []))
    mat_map = entry.get('fillMaterials', {})
    for e in [o for o in list(bpy.data.objects) if o.type == 'EMPTY' and not o.children]:
        n = base(e.name)
        if n in skip or n not in MESHES or DROP_RE.search(n):
            continue
        siblings = [s for s in (e.parent.children if e.parent else []) if s != e]
        if n not in force and not any(is_rig(s) for s in siblings):
            log['fillCandidatesSkipped'].append(n)
            continue
        mat = find_material(n, mat_map.get(n))
        new = import_glb(MESHES[n])
        for o in new:
            if o.parent is None:
                o.parent = e
                o.matrix_parent_inverse.identity()
        bind_material(new, mat)
        log['filled'].append(f"{n}->{mat.name if mat else 'NONE'}")
    bpy.context.view_layer.update()

def add_overlays(entry, log):
    for ov in entry.get('overlayMeshes', []):
        mn = ov['mesh']
        if mn not in MESHES:
            continue
        mat = find_material(mn, ov.get('texPrefix', mn))
        new = import_glb(MESHES[mn])
        bind_material(new, mat)
        log['filled'].append(f"overlay:{mn}->{mat.name if mat else 'NONE'}")
    bpy.context.view_layer.update()

def flatten_and_clean(entry, log):
    extra = [re.compile(x, re.I) for x in entry.get('exclude', [])]
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    mats = {o: o.matrix_world.copy() for o in meshes}
    for o in meshes:
        for m in list(o.modifiers):
            if m.type == 'ARMATURE':
                o.modifiers.remove(m)
        o.parent = None
        o.matrix_world = mats[o]
    for o in list(bpy.data.objects):
        drop = o.type != 'MESH' or DROP_RE.search(o.name) or any(r.search(o.name) for r in extra)
        if o.type == 'MESH' and drop:
            log['dropped'].append(o.name)
        if drop:
            bpy.data.objects.remove(o, do_unlink=True)

def join_all():
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    if not meshes:
        return None
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        if o.data.shape_keys:
            o.shape_key_clear()
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.material_slot_remove_unused()
    # Strip Unity paint/wind vertex colors (which turn black in glTF) & redundant UV channels (UV1..UV7)
    while len(obj.data.color_attributes) > 0:
        obj.data.color_attributes.remove(obj.data.color_attributes[0])
    while len(obj.data.uv_layers) > 1:
        obj.data.uv_layers.remove(obj.data.uv_layers[-1])
    return obj

def bbox(obj):
    v = np.empty(len(obj.data.vertices) * 3, dtype=np.float32)
    obj.data.vertices.foreach_get('co', v)
    v = v.reshape(-1, 3)
    mn, mx = v.min(0), v.max(0)
    # Blender Z-up -> glTF Y-up: (x, y, z) -> (x, z, -y)
    return {'min': [round(float(mn[0]), 3), round(float(mn[2]), 3), round(float(-mx[1]), 3)],
            'max': [round(float(mx[0]), 3), round(float(mx[2]), 3), round(float(-mn[1]), 3)],
            'verts': int(len(v)), 'tris': int(sum(len(p.vertices) - 2 for p in obj.data.polygons))}

def process_images(obj, maxtex, log):
    used_mats = {m for m in obj.data.materials if m is not None}
    for m in list(bpy.data.materials):
        if m not in used_mats:
            bpy.data.materials.remove(m, do_unlink=True)
    for m in used_mats:
        if m.use_nodes:
            bsdf = m.node_tree.nodes.get('Principled BSDF')
            if bsdf:
                met = bsdf.inputs.get('Metallic')
                if met and not met.links and met.default_value >= 0.9:
                    met.default_value = 0.08
                rgh = bsdf.inputs.get('Roughness')
                if rgh and not rgh.links and rgh.default_value >= 0.95:
                    rgh.default_value = 0.72
    used_imgs = set()
    for m in used_mats:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image:
                    used_imgs.add(n.image)
    for img in list(bpy.data.images):
        if img not in used_imgs:
            bpy.data.images.remove(img, do_unlink=True)
    for img in used_imgs:
        w, h = img.size
        if w == 0:
            continue
        if max(w, h) > maxtex:
            f = maxtex / max(w, h)
            img.scale(max(1, int(w * f)), max(1, int(h * f)))
        px = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        opaque = img.channels < 4 or float(px[3::4].min()) > 0.99
        fmt, ext = ('JPEG', '.jpg') if opaque else ('PNG', '.png')
        tmp = os.path.join(TMP_DIR, f'{len(os.listdir(TMP_DIR))}_{re.sub(r"[^A-Za-z0-9_]", "_", img.name)}{ext}')
        scene = bpy.context.scene
        scene.render.image_settings.file_format = fmt
        if fmt == 'JPEG':
            scene.render.image_settings.quality = 82
            scene.render.image_settings.color_mode = 'RGB'
        else:
            scene.render.image_settings.color_mode = 'RGBA'
            scene.render.image_settings.compression = 100
        img.save_render(tmp, scene=scene)
        if img.packed_file:
            img.unpack(method='REMOVE')
        img.source = 'FILE'
        img.filepath = tmp
        img.reload()
        log['images'].append(f"{img.name} {w}x{h}->{img.size[0]}x{img.size[1]} {fmt} {os.path.getsize(tmp)//1024}KB")

def export(path):
    kw = dict(filepath=path, export_format='GLB', export_yup=True, export_apply=True,
              export_image_format='AUTO', export_jpeg_quality=82, export_animations=False,
              export_skins=False, export_morph=False, export_cameras=False, export_lights=False,
              use_selection=False)
    try:
        bpy.ops.export_scene.gltf(**kw)
    except TypeError:
        for k in ('export_jpeg_quality', 'export_cameras', 'export_lights'):
            kw.pop(k, None)
        bpy.ops.export_scene.gltf(**kw)

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    report = json.load(open(REPORT, encoding='utf-8')) if os.path.exists(REPORT) else {}
    try:
        for item_id, entry in MAP['items'].items():
            if IDS and item_id not in IDS:
                continue
            if not IDS and entry.get('priority', 2) > MAXPRI:
                continue
            log = {'prefab': entry['prefab'], 'filled': [], 'fillCandidatesSkipped': [], 'pruned': [], 'dropped': [], 'images': []}
            try:
                src = PREFABS.get(entry['prefab'])
                if not src:
                    raise RuntimeError('prefab GLB not found')
                bpy.ops.wm.read_factory_settings(use_empty=True)
                import_glb(src)
                prune_subtrees(entry, log)
                fill_skinned(entry, log)
                add_overlays(entry, log)
                flatten_and_clean(entry, log)
                obj = join_all()
                if obj is None:
                    raise RuntimeError('no mesh left after cleanup')
                obj.name = item_id
                log['bbox'] = bbox(obj)
                mt = HERO_MAXTEX if item_id in HERO_IDS else MAXTEX
                process_images(obj, mt, log)
                out = os.path.join(OUT_DIR, item_id + '.glb')
                export(out)
                log['sizeKB'] = round(os.path.getsize(out) / 1024)
                log['ok'] = True
            except Exception as ex:
                log['ok'] = False
                log['error'] = f'{ex}\n{traceback.format_exc()[-600:]}'
            report[item_id] = log
            print(f"[{'OK' if log['ok'] else 'FAIL'}] {item_id}: {log.get('sizeKB', '-')}KB tris={log.get('bbox',{}).get('tris','-')} pruned={len(log['pruned'])} filled={log['filled']} min={log.get('bbox',{}).get('min')} max={log.get('bbox',{}).get('max')} err={log.get('error', '')[:160]}", flush=True)
        json.dump(report, open(REPORT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    finally:
        shutil.rmtree(TMP_DIR, ignore_errors=True)

main()
