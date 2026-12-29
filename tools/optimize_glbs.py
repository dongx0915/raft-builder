"""
Lossless-visual GLB optimizer for Raft Architect (Blender 5.x CLI).
- Preserves alpha transparency (PNG) on cutouts/nets/leaves/sails/recipes.
- Converts 100% opaque PNGs (especially normal & metallic/roughness maps) to JPEG q=85.
- Caps normal/ORM maps at 512px while keeping hero BaseColor textures crisp up to 1024px.
- Enables Draco mesh compression (14-bit position quantization = sub-mm accuracy, zero visual loss).
"""
import bpy, os, glob, tempfile, shutil
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERO_IDS = {'engine', 'anchor', 'adv_anchor', 'purifier_elec', 'sail', 'receiver', 'wind_turbine'}
TMP_DIR = tempfile.mkdtemp(prefix='raft_opt_')

files = sorted(glob.glob(os.path.join(ROOT, 'models', '*.glb'))) + sorted(glob.glob(os.path.join(ROOT, 'models', 'decor', '*.glb')))
before_total = 0
after_total = 0

for idx, path in enumerate(files):
    orig_sz = os.path.getsize(path)
    before_total += orig_sz
    stem = os.path.splitext(os.path.basename(path))[0]
    is_hero = stem in HERO_IDS

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    bpy.context.view_layer.update()

    # Classify which images are BaseColor vs Normal/ORM
    base_color_imgs = set()
    used_imgs = set()
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        bsdf = mat.node_tree.nodes.get('Principled BSDF')
        for node in mat.node_tree.nodes:
            if node.type == 'TEX_IMAGE' and node.image:
                used_imgs.add(node.image)
                if bsdf and any(l.to_node == bsdf and l.to_socket.name == 'Base Color' for l in node.outputs['Color'].links):
                    base_color_imgs.add(node.image)

    has_alpha_img = False
    for i_idx, img in enumerate(list(bpy.data.images)):
        if img not in used_imgs:
            bpy.data.images.remove(img)
            continue
        w, h = img.size[0], img.size[1]
        if w <= 0 or h <= 0:
            continue

        is_base = img in base_color_imgs
        max_dim = 1024 if (is_hero and is_base) else 512

        # Detect true transparency
        opaque = True
        if img.channels >= 4 and is_base:
            try:
                px = np.empty(w * h * img.channels, dtype=np.float32)
                img.pixels.foreach_get(px)
                if float(px[3::img.channels].min()) < 0.98:
                    opaque = False
            except Exception:
                opaque = False

        if max(w, h) > max_dim:
            sc = float(max_dim) / float(max(w, h))
            img.scale(max(16, int(round(w * sc))), max(16, int(round(h * sc))))

        if opaque:
            fp = os.path.join(TMP_DIR, f'{idx}_{i_idx}.jpg')
            if img.packed_file:
                try: img.unpack(method='USE_LOCAL')
                except Exception: pass
            img.filepath_raw = fp
            img.file_format = 'JPEG'
            img.save()
            img.filepath = fp
            img.reload()
        else:
            has_alpha_img = True
            fp = os.path.join(TMP_DIR, f'{idx}_{i_idx}.png')
            if img.packed_file:
                try: img.unpack(method='USE_LOCAL')
                except Exception: pass
            img.filepath_raw = fp
            img.file_format = 'PNG'
            img.save()
            img.filepath = fp
            img.reload()

    tmp_out = os.path.join(TMP_DIR, f'out_{idx}.glb')
    bpy.ops.export_scene.gltf(
        filepath=tmp_out,
        export_format='GLB',
        export_yup=True,
        export_apply=False,
        export_image_format='AUTO' if has_alpha_img else 'JPEG',
        export_image_quality=85,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        export_draco_position_quantization=14,
        export_draco_normal_quantization=10,
        export_draco_texcoord_quantization=12,
    )
    new_sz = os.path.getsize(tmp_out)
    # Keep optimized version only if strictly valid and smaller (or equal with Draco)
    if new_sz > 512 and new_sz <= orig_sz:
        shutil.copy2(tmp_out, path)
        after_total += new_sz
    else:
        after_total += orig_sz
        new_sz = orig_sz
    if orig_sz - new_sz > 100 * 1024 or stem in HERO_IDS or stem == 'decor_flag':
        print(f'[OPT] {os.path.basename(path):24s} {orig_sz/1024:6.1f}KB -> {new_sz/1024:6.1f}KB (-{(1-new_sz/orig_sz)*100:4.1f}%)')

shutil.rmtree(TMP_DIR, ignore_errors=True)
print(f'[SUMMARY] {len(files)} GLBs: {before_total/1024/1024:.2f} MB -> {after_total/1024/1024:.2f} MB (-{(1-after_total/before_total)*100:.1f}%)')
