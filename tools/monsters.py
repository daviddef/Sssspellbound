"""Render the monsters with Blender's Cycles.  pip install bpy pillow
usage: python tools/monsters.py OUT_DIR SIZE SAMPLES [index ...]
Each monster is built from its number, so the same number always gives the same monster."""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector
OUT, SIZE, SAMPLES = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
IDS = [int(a) for a in sys.argv[4:]] or range(115)
# fur, belly, accent (horns, spots, feet)
COL = [('#ff6a2b','#ffc58a','#7a2a10'),('#12b5a0','#a8f0dc','#0b5a66'),('#ec3f83','#ffb8d0','#6b1040'),('#ffb81f','#fff0b0','#a8560a'),('#5d6cff','#c3caff','#262a86'),
       ('#7ccf2e','#e6f8a8','#2f6a18'),('#a653e0','#e6c4ff','#4a1a78'),('#29a9ec','#c0ecff','#114a86'),('#f2483e','#ffc4b0','#6e1414'),('#f4efe2','#ffffff','#5b6b80')]

# 50 to 94 are for the older years: deep colours, glowing spots and more teeth
COL2 = [('#2b3f8f','#7fb4ff','#39e6ff'),('#1f6f5c','#8ff0c8','#b6ff3c'),('#8f1f3a','#ff9a8a','#ffb02e'),('#3a3f4a','#a9b4c4','#ff4fa8'),('#5a2a94','#c79aff','#4ff0ff'),
        ('#b5470f','#ffc07a','#ffe14a'),('#14657f','#8fe6f0','#ff7a3c'),('#6b7a1f','#e2ee90','#ff5fd0'),('#a02a78','#ffb0dc','#7dff6a'),('#d9dfe8','#ffffff','#5aa8ff')]

def lin(h, a=1):
    c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return [((x+.055)/1.055)**2.4 if x > .04 else x/12.92 for x in c]+[a]

def mat(name, col, rough=.5, sss=0, coat=0, metal=0, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.12, .05, .03); b.inputs['Subsurface Scale'].default_value = .5
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .06
    if emit: b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = emit
    return m

def bumpy(m, scale, strength):
    t = m.node_tree; n = t.nodes.new('ShaderNodeTexVoronoi'); n.inputs['Scale'].default_value = scale
    b = t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = .04
    t.links.new(n.outputs['Distance'], b.inputs['Height']); t.links.new(b.outputs['Normal'], t.nodes['Principled BSDF'].inputs['Normal']); return m

def obj(name, verts, faces, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.materials.append(m)
    # close the poles, or cutting the mouth fails
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    if smooth: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

def ball(name, loc, r, m, seg=48, rot=(0, 0, 0)):
    r = r if hasattr(r, '__len__') else (r, r, r); v = []; f = []; R = seg//2
    for i in range(R+1):
        for j in range(seg):
            a, b = math.pi*i/R, 2*math.pi*j/seg; v.append((math.sin(a)*math.cos(b), math.sin(a)*math.sin(b), math.cos(a)))
    for i in range(R):
        for j in range(seg): f.append((i*seg+j, (i+1)*seg+j, (i+1)*seg+(j+1) % seg, i*seg+(j+1) % seg))
    o = obj(name, v, f, m); o.location = loc; o.scale = r; o.rotation_euler = rot; return o

def tube(name, pts, radii, m, seg=24, sub=10):
    """a smooth tapering tube through the points"""
    P = [Vector(p) for p in pts]; C = []; n = len(P)
    for i in range(n-1):
        a, b, c, d = P[max(0, i-1)], P[i], P[i+1], P[min(n-1, i+2)]
        for s in range(sub+(i == n-2)):
            t = s/sub; C.append((.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3), radii[i]+(radii[i+1]-radii[i])*t))
    v = []; f = []; up = Vector((0, 1, .01))
    for i, (p, r) in enumerate(C):
        T = (C[min(len(C)-1, i+1)][0]-C[max(0, i-1)][0]).normalized(); s = T.cross(up).normalized(); u = s.cross(T)
        for j in range(seg):
            a = 2*math.pi*j/seg; v.append(p+(s*math.cos(a)+u*math.sin(a))*r)
    for i in range(len(C)-1):
        for j in range(seg): f.append((i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j))
    f += [tuple(range(seg)), tuple(range(len(v)-1, len(v)-seg-1, -1))]
    return obj(name, v, f, m)

