"""Wspólne mocowania (wkręt, nakrętka, kołek) jako Unreal/Import/Przedmioty/wspolne.glb. Uruchomienie: narzedzia/bl.sh mocowania.py [podgląd.png]"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bryly as B, przedmiot as X
from mathutils import Matrix, Vector
from materialy import material
X.czysto(); o = []
for i, r in enumerate(('screw', 'nut', 'peg')):
    ob = bpy.data.objects.new('mocowanie__' + r, X.siatka_bl('SM_mocowanie_' + r, [[m, g, 'fix'] for m, g in B.mocowanie(r)], material)); bpy.context.scene.collection.objects.link(ob); ob.select_set(True); o.append(ob)
    ob.data.calc_loop_triangles(); print(r, len(ob.data.loop_triangles), 'trójkątów', [round(q, 3) for q in ob.dimensions], [m.name for m in ob.data.materials])
p = X.K + '/Unreal/Import/Przedmioty/wspolne.glb'; os.makedirs(os.path.dirname(p), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_materials='EXPORT', export_image_format='NONE', export_animations=False, export_tangents=False)
print(p, os.path.getsize(p))
if len(sys.argv) > 1:
    s = bpy.context.scene
    for i, ob in enumerate(o): ob.location.x = (i - 1) * .06; ob.rotation_euler.x = math.radians(-60)
    c = bpy.data.objects.new('kam', bpy.data.cameras.new('kam')); s.collection.objects.link(c); c.location = (0, -.42, .16); c.rotation_euler = (Vector((0, 0, 0)) - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 85; c.data.clip_start = .01; s.camera = c
    for poz, moc in (((-.4, -.3, .6), 9), ((.5, -.5, .2), 4)):
        l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'AREA')); l.data.energy = moc; l.data.size = .3; l.location = poz; l.rotation_euler = (-Vector(poz)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(l)
    s.render.engine = 'CYCLES'; s.cycles.samples = 48; s.render.resolution_x, s.render.resolution_y = 600, 340; s.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
