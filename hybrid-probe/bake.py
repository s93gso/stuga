"""Build two independently baked light groups from an imported CC BY room.
Run: blender -b --factory-startup --python-exit-code 1 --python bake.py -- source.glb output
No geometry is invented. Direct lighting is authored for this experiment.
"""
import bpy, sys, json, math, struct
from pathlib import Path
from mathutils import Vector
import numpy as np

source, dest = map(Path, sys.argv[sys.argv.index("--")+1:])
dest.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source.resolve()))
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 8
scene.cycles.diffuse_bounces = 5
scene.cycles.glossy_bounces = 5
scene.cycles.transmission_bounces = 6
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX'
scene.world = bpy.data.worlds.new("Black world: independent light groups")
scene.world.use_nodes = True
scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value = 0
cameras = [o for o in scene.objects if o.type == 'CAMERA']
assert cameras, "Imported model has no authored camera"
scene.camera = cameras[0]
scene.camera.data.clip_start = .01
scene.camera.data.clip_end = 100
meshes = [o for o in scene.objects if o.type == 'MESH']
assert len(meshes) > 10, "Imported room is incomplete"
# Source glTF coordinates are Y-up. Blender import converts (x,y,z) to (x,-z,y).
def xyz(p): return Vector((p[0], -p[2], p[1]))
light_specs = [
    dict(name='day', position=[4.8,2.1,-1.7], target=[1.8,1,-2.0], power=450, color=[.80,.90,1.0], size=1.8),
    dict(name='lamp1', position=[3.055,1.77,-3.43], target=[3.05,.8,-2.1], power=45, color=[1,.72,.44], size=.18),
    dict(name='lamp2', position=[.815,1.77,-3.43], target=[.815,.8,-2.1], power=45, color=[1,.72,.44], size=.18)
]
lights = []
for spec in light_specs:
    data = bpy.data.lights.new(spec['name'], 'AREA')
    data.energy = spec['power']
    data.color = spec['color']
    data.shape = 'DISK'
    data.size = spec['size']
    obj = bpy.data.objects.new(spec['name'], data)
    scene.collection.objects.link(obj)
    obj.location = xyz(spec['position'])
    obj.rotation_euler = (xyz(spec['target'])-obj.location).to_track_quat('-Z','Y').to_euler()
    lights.append(obj)
def set_lights(day, lamps):
    for obj, spec in zip(lights, light_specs):
        obj.data.energy = spec['power'] * (day if spec['name']=='day' else lamps)
        obj.hide_render = False
def render(name, day, lamps):
    set_lights(day, lamps)
    scene.render.filepath = str((dest / (name+'.png')).resolve())
    bpy.ops.render.render(write_still=True)
    print("REFERENCE", name, flush=True)
# First produce independently inspectable photorealistic references.
render('reference-day',1,0)
render('reference-lamps',0,1)
render('reference-both',1,1)

# Preserve UV0. Give each eligible static mesh its own UV1 charts in a common atlas.
def transmissive(mat):
    if not mat or not mat.use_nodes: return False
    return any(n.type=='BSDF_PRINCIPLED' and
        (n.inputs['Transmission Weight'].is_linked or n.inputs['Transmission Weight'].default_value > .001)
        for n in mat.node_tree.nodes)
eligible=[]
for obj in meshes:
    if not obj.data.polygons or any(transmissive(m) for m in obj.data.materials):
        continue
    if not obj.data.materials:
        mat=bpy.data.materials.new("Default diffuse"); mat.use_nodes=True
        obj.data.materials.append(mat)
    if not obj.data.uv_layers: continue
    if obj.data.users>1: obj.data=obj.data.copy()
    # Source model contains only TEXCOORD_0. Do not silently drop extra UV data.
    assert len(obj.data.uv_layers)==1, f"Unexpected UV count on {obj.name}"
    obj.data.uv_layers[0].name='MaterialUV'
    obj.data.uv_layers[0].active_render=True
    obj.data.uv_layers.new(name='Lightmap')
    obj.data.uv_layers.active_index=1
    obj['bakedDiffuse']=True
    eligible.append(obj)
