"""
FREEZE FRAME - a tiny cinematic Blender animation by Tacdel

Your word drops in as heavy 3D letters, shards explode, time stops in mid-air,
the camera flies all the way around it, and then time starts again.

Works with Blender 4.2 or newer (free: https://www.blender.org/download/).
No add-ons, downloads, textures or fonts needed.
Start with a fresh Blender file: File > New > General.

Easy way:   Blender > Scripting tab > Open > this file > Run (the play button)
Fast way:   blender -b -P freeze_frame.py            renders a small, quick video
            blender -b -P freeze_frame.py -- final   renders the full-quality video
"""
import bpy, math, os, random, sys, tempfile
from mathutils import Vector

# ------------------------------------------------------------------
# 1. CHANGE THESE FIRST
# ------------------------------------------------------------------
WORD         = "HELLO"              # 2 to 8 letters looks best
LETTER_COLOR = (0.90, 0.03, 0.06)   # red, green, blue from 0 to 1
SHARD_COLOR  = (1.00, 0.42, 0.06)
LIGHT_COLOR  = (0.05, 0.35, 1.00)   # the glowing tubes around the stage
FREEZE_AT    = 1.05                 # the second when time stops
ORBIT_TIME   = 3.6                  # how long the camera flies around the frozen moment
SHARDS       = 260                  # fewer = faster
SEED         = 7                    # another number = another explosion

FPS = 24
LENGTH = 7.5                        # seconds
GRAVITY = 9.8

# ------------------------------------------------------------------
# 2. A NEW SCENE
# Your own scenes, objects and settings are left alone. Running the script again
# replaces only the scene it made itself. It checks four things first: the scene
# has this kit's mark, still has the name the kit gave it, holds only objects the
# kit made, and shares none of them with another scene. If anything differs, it
# keeps the old scene and adds a new one. To keep a version, rename its scene.
# ------------------------------------------------------------------
MARK = "tacdel_freeze_frame_kit"


def made_by_kit(s):
    return (s.library is None and s.get(MARK) == s.name
            and not s.collection.children
            and all(ob.library is None and ob.get(MARK) == ob.name and len(ob.users_scene) == 1 for ob in s.objects))


old_scenes = [s for s in bpy.data.scenes if made_by_kit(s)]
scene = bpy.data.scenes.new("Freeze Frame")
if bpy.context.window:
    bpy.context.window.scene = scene
for old in old_scenes:
    old_name = old.name
    for ob in list(old.objects):
        bpy.data.objects.remove(ob)
    bpy.data.scenes.remove(old)
    scene.name = old_name
scene[MARK] = scene.name                                      # the mark: "the kit made this"
random.seed(SEED)
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, int(LENGTH * FPS)
FRAMES = range(scene.frame_start, scene.frame_end + 1)


def add(name, data, location=(0, 0, 0)):
    ob = bpy.data.objects.new(name, data)
    ob.location = location
    ob[MARK] = ob.name
    scene.collection.objects.link(ob)
    return ob


def material(name, color, metallic=0.0, roughness=0.3, glow=0.0):
    # Metal only shows reflections, and the lamps here give none, so full metal
    # looks BLACK on this dark stage. For gold, use a gold color with low metallic.
    metallic = min(metallic, 0.4)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = roughness
    if glow:
        p.inputs["Emission Color"].default_value = (*color, 1)
        p.inputs["Emission Strength"].default_value = glow
    return m


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * x * (x * (6 * x - 15) + 10)


# ------------------------------------------------------------------
# 3. THE TRICK: TWO CLOCKS
# The camera uses real time. Everything else uses story time,
# and story time simply stops for a while.
# ------------------------------------------------------------------
def story_time(real):
    if real < FREEZE_AT:
        return real
    if real < FREEZE_AT + ORBIT_TIME:
        return FREEZE_AT
    return real - ORBIT_TIME


# ------------------------------------------------------------------
# 4. THE LETTERS
# ------------------------------------------------------------------
letter_mat = material("Letters", LETTER_COLOR, 0.0, 0.18)
side_mat = material("Letter edges", (0.92, 0.90, 0.86), 0.0, 0.3)