def lerp(a, b, t): return a+(b-a)*t
# outline of each body: (height 0-1, half width)
SHAPES = [[(0,.62),(.12,.82),(.4,.86),(.7,.72),(.9,.42),(1,0)], [(0,.7),(.14,1.0),(.38,1.0),(.62,.72),(.84,.56),(.95,.34),(1,0)],
          [(0,.5),(.12,.64),(.45,.68),(.75,.66),(.92,.46),(1,0)], [(0,.45),(.12,.64),(.36,.76),(.6,.92),(.82,.78),(.95,.42),(1,0)]]
HEIGHT = [1.75, 1.8, 2.25, 1.8]
def width(shape, t):
    s = SHAPES[shape]
    for (a, x), (b, y) in zip(s, s[1:]):
        if t <= b:
            k = (t-a)/(b-a); k = math.sqrt(max(0, 1-(1-k)**2)) if False else k
            return lerp(x, y, k if b < 1 else 1-math.sqrt(max(0, 1-(k)**2)))
    return 0

def build(i, pose):
    rnd = random.Random(i*77+5); old = 50 <= i < 95; A, B, C = (COL2 if old else COL)[i % 10]; shape = (i*3+i//10) % 4; H = HEIGHT[shape]
    furry = i % 5 not in (1, 3); horn = (i*5+2+i//7) % 6; eyes = [1, 2, 3, 2, 2][(i*7+1+i//5) % 5]; wow = pose == 'wow'; shut = pose == 'blink'
    fur = mat('fur', A, .55, .15); skin = bumpy(mat('skin', A, .32, .35, .35), 9 if i % 2 else 14, .35); base = fur if furry else skin
    bel = mat('belly', B, .5, .3); acc = mat('acc', C, .45, .1, .2, emit=.7 if old else 0); bone = bumpy(mat('bone', '#fbeed0', .35, .3, .2), 3, .1); dark = mat('mouth', '#4a0a1c', .5, .2); gum = mat('tongue', '#ff5f7c', .3, .5, .4)
    white = mat('white', '#ffffff', .08, 0, 1); tooth = mat('tooth', '#fffaf0', .2, .3, .5)
    # body, as a smooth lathe
    N, R = 112, 90; v = []; f = []
    prof = [width(shape, k/R) for k in range(R+1)]
    for _ in range(14): prof = [prof[0]]+[(prof[k-1]+prof[k]*2+prof[k+1])/4 for k in range(1, R)]+[0]
    for k in range(R+1):
        for j in range(N):
            a = 2*math.pi*j/N; r = prof[k]*(1+.018*math.sin(a*3+k*.1)); v.append((math.cos(a)*r, math.sin(a)*r*.86, k/R*H+.16))
    for k in range(R):
        for j in range(N): f.append((k*N+j, k*N+(j+1) % N, (k+1)*N+(j+1) % N, (k+1)*N+j))
    f.append(tuple(range(N-1, -1, -1))); body = obj('body', v, f, base)
    bpy.context.view_layer.update()
    def front(x, z):
        ok, p, n, _ = body.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0))); return (p, n) if ok else (Vector((x, 0, z)), Vector((0, -1, 0)))
    ez = H*[.66, .66, .72, .68][shape]+.16; mz = ez-[.52, .5, .6, .52][shape]; mw = .4 if wow else .36; mh = .27 if wow else .115
    # mouth: cut from the body, with teeth and a tongue inside
    mp, _ = front(0, mz); cut = ball('cut', (0, mp.y+.02, mz), (mw, .34, mh), dark, 64)
    for q in cut.data.vertices:
        if not wow and q.co.z > 0: q.co.z *= .25
        q.co.z += .55*q.co.x**2*(1 if not wow else .25)
    mod = body.modifiers.new('m', 'BOOLEAN'); mod.object = cut; mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'
    bpy.context.view_layer.objects.active = body; bpy.ops.object.modifier_apply(modifier='m'); bpy.data.objects.remove(cut)
    while len(body.data.materials) < 2: body.data.materials.append(dark)
    body.data.materials[1] = dark
    def inside(c):    # faces that line the hole are the ones on the surface of the cutter
        x = c.x/mw; z = (c.z-mz)/mh-(.55 if not wow else .1375)*x*x; z = z/.25 if not wow and z > 0 else z; q = x*x+((c.y-mp.y-.02)/.34)**2+z*z; return q
    for q in body.data.polygons: q.material_index = 1 if abs(inside(q.center)-1) < .22 and q.normal.dot(Vector((q.center.x, q.center.y-mp.y-.02, q.center.z-mz))) < 0 and abs(q.center.x) < mw*1.02 else 0
    top = lambda x: mz+(mh*(.95 if wow else .25)*math.sqrt(max(0, 1-(x/mw)**2))+.55*(x/mw)**2*mh*(1 if not wow else .25))
    for s in ([-1.7, -.85, 0, .85, 1.7] if old and i % 2 else [-1, 1] if i % 3 else [-1.5, -.5, .5, 1.5]):
        x = s*mw*(.45 if i % 3 else .4); y = front(x, top(x)+.05)[0].y+.05; L = .15 if i % 3 else .1
        t = tube('tooth', [(x, y, top(x)+.05), (x, y-.02, top(x)-L*.5), (x, y-.01, top(x)-L)], [.062, .05, .008], tooth, 16)
    ball('tongue', (0, mp.y+.17, mz-mh*.62), (mw*.55, .2, mh*.42), gum)
    # belly patch and spots sit on the skin
    # eyes
    spots = {1: [(0, .02, .3)], 2: [(-.27, 0, .235), (.27, 0, .235)], 3: [(-.38, -.04, .17), (0, .1, .2), (.38, -.04, .17)]}[eyes]
    iris = [('#ffb01f', '#7a2e00'), ('#7be04a', '#0f4a20'), ('#4fc3ff', '#0a2f6b'), ('#ff7bd0', '#5a0a4a')][(i*3+1) % 4]
    im = bpy.data.materials.new('eye'); im.use_nodes = True; nt = im.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .05; b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .02
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Object'], sep.inputs[0]); neg = nt.nodes.new('ShaderNodeMath'); neg.operation = 'MULTIPLY'; neg.inputs[1].default_value = -1
    nt.links.new(sep.outputs['Y'], neg.inputs[0]); nt.links.new(neg.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs['Base Color']); e = ramp.color_ramp.elements
    big = .03 if wow else 0
    e[0].position = 0; e[0].color = lin('#fffdf8'); e[1].position = 1; e[1].color = lin('#0a0608')
    for p, c in [(.775+big, '#fffdf8'), (.785+big, iris[1]), (.83+big, iris[0]), (.915+big*.6, iris[1]), (.93+big*.6, '#0a0608')]: q = e.new(p); q.color = lin(c)
    holes = []
    for x, dz, r in spots:
        z = ez+dz; r = r*(1.12 if wow else 1); p, _ = front(x, z); y = p.y+r*.25; eye = ball('eye', (x, y, z), r, im, 64); eye.rotation_euler = (math.radians(-4), 0, -x*.35 if eyes > 1 else 0); holes.append((x, z, r))
        open_ = .02 if shut else (1.55 if wow else 1.15)
        for up in (1, -1):    # eyelids: caps that close over the ball
            lv = []; lf = []; hi = math.radians(-24 if shut and up > 0 else -22 if shut else (58 if wow else 38) if up > 0 else -52); S = 40; K = 14
            for k in range(K+1):
                el = lerp(hi, math.pi/2+.9, k/K) if up > 0 else lerp(hi, -math.pi/2-.9, k/K)
                for j in range(S+1):
                    a = math.pi*(j/S); d = Vector((math.cos(a), -math.sin(a)*math.cos(el), math.sin(a)*math.sin(el))); lv.append(d*r*1.075)
            for k in range(K):
                for j in range(S): lf.append((k*(S+1)+j, k*(S+1)+j+1, (k+1)*(S+1)+j+1, (k+1)*(S+1)+j))
            lid = obj('lid', lv, lf, mat('lid', A if not furry else A, .5, .3)); lid.location = (x, y, z); so = lid.modifiers.new('s', 'SOLIDIFY'); so.thickness = .03; so.offset = 1
    # horns, ears and antennae
    tz = H+.16; sh = lambda x, z: z
    def topz(x):
        ok, p, n, _ = body.ray_cast(Vector((x, 0, 9)), Vector((0, 0, -1))); return p.z if ok else H*.8
    if horn == 0:
        for s in (-1, 1): tube('horn', [(s*.4, 0, topz(.4)-.12), (s*.62, 0, topz(.4)+.14), (s*.66, -.03, topz(.4)+.42), (s*.5, -.05, topz(.4)+.62)], [.17, .13, .08, .008], bone)
    elif horn == 1:
        for s in (-1, 1):
            tube('ant', [(s*.2, 0, topz(.2)-.08), (s*.28, 0, topz(.2)+.25), (s*.42, -.05, topz(.2)+.48)], [.05, .035, .03], acc); ball('bob', (s*.44, -.06, topz(.2)+.55), .125, mat('bob', '#fff27a', .3, .4, .5, emit=.35))
    elif horn == 2:
        for k in range(-2, 3): tube('spike', [(k*.2, .02, topz(abs(k*.2))-.1), (k*.25, .02, topz(abs(k*.2))+.12), (k*.32, .02, topz(abs(k*.2))+.34-abs(k)*.05)], [.12, .07, .006], acc)
    elif horn == 3:
        for s in (-1, 1):
            e1 = ball('ear', (s*.6, .05, topz(.45)+.12), (.21, .1, .36), base, 48, (0, s*.6, 0)); ball('ear2', (s*.605, -.045, topz(.45)+.11), (.13, .04, .25), bel, 32, (0, s*.6, 0))
    elif horn == 4:
        tube('horn', [(0, -.1, topz(0)-.1), (0, -.2, topz(0)+.22), (0, -.26, topz(0)+.55)], [.17, .1, .008], bone)
        for s in (-1, 1): ball('ear', (s*.66, .06, topz(.5)-.02), (.24, .09, .15), base, 40, (0, -s*.5, 0))
    else:
        for s in (-1, 1): tube('horn', [(s*.5, 0, topz(.5)-.14), (s*.8, 0, topz(.5)+.02), (s*.95, 0, topz(.5)+.3)], [.15, .1, .008], bone)
    # arms and feet
    az = H*.42+.16; aw = prof[int(.42*R)]; parts = [body]
    for s in (-1, 1):
        up = wow or (s > 0 and i % 2 == 0)
        pts = [(s*(aw-.12), 0, az), (s*(aw+.2), -.06, az+(.02 if up else -.12)), (s*(aw+.36), -.16, az+(.42 if up else -.32))]
        parts.append(tube('arm', pts, [.15, .125, .12], base)); hx, hy, hz = pts[-1]; d = 1 if up else -1
        parts.append(ball('hand', (hx, hy, hz+d*.05), .15, base, 40))
        for g in (-1, 0, 1): tube('claw', [(hx+g*.085, hy-.06, hz+d*.12), (hx+g*.11, hy-.09, hz+d*.21), (hx+g*.115, hy-.1, hz+d*.27)], [.05, .04, .006], bone, 14)
        ball('foot', (s*.36, -.2, .12), (.25, .36, .15), acc if not furry else base, 48)
        for g in (-1, 0, 1): tube('toe', [(s*.36+g*.13, -.48, .1), (s*.36+g*.14, -.56, .09), (s*.36+g*.145, -.62, .05)], [.05, .042, .008], bone, 14)
    if not furry:
        for k in range(9):    # spots
            a = rnd.uniform(0, 1)*math.pi+math.pi; z = rnd.uniform(.12, .9)*H; r = rnd.uniform(.06, .15); x = math.cos(a)*prof[int(z/H*R)]*.9; p, n = front(x, z+.16)
            if any(math.hypot(x-hx, z+.16-hz) < hr+r+.06 for hx, hz, hr in holes) or abs(x) < mw+r and abs(z+.16-mz) < mh+r+.08: continue
            q = ball('spot', p, (r, r, .025), acc, 28); q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = n.to_track_quat('Z', 'Y')
        p, n = front(0, .16+H*.2)
    else:    # fur: combed down, short round the face, paler on the tummy
        fur2 = bpy.data.materials.new('hair'); fur2.use_nodes = True; t = fur2.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .5; b.inputs['Sheen Weight'].default_value = .4
        g = t.nodes.new('ShaderNodeNewGeometry'); tx = t.nodes.new('ShaderNodeHairInfo'); mixn = t.nodes.new('ShaderNodeMix'); mixn.data_type = 'RGBA'; tcx = t.nodes.new('ShaderNodeAttribute'); tcx.attribute_name = 'tum'
        root = [c*.42 for c in lin(A)[:3]]+[1]; mixn.inputs['A'].default_value = root; mixn.inputs['B'].default_value = lin(A); t.links.new(tx.outputs['Intercept'], mixn.inputs['Factor'])
        hsv = t.nodes.new('ShaderNodeHueSaturation'); mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .75; mr.inputs['To Max'].default_value = 1.35; t.links.new(tx.outputs['Random'], mr.inputs['Value']); t.links.new(mr.outputs[0], hsv.inputs['Value'])
        sepg = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Position'], sepg.inputs[0])
        # tummy: an oval at the front
        def m2(op, a, b_=None):
            q = t.nodes.new('ShaderNodeMath'); q.operation = op
            for k, w in enumerate((a, b_)):
                if w is None: continue
                if isinstance(w, (int, float)): q.inputs[k].default_value = w
                else: t.links.new(w, q.inputs[k])
            return q.outputs[0]
        dx = m2('DIVIDE', sepg.outputs['X'], .43); dz = m2('DIVIDE', m2('SUBTRACT', sepg.outputs['Z'], .16+H*.18), H*.21); rr = m2('ADD', m2('MULTIPLY', dx, dx), m2('MULTIPLY', dz, dz)); isf = m2('LESS_THAN', sepg.outputs['Y'], -.1); k = m2('MULTIPLY', m2('LESS_THAN', rr, 1.0), isf)
        mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['B'].default_value = lin(B); t.links.new(k, mx.inputs['Factor']); t.links.new(mixn.outputs['Result'], mx.inputs['A']); t.links.new(mx.outputs['Result'], hsv.inputs['Color']); t.links.new(hsv.outputs[0], b.inputs['Base Color'])
        long = [.17, .26, .12][i % 3]
        for o in [q for q in bpy.data.objects if q.name.split('.')[0] in ('body', 'arm', 'hand', 'foot', 'ear')]:
            o.data.materials.append(fur2); slot = len(o.data.materials); vg = o.vertex_groups.new(name='d'); lg = o.vertex_groups.new(name='l')
            for q in o.data.vertices:
                w = o.matrix_world @ q.co; d = 1; l = 1
                if o is body and w.y < 0:
                    for hx, hz, hr in holes: e_ = math.hypot(w.x-hx, w.z-hz)/hr; d = min(d, 0 if e_ < 1.0 else 1); l = min(l, max(.25, min(1, (e_-.9)/1.0)))
                    e_ = math.hypot(w.x/(mw+.03), (w.z-mz-(.03 if not wow else 0))/(mh+.05)); d = min(d, 0 if e_ < 1 else 1); l = min(l, max(.22, min(1, (e_-.8)/1.1)))
                vg.add([q.index], d, 'REPLACE'); lg.add([q.index], l, 'REPLACE')
            bpy.context.view_layer.objects.active = o; ps = o.modifiers.new('fur', 'PARTICLE_SYSTEM').particle_system; s = ps.settings; s.type = 'HAIR'; area = 9000 if o is body else 1400
            s.count = area; s.hair_length = long*(1 if o is body else .55); s.hair_step = 4; s.child_type = 'INTERPOLATED'; s.rendered_child_count = 14; s.child_percent = 1; s.use_advanced_hair = True; s.normal_factor = .012; s.object_align_factor = (0, -.004, -.018)
            s.factor_random = .006; s.clump_factor = .35; s.roughness_2 = .035; s.roughness_endpoint = .03; s.root_radius = .55; s.tip_radius = .08; s.radius_scale = .011; s.material = slot; s.child_length = 1
            ps.vertex_group_density = 'd'; ps.vertex_group_length = 'l'; ps.seed = i

