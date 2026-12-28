"""Export model/castle.blend to web/castle.glb for the Three.js browser viewer (owner: Gemini).

Usage:
  blender -b --factory-startup --python-exit-code 1 -P model/export_web.py

Opens model/castle.blend strictly read-only via libraries.load (never saves or modifies it),
evaluates all modifiers verbatim (zero shape simplification), extracts exact evaluated corner
normals (preserving custom split normals from bevel modifiers and smooth-shaded walls with
sharp edges, with zero cross-object normal bleeding), maps materials to plain PBR Base Color +
Roughness from materials.SPEC (plus derived Wash_* paving tints), culls only sealed face-down
paving undersides, chunks large material groups into <= 65k-vertex primitives (16-bit indices),
and writes an uncompressed glTF binary (web/castle.glb).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WEB_DIR = os.path.join(ROOT, 'web')
BLEND_PATH = os.path.join(HERE, 'castle.blend')
GLB_PATH = os.path.join(WEB_DIR, 'castle.glb')

sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import bpy
import numpy as np
from materials import SPEC

WASH_MATS = {'STREAK_ORANGE', 'STREAK_RED', 'STREAK_ROSE', 'Wash_ORANGE', 'Wash_RED', 'Wash_ROSE'}
PAVING_SLAB_MATS = {'STONE_YELLOW', 'STONE_PINK', 'STONE_MAROON', 'GROUT'}


def resolve_material_spec(orig_mat):
    """Return (canonical_name, linear_rgb, roughness) from SPEC or derived diffuse_color."""
    if orig_mat is None:
        rgb, rough, _, _ = SPEC['WALL']
        return 'WALL', rgb, rough

    raw_name = orig_mat.name
    base_name = raw_name.split('.')[0]
    if raw_name in SPEC:
        rgb, rough, _, _ = SPEC[raw_name]
        return raw_name, rgb, rough
    if base_name in SPEC:
        rgb, rough, _, _ = SPEC[base_name]
        return base_name, rgb, rough

    rgb = tuple(float(c) for c in orig_mat.diffuse_color[:3])
    rough = 0.40
    nt = getattr(orig_mat, 'node_tree', None)
    if nt is not None:
        bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf and 'Roughness' in bsdf.inputs:
            rough = float(bsdf.inputs['Roughness'].default_value)
    return base_name, rgb, rough


def make_clean_pbr_material(name, rgb, rough):
    """Create a glTF-compatible Principled BSDF material with no procedural nodes."""
    m = bpy.data.materials.new('__web__' + name)
    if m.node_tree is None:
        m.use_nodes = True
    m.diffuse_color = (*rgb, 1.0)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (*rgb, 1.0)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = 0.0
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    return m


def emit_material_chunk(scene, name, tri_pos, tri_nrm, clean_mat):
    """Create a mesh with exact custom per-vertex split normals deduplicated by (pos, normal)."""
    n_tris = tri_pos.shape[0]
    flat_pos = tri_pos.reshape(-1, 3)
    flat_nrm = tri_nrm.reshape(-1, 3)

    # Quantized key so corners share a glTF vertex iff BOTH 3D position and normal match closely
    q_pos = np.rint(flat_pos * 1e5).astype(np.int64)
    q_nrm = np.rint(flat_nrm * 2e3).astype(np.int64)
    keys = np.hstack((q_pos, q_nrm))
    key_view = np.ascontiguousarray(keys).view(
        np.dtype((np.void, keys.dtype.itemsize * keys.shape[1]))
    ).ravel()

    _, first_idx, inverse = np.unique(key_view, return_index=True, return_inverse=True)
    tris = inverse.reshape(n_tris, 3)

    # Filter out degenerate triangles and duplicate faces (same 3 vertex indices)
    valid = (tris[:, 0] != tris[:, 1]) & (tris[:, 1] != tris[:, 2]) & (tris[:, 2] != tris[:, 0])
    tris = tris[valid]
    if len(tris) == 0:
        return None, 0, 0
    _, uniq_tri_idx = np.unique(np.sort(tris, axis=1), axis=0, return_index=True)
    tris = tris[np.sort(uniq_tri_idx)]

    uniq_pos = flat_pos[first_idx]
    uniq_nrm = flat_nrm[first_idx]
    norms = np.linalg.norm(uniq_nrm, axis=1, keepdims=True)
    uniq_nrm = np.where(norms > 1e-8, uniq_nrm / np.maximum(norms, 1e-8), np.array([[0.0, 0.0, 1.0]], dtype=np.float32))

    me = bpy.data.meshes.new(name)
    me.from_pydata(uniq_pos.tolist(), [], tris.tolist())
    me.validate(verbose=False)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.normals_split_custom_set_from_vertices(uniq_nrm[:len(me.vertices)].tolist())
    me.materials.append(clean_mat)
    me.update()

    obj = bpy.data.objects.new(name, me)
    scene.collection.objects.link(obj)
    return obj, len(me.polygons), len(me.vertices)


def export_castle_glb():
    if not os.path.exists(BLEND_PATH):
        raise FileNotFoundError(f'Missing {BLEND_PATH}')
    os.makedirs(WEB_DIR, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    # Strictly read-only load of Castle collection from castle.blend
    with bpy.data.libraries.load(BLEND_PATH, link=False) as (src, dst):
        if 'Castle' in src.collections:
            dst.collections = ['Castle']
        else:
            dst.objects = list(src.objects)

    if getattr(dst, 'collections', None) and dst.collections[0] is not None:
        castle_col = dst.collections[0]
        scene.collection.children.link(castle_col)
        source_objects = [o for o in castle_col.all_objects if o.type == 'MESH']
    else:
        source_objects = []
        for o in dst.objects:
            if o is not None:
                scene.collection.objects.link(o)
                if o.type == 'MESH':
                    source_objects.append(o)

    if not source_objects:
        raise RuntimeError('No mesh objects found in castle.blend')

    dg = bpy.context.evaluated_depsgraph_get()

    buckets_pos = {}   # cname -> list of (K, 3, 3) float32 arrays
    buckets_nrm = {}   # cname -> list of (K, 3, 3) float32 arrays
    mat_specs = {}     # cname -> (rgb, rough)

    for obj in source_objects:
        eval_obj = obj.evaluated_get(dg)
        me = eval_obj.to_mesh(preserve_all_data_layers=True, depsgraph=dg)
        me.calc_loop_triangles()
        n_tris = len(me.loop_triangles)
        if n_tris == 0:
            eval_obj.to_mesh_clear()
            continue

        n_verts = len(me.vertices)
        n_loops = len(me.loops)
        n_polys = len(me.polygons)

        co = np.empty(n_verts * 3, dtype=np.float32)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)

        cn = np.empty(n_loops * 3, dtype=np.float32)
        me.corner_normals.foreach_get('vector', cn)
        cn = cn.reshape(-1, 3)

        tri_verts = np.empty(n_tris * 3, dtype=np.int32)
        me.loop_triangles.foreach_get('vertices', tri_verts)
        tri_verts = tri_verts.reshape(-1, 3)

        tri_loops = np.empty(n_tris * 3, dtype=np.int32)
        me.loop_triangles.foreach_get('loops', tri_loops)
        tri_loops = tri_loops.reshape(-1, 3)

        tri_polys = np.empty(n_tris, dtype=np.int32)
        me.loop_triangles.foreach_get('polygon_index', tri_polys)

        poly_mats = np.empty(n_polys, dtype=np.int32)
        me.polygons.foreach_get('material_index', poly_mats)
        tri_mat_idx = poly_mats[tri_polys]

        # Transform positions and evaluated corner normals to world space
        mw = obj.matrix_world
        m3 = np.asarray(mw.to_3x3(), dtype=np.float32)
        t3 = np.asarray(mw.to_translation(), dtype=np.float32)
        det = float(np.linalg.det(m3))

        world_co = co @ m3.T + t3
        nrm_mat = np.linalg.inv(m3).T
        if det < 0:
            nrm_mat = -nrm_mat
        world_cn = cn @ nrm_mat.T
        cn_len = np.linalg.norm(world_cn, axis=1, keepdims=True)
        world_cn = world_cn / np.maximum(cn_len, 1e-8)

        if det < 0:
            tri_verts = tri_verts[:, [0, 2, 1]]
            tri_loops = tri_loops[:, [0, 2, 1]]

        t_pos = world_co[tri_verts]    # (n_tris, 3, 3)
        t_nrm = world_cn[tri_loops]    # (n_tris, 3, 3)

        # Drop strictly zero-area degenerate boolean slivers (area <= 1e-12)
        e1 = t_pos[:, 1] - t_pos[:, 0]
        e2 = t_pos[:, 2] - t_pos[:, 0]
        area2 = np.linalg.norm(np.cross(e1, e2), axis=1)
        non_degen = area2 > 2e-12

        slot_specs = []
        if len(me.materials) == 0:
            slot_specs.append(resolve_material_spec(None))
        else:
            for slot_mat in me.materials:
                slot_specs.append(resolve_material_spec(slot_mat))

        n_slots = len(slot_specs)
        for s_idx, (cname, rgb, rough) in enumerate(slot_specs):
            if s_idx == 0:
                mask = non_degen & ((tri_mat_idx == 0) | (tri_mat_idx < 0) | (tri_mat_idx >= n_slots))
            else:
                mask = non_degen & (tri_mat_idx == s_idx)
            if not np.any(mask):
                continue

            sub_pos = t_pos[mask]
            sub_nrm = t_nrm[mask]

            # Cull only sealed face-down undersides of horizontal 0.00006 washes and paving slabs
            if cname in WASH_MATS:
                avg_nz = sub_nrm[:, :, 2].mean(axis=1)
                keep = avg_nz >= 0.5
                sub_pos, sub_nrm = sub_pos[keep], sub_nrm[keep]
            elif cname in PAVING_SLAB_MATS:
                avg_nz = sub_nrm[:, :, 2].mean(axis=1)
                keep = avg_nz >= -0.98
                sub_pos, sub_nrm = sub_pos[keep], sub_nrm[keep]

            if len(sub_pos) == 0:
                continue

            mat_specs[cname] = (rgb, rough)
            buckets_pos.setdefault(cname, []).append(sub_pos)
            buckets_nrm.setdefault(cname, []).append(sub_nrm)

        eval_obj.to_mesh_clear()

    # Clear loaded scene objects and original procedural materials
    for col in list(scene.collection.children):
        scene.collection.children.unlink(col)
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for m in list(bpy.data.materials):
        bpy.data.materials.remove(m)

    total_tris = 0
    total_verts = 0
    created_objs = []
    CHUNK_TRIS = 21000  # Guarantees < 65,535 glTF vertices per primitive (compact uint16 indices)

    for cname in sorted(buckets_pos.keys()):
        all_pos = np.concatenate(buckets_pos[cname], axis=0)
        all_nrm = np.concatenate(buckets_nrm[cname], axis=0)

        rgb, rough = mat_specs[cname]
        clean_mat = make_clean_pbr_material(cname, rgb, rough)
        clean_mat.name = cname

        if len(all_pos) <= CHUNK_TRIS:
            obj, tris, verts = emit_material_chunk(scene, f'Castle_{cname}', all_pos, all_nrm, clean_mat)
            if obj is not None:
                created_objs.append(obj)
                total_tris += tris
                total_verts += verts
        else:
            order = np.argsort(all_pos[:, :, 0].mean(axis=1))
            all_pos = all_pos[order]
            all_nrm = all_nrm[order]
            for idx, start in enumerate(range(0, len(all_pos), CHUNK_TRIS)):
                obj, tris, verts = emit_material_chunk(
                    scene,
                    f'Castle_{cname}_{idx}',
                    all_pos[start:start + CHUNK_TRIS],
                    all_nrm[start:start + CHUNK_TRIS],
                    clean_mat,
                )
                if obj is not None:
                    created_objs.append(obj)
                    total_tris += tris
                    total_verts += verts

    bpy.ops.export_scene.gltf(
        filepath=GLB_PATH,
        export_format='GLB',
        use_selection=False,
        export_yup=True,
        export_apply=False,
        export_texcoords=False,
        export_normals=True,
        export_tangents=False,
        export_attributes=False,
        export_materials='EXPORT',
        export_draco_mesh_compression_enable=False,
    )

    size_bytes = os.path.getsize(GLB_PATH)
    size_mb = size_bytes / (1024 * 1024)
    print(
        f'Exported {GLB_PATH}: {len(created_objs)} primitives ({len(mat_specs)} materials), '
        f'{total_tris} triangles, {total_verts} split-normal vertices, {size_mb:.2f} MB ({size_bytes} bytes)',
        flush=True,
    )
    if size_mb >= 12.0:
        raise RuntimeError(f'GLB exceeds 12 MB ceiling ({size_mb:.2f} MB)')


if __name__ == '__main__':
    export_castle_glb()