letters, x = [], 0.0
for ch in WORD:
    if ch == " ":
        x += 0.7
        continue
    curve = bpy.data.curves.new("Letter " + ch, "FONT")
    curve.body = ch
    curve.size = 2.4
    curve.offset = 0.025 if bpy.app.version >= (5, 2, 0) else -0.01   # bolder; older versions break some bold letters (M, 4, 9)
    curve.extrude = 0.32
    curve.bevel_depth = 0.035
    curve.bevel_resolution = 3
    ob = add("Letter " + ch, curve)
    bpy.context.view_layer.update()
    depsgraph = scene.view_layers[0].depsgraph
    depsgraph.update()
    mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(depsgraph), depsgraph=depsgraph)
    bpy.data.objects.remove(ob)
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    cx, cy, width = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs)
    for v in mesh.vertices:         # stand it up, with its centre at the origin
        v.co = Vector((v.co.x - cx, -v.co.z, v.co.y - cy))
    mesh.materials.clear()
    mesh.materials.append(letter_mat)
    mesh.materials.append(side_mat)
    for f in mesh.polygons:
        f.material_index = 0 if abs(f.normal.y) > 0.9 else 1
    height = max(ys) - min(ys)
    letters.append({"ob": add("Letter " + ch, mesh), "x": x + width / 2, "rest": height / 2 + 0.01})
    x += width + 0.16
total = max(x - 0.16, 0.1)
fit = min(1.0, 5.4 / total)         # long words shrink to fit the frame

for i, L in enumerate(letters):
    L["x"] = (L["x"] - total / 2) * fit
    L["rest"] *= fit
    L["land"] = 0.42 + 0.055 * i
    L["hop"] = 5.4 + 1.7 * math.sin(2.4 * i + 0.6)             # upward speed after the hit
    L["spin"] = [random.choice((-1, 1)) * random.uniform(0.5, 1.0) for _ in range(3)]
    L["ob"].scale = (fit, fit, fit)


def letter_pose(L, t):
    since = t - L["land"]
    if since < 0:                                             # falling in
        return L["rest"] + 30 * (-since) ** 1.4, 0.0
    air = 2 * L["hop"] / GRAVITY
    if since < air:                                           # the big hop
        return L["rest"] + L["hop"] * since - GRAVITY / 2 * since ** 2, math.sin(math.pi * since / air)
    since -= air
    v2 = L["hop"] * 0.22
    if since < 2 * v2 / GRAVITY:                              # the small hop
        return L["rest"] + v2 * since - GRAVITY / 2 * since ** 2, 0.0
    return L["rest"], 0.0


# ------------------------------------------------------------------
# 5. THE SHARDS
# ------------------------------------------------------------------
shard_mats = [material("Shard gold", SHARD_COLOR, 0.4, 0.3), material("Shard color", LETTER_COLOR, 0.0, 0.2),
              material("Shard white", (0.9, 0.9, 0.92), 0.0, 0.3), material("Shard glow", SHARD_COLOR, 0.0, 0.4, 9.0)]
shard_meshes = []
for k in range(8):                                            # 8 broken pyramids, reused
    pts = [Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-0.5, 0.5))) for _ in range(4)]
    me = bpy.data.meshes.new("Shard")
    me.from_pydata(pts, [], [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)])
    me.validate()
    me.materials.append(shard_mats[k % 4])
    shard_meshes.append(me)

shards = []
for i in range(SHARDS):
    L = letters[i % len(letters)]
    a = random.uniform(0, 2 * math.pi)
    out = random.uniform(0.3, 5.0)
    size = random.uniform(0.04, 0.17) * (1.6 if i % 8 == 0 else 1)
    shards.append({
        "ob": add("Shard", random.choice(shard_meshes)), "born": L["land"], "size": size,
        "from": Vector((L["x"] + random.uniform(-0.4, 0.4), random.uniform(-0.3, 0.3), 0.08)),
        "speed": Vector((math.cos(a) * out, math.sin(a) * out, random.uniform(2.0, 13.5))),
        "spin": Vector([random.uniform(-9, 9) for _ in range(3)])})