def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = SAMPLES; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 6; c.use_adaptive_sampling = True
    sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = SIZE; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.view_settings.view_transform = 'Standard'; sc.render.threads_mode = 'AUTO'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .85, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    def area(loc, power, size, col):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = power; l.size = size; l.color = col; o = bpy.data.objects.new('l', l); o.location = loc; sc.collection.objects.link(o); o.rotation_euler = (Vector((0, 0, 1))-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    area((-3, -4, 4.5), 330, 2.2, (1, .95, .86)); area((4, -3, 2), 90, 3, (.8, .9, 1)); area((1.5, 4, 4), 420, 2, (1, .97, .9))
    cam = bpy.data.cameras.new('c'); cam.lens = 70; o = bpy.data.objects.new('c', cam); o.location = (0, -7.2, 1.75); o.rotation_euler = (Vector((0, 0, 1.26))-o.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); sc.camera = o; return sc

if __name__ == '__main__':
    import time
    os.makedirs(OUT, exist_ok=True)
    for i in IDS:
        for pose in ('idle', 'blink', 'wow'):
            p = f'{OUT}/{i}-{pose}.png'
            if os.path.exists(p): continue
            t = time.time(); sc = scene(); build(i, pose); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('done', i, pose, round(time.time()-t, 1), flush=True)