assert eligible, "No bake receivers"
bpy.ops.object.select_all(action='DESELECT')
for obj in eligible: obj.select_set(True)
bpy.context.view_layer.objects.active=eligible[0]
# Apply scale to normalize texel density, without altering world-space shape.
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.004)
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=True, margin=.004)
bpy.ops.object.mode_set(mode='OBJECT')
# Export the original PBR materials and both UV sets before adding bake target nodes.
for obj in eligible:
    obj.data.uv_layers.active_index=0
    obj.data.uv_layers[0].active_render=True
bpy.ops.export_scene.gltf(filepath=str((dest/'room.glb').resolve()),
    export_format='GLB', export_texcoords=True, export_cameras=True,
    export_lights=False, export_extras=True, export_image_format='AUTO')
with (dest/'room.glb').open('rb') as f:
    magic, version, length, chunk_len, chunk_type=struct.unpack('<4sIIII',f.read(20))
    assert magic==b'glTF' and chunk_type==0x4e4f534a
    gltf=json.loads(f.read(chunk_len))
uv1=sum('TEXCOORD_1' in p['attributes'] for m in gltf['meshes'] for p in m['primitives'])
assert uv1>10, "Export missing lightmap UVs"
materials={m for obj in eligible for m in obj.data.materials if m}
scene.cycles.use_denoising=False
scene.cycles.samples=48
scene.render.bake.margin=4
scene.render.bake.use_clear=True
report={'model':'The Grey & White Room','author':'Wig42','license':'CC BY 3.0',
    'source':'Benedikt Bitterli rendering resources / gkjohnson 3d-demo-data',
    'geometry':'imported; UV1 added, scale applied for UV packing',
    'renderer':bpy.app.version_string,'bake_receivers':len(eligible),'uv1_primitives':uv1,
    'light_specs':light_specs,'atlas_size':1024,'samples':48,'maps':{}}
def bake(name,day,lamps,passes):
    set_lights(day,lamps)
    image=bpy.data.images.new(name,width=1024,height=1024,alpha=True,float_buffer=True)
    # Keep linear scene values, not tone-mapped display pixels.
    nodes=[]
    for mat in materials:
        mat.use_nodes=True
        nt=mat.node_tree
        node=nt.nodes.new('ShaderNodeTexImage'); node.image=image
        for n in nt.nodes: n.select=False
        node.select=True; nt.nodes.active=node
        nodes.append((nt,node))
    try:
        bpy.ops.object.select_all(action='DESELECT')
        for obj in eligible:
            obj.select_set(True)
            obj.data.uv_layers.active_index=1
        bpy.context.view_layer.objects.active=eligible[0]
        bpy.ops.object.bake(type='DIFFUSE',pass_filter=set(passes),uv_layer='Lightmap',
            use_clear=True,margin=4)
        pixels=np.empty(len(image.pixels),dtype=np.float32)
        image.pixels.foreach_get(pixels)
        rgb=pixels.reshape(-1,4)[:,:3]
        peak=float(np.max(rgb)); mean=float(np.mean(rgb))
        assert np.isfinite(rgb).all() and peak>1e-5, f"Invalid or black map {name}"
        image.filepath_raw=str((dest/(name+'.exr')).resolve())
        image.file_format='OPEN_EXR'
        image.save()
        report['maps'][name]={'passes':list(passes),'max':peak,'mean':mean}
        (dest/'manifest.json').write_text(json.dumps(report,indent=2))
        print("BAKED",name,"peak",peak,"mean",mean,flush=True)
    finally:
        for nt,node in nodes: nt.nodes.remove(node)
        bpy.data.images.remove(image)
# Both indirect-only and full diffuse maps allow comparison without double-counting.
bake('day-indirect',1,0,['INDIRECT'])
bake('lamps-indirect',0,1,['INDIRECT'])
bake('day-diffuse',1,0,['DIRECT','INDIRECT'])
bake('lamps-diffuse',0,1,['DIRECT','INDIRECT'])
print("BAKE COMPLETE",flush=True)