def shard_pose(s, t):
    age = max(0.0, t - s["born"])
    v = s["speed"]
    lands = (v.z + math.sqrt(v.z ** 2 + 2 * GRAVITY * s["from"].z)) / GRAVITY
    flying = min(age, lands)
    p = s["from"] + Vector((v.x * flying, v.y * flying, v.z * flying - GRAVITY / 2 * flying ** 2))
    slide = 1 - math.exp(-5 * max(0.0, age - lands))          # slides a little, then stops
    p += Vector((v.x, v.y, 0)) * 0.07 * slide
    p.z = max(p.z, s["size"] * 0.35)
    return p, s["spin"] * (flying + 0.1 * slide), age > 0


# ------------------------------------------------------------------
# 6. MOVE EVERYTHING, FRAME BY FRAME, ON THE STORY CLOCK
# ------------------------------------------------------------------
last = None
for f in FRAMES:
    t = story_time((f - 1) / FPS)
    following = story_time(f / FPS)
    if t == last == following:                                # nothing moves while time is frozen
        continue
    last = t
    for L in letters:
        z, turn = letter_pose(L, t)
        L["ob"].location = (L["x"], 0, z)
        L["ob"].rotation_euler = [turn * r * 0.75 for r in L["spin"]]
        L["ob"].keyframe_insert("location", frame=f)
        L["ob"].keyframe_insert("rotation_euler", frame=f)
    for s in shards:
        p, r, visible = shard_pose(s, t)
        s["ob"].location, s["ob"].rotation_euler = p, r
        s["ob"].scale = [s["size"] if visible else 0.0001] * 3
        for path in ("location", "rotation_euler", "scale"):
            s["ob"].keyframe_insert(path, frame=f)

# ------------------------------------------------------------------
# 7. THE STAGE: glossy floor, a ring of light tubes, lamps, a flash
# ------------------------------------------------------------------
me = bpy.data.meshes.new("Floor")
me.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)])
me.materials.append(material("Floor", (0.004, 0.005, 0.008), 0.0, 0.2))
add("Floor", me)

tube = bpy.data.meshes.new("Tube")
r, h = 0.07, 16.0
ring = [(r * math.cos(k * math.pi / 4), r * math.sin(k * math.pi / 4)) for k in range(8)]
tube.from_pydata([(a, b, 0) for a, b in ring] + [(a, b, h) for a, b in ring], [], [(k, (k + 1) % 8, 8 + (k + 1) % 8, 8 + k) for k in range(8)])
tube.materials.append(material("Tube light", LIGHT_COLOR, 0, 0.5, 3.5))
for k in range(36):
    a = 2 * math.pi * (k + 0.5) / 36
    ob = add("Tube", tube, (15 * math.cos(a), 15 * math.sin(a), 0.3))
    ob.scale.z = 0.62 + 0.38 * math.sin(k * 2.1)              # uneven heights, like a skyline


def lamp(name, location, power, size, color):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.size, d.color = power, size, color
    d.specular_factor = 0.0                                   # keeps lamp reflections off the glossy floor
    ob = add(name, d, location)
    ob.rotation_euler = (Vector((0, 0, 1)) - Vector(location)).to_track_quat("-Z", "Y").to_euler()


lamp("Front", (-4, -9, 6), 2600, 4, (1.0, 0.93, 0.85))
lamp("Back", (4, 9, 6), 2000, 4, (1.0, 0.93, 0.85))
lamp("Left", (-8, 5, 4), 700, 4, LIGHT_COLOR)
lamp("Right", (8, -5, 4), 700, 4, LIGHT_COLOR)

flash = bpy.data.lights.new("Flash", "POINT")                 # a warm flash when the letters hit
flash.color, flash.shadow_soft_size, flash.specular_factor = SHARD_COLOR, 0.4, 0.05
add("Flash", flash, (0, 0, 0.5))
for f in FRAMES:                                              # it runs on story time, so it freezes too
    age = story_time((f - 1) / FPS) - letters[0]["land"]
    flash.energy = 0 if age < 0 else 2600 * math.exp(-1.6 * age)
    flash.keyframe_insert("energy", frame=f)

world = bpy.data.worlds.new("Dark studio")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.010, 0.014, 0.026, 1)
bg.inputs[1].default_value = 1.0
scene.world = world

# ------------------------------------------------------------------
# 8. THE CAMERA, ON REAL TIME
# ------------------------------------------------------------------
cam_data = bpy.data.cameras.new("Camera")
cam_data.lens = 32
cam_data.dof.use_dof = True
cam_data.dof.aperture_fstop = 1.8
cam = add("Camera", cam_data)
scene.camera = cam
for f in FRAMES:
    t = (f - 1) / FPS
    go = smooth((t - FREEZE_AT + 0.12) / (ORBIT_TIME + 0.24))
    dip = math.sin(math.pi * go)
    angle = -math.pi / 2 + 2 * math.pi * go
    dist = 12.0 - 0.5 * t / LENGTH - 2.4 * dip
    look = Vector((0, 0, 2.5 - 0.2 * dip))
    cam.location = (dist * math.cos(angle), dist * math.sin(angle), 1.6 + (3.2 if go < 0.5 else 1.1) * math.sin(2 * math.pi * go))
    if t > 0.42 and t < FREEZE_AT:                            # a short shake when the letters hit
        k = 0.07 * math.exp(-6 * (t - 0.42))
        look += Vector((k * math.sin(90 * t), 0, k * math.sin(70 * t)))
    cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler("XYZ", cam.rotation_euler)
    cam_data.dof.focus_distance = (Vector((0, 0, 1.6)) - cam.location).length - 0.3
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    cam_data.dof.keyframe_insert("focus_distance", frame=f)

# ------------------------------------------------------------------
# 9. RENDER SETTINGS (Eevee: fast, works on ordinary graphics chips)
# ------------------------------------------------------------------
final = "final" in sys.argv
scene.render.engine = "BLENDER_EEVEE_NEXT" if bpy.app.version < (5, 0, 0) else "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 64 if final else 16
scene.eevee.use_raytracing = True
scene.render.use_motion_blur = True
scene.render.motion_blur_shutter = 0.4
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
scene.render.resolution_percentage = 100 if final else 50
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Punchy"


def save_folder():
    """Next to this script if possible, otherwise your home folder."""
    script = __file__
    if not bpy.app.background:                                # opened in the Scripting tab
        script = next((bpy.path.abspath(t.filepath) for t in bpy.data.texts if t.filepath.endswith(".py") and "FREEZE FRAME" in t.as_string()), "")
    if script:
        place = os.path.dirname(os.path.abspath(script))
        try:
            tempfile.TemporaryFile(dir=place).close()         # can we write here? leaves nothing behind
            return place
        except OSError:
            pass
    return os.path.expanduser("~")


def free_name(path):
    """Never overwrite: my_video.mp4, my_video_2.mp4, my_video_3.mp4 ..."""
    base, ext = os.path.splitext(path)
    n = 2
    while os.path.exists(path):
        path = f"{base}_{n}{ext}"
        n += 1
    return path


def freeze_frame_new_file(render_scene, *_):
    """Runs when a render starts, so rendering twice gives you two files."""
    if render_scene.get(MARK) and render_scene.render.filepath == render_scene.get("kit_file"):
        render_scene.render.filepath = render_scene["kit_file"] = free_name(first_file)


folder = save_folder()
first_file = os.path.join(folder, "my_freeze_frame.mp4")
scene.render.filepath = scene["kit_file"] = free_name(first_file)
starts = bpy.app.handlers.render_init
starts[:] = [h for h in starts if h.__name__ != "freeze_frame_new_file"] + [freeze_frame_new_file]
if hasattr(scene.render.image_settings, "media_type"):        # Blender 5
    scene.render.image_settings.media_type = "VIDEO"
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "HIGH"

scene.frame_set(int((FREEZE_AT + 0.3) * FPS))
if bpy.context.window:                                        # look through the camera
    for area in bpy.context.window.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"

print("Scene ready:", len(scene.objects), "objects,", scene.frame_end, "frames. Your videos go to", folder)
if bpy.app.background:
    if "test" in sys.argv:                                    # blender -b -P freeze_frame.py -- test 20 60 : single pictures
        if hasattr(scene.render.image_settings, "media_type"):
            scene.render.image_settings.media_type = "IMAGE"
        scene.render.image_settings.file_format = "PNG"
        for f in [int(a) for a in sys.argv[sys.argv.index("test") + 1:]]:
            scene.frame_set(f)
            scene.render.filepath = free_name(os.path.join(folder, f"test_{f:03d}.png"))
            bpy.ops.render.render(write_still=True, scene=scene.name)
    else:
        bpy.ops.render.render(animation=True, scene=scene.name)
